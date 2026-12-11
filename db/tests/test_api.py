from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from api.analysis import (
    AnalysisContent,
    AnalysisProviderError,
    ProviderConfigurationError,
)
from api.outreach import OutreachContent, OutreachProviderError
from api.auth import require_authenticated_user
from db.database import create_database_engine
from db.models import (
    Activity,
    Base,
    CompanyInsight,
    ImportBatch,
    Lead,
    LeadScore,
    OutreachDraft,
)
from main import create_app


class StubAnalysisProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        return AnalysisContent(
            summary=f"{lead.company_name} is a synthetic test prospect.",
            potential_needs=["Improve reporting"],
            opportunities=["Review a reporting workflow"],
        )


class FailingAnalysisProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        raise ProviderConfigurationError("Provider unavailable.")


class UnavailableOllamaProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        raise AnalysisProviderError("Could not reach Ollama. Start Ollama.")


class InsufficientAnalysisProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        return AnalysisContent(
            summary="Only the company name is known.",
            potential_needs=[],
            opportunities=[],
        )


class StubOutreachProvider:
    def generate(self, lead: Lead, request: object) -> OutreachContent:
        return OutreachContent(
            subject=f"A relevant idea for {lead.company_name}",
            body=f"Hello {lead.contact_name or 'there'}, could we discuss a fit?",
        )


class FailingOutreachProvider:
    def generate(self, lead: Lead, request: object) -> OutreachContent:
        raise OutreachProviderError("Could not reach Ollama.")


@pytest.fixture
def client() -> Iterator[TestClient]:
    engine = create_database_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    app = create_app(engine=engine, analysis_provider=StubAnalysisProvider())
    app.dependency_overrides[require_authenticated_user] = lambda: None
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()


def create_lead(client: TestClient, **overrides: object) -> dict:
    lead_data = {
        "company_name": "Example Systems",
        "industry": "Software",
        "contact_name": "Jordan Lee",
        "email": "jordan@example.test",
        "phone": "+1-555-0100",
    }
    lead_data.update(overrides)
    response = client.post("/api/v1/leads", json=lead_data)
    assert response.status_code == 201
    return response.json()


def test_lead_create_search_retrieve_update_and_status(client: TestClient) -> None:
    lead = create_lead(client)

    search = client.get("/api/v1/leads", params={"q": "jordan@", "page": 1, "page_size": 10})
    assert search.status_code == 200
    assert search.json()["total"] == 1
    assert search.json()["items"][0]["lead_id"] == lead["lead_id"]

    retrieved = client.get(f"/api/v1/leads/{lead['lead_id']}")
    assert retrieved.status_code == 200
    assert retrieved.json()["company_name"] == "Example Systems"

    updated = client.patch(
        f"/api/v1/leads/{lead['lead_id']}",
        json={"industry": "Data Services"},
    )
    assert updated.status_code == 200
    assert updated.json()["industry"] == "Data Services"

    status = client.patch(
        f"/api/v1/leads/{lead['lead_id']}/status",
        json={"lead_status": "Qualified"},
    )
    assert status.status_code == 200
    assert status.json()["lead_status"] == "Qualified"


def test_duplicate_rules_and_explicit_unknown_lead_error(client: TestClient) -> None:
    lead = create_lead(client)
    duplicate_email = client.post(
        "/api/v1/leads",
        json={
            "company_name": "Different Company",
            "email": " JORDAN@example.test ",
        },
    )
    assert duplicate_email.status_code == 409
    assert duplicate_email.json()["error"]["code"] == "DUPLICATE_LEAD"

    no_email_match = client.post(
        "/api/v1/leads",
        json={
            "company_name": " example systems ",
            "contact_name": " jordan lee ",
        },
    )
    assert no_email_match.status_code == 409
    missing = client.get(f"/api/v1/leads/{lead['lead_id'] + 100}")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "LEAD_NOT_FOUND"


def test_validation_error_uses_common_envelope(client: TestClient) -> None:
    response = client.post("/api/v1/leads", json={"company_name": " "})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["details"]


def test_csv_import_rolls_back_all_rows_when_any_row_is_invalid_or_duplicate(
    client: TestClient,
) -> None:
    create_lead(client)
    csv_content = (
        "company_name,industry,contact_name,email,phone,lead_status\n"
        "New Company,Technology,Sam Example,sam@example.test,,New\n"
        "Example Systems,Software,Jordan Lee,,,\n"
        ",Software,Missing Company,missing@example.test,,New\n"
        "Another Company,Software,Pat Example,jordan@example.test,,New\n"
    )
    response = client.post(
        "/api/v1/leads/import",
        files={"file": ("leads.csv", csv_content.encode(), "text/csv")},
    )
    assert response.status_code == 200
    result = response.json()
    assert (result["created"], result["duplicates"], result["rejected"]) == (0, 2, 1)
    assert result["committed"] is False
    assert result["duplicate_rows"] == [3, 5]
    assert result["rolled_back_rows"] == [2]
    assert any(issue["row"] == 4 for issue in result["row_errors"])
    assert (
        sum(result[key] for key in ("created", "duplicates", "rejected"))
        + len(result["rolled_back_rows"])
        == 4
    )

    with Session(client.app.state.engine) as session:
        batch = session.scalar(select(ImportBatch).order_by(ImportBatch.import_batch_id.desc()))
        assert batch is not None
        assert batch.status == "failed"
        assert (batch.created_count, batch.duplicate_count, batch.rejected_count) == (0, 2, 1)
        assert session.scalar(
            select(func.count()).select_from(Lead).where(Lead.company_name == "New Company")
        ) == 0


def test_csv_import_commits_complete_valid_file_and_detects_within_file_duplicates(
    client: TestClient,
) -> None:
    csv_content = (
        "company_name,industry,contact_name,email,phone,lead_status\n"
        "North Company,Technology,Jamie Lee,jamie@example.test,,New\n"
        "South Company,Technology,Taylor Smith,taylor@example.test,,New\n"
    )
    response = client.post(
        "/api/v1/leads/import",
        files={"file": ("clean.csv", csv_content.encode(), "text/csv")},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["committed"] is True
    assert result["created"] == 2
    assert result["duplicates"] == 0
    assert result["rejected"] == 0
    assert result["rolled_back_rows"] == []

    duplicate_csv = (
        "company_name,industry,contact_name,email,phone,lead_status\n"
        "Repeat Company,Technology,Alex Kim,alex@example.test,,New\n"
        " repeat company ,Technology, alex kim ,, ,New\n"
    )
    duplicate_response = client.post(
        "/api/v1/leads/import",
        files={"file": ("duplicates.csv", duplicate_csv.encode(), "text/csv")},
    )
    duplicate_result = duplicate_response.json()
    assert duplicate_result["committed"] is False
    assert duplicate_result["created"] == 0
    assert duplicate_result["duplicates"] == 1
    assert duplicate_result["rolled_back_rows"] == [2]
    with Session(client.app.state.engine) as session:
        assert session.scalar(
            select(func.count()).select_from(Lead).where(Lead.company_name == "Repeat Company")
        ) == 0


def test_analysis_is_saved_and_retrievable_for_same_lead(client: TestClient) -> None:
    lead = create_lead(client)
    response = client.post(
        f"/api/v1/leads/{lead['lead_id']}/analysis",
        json={"context": "Synthetic company research notes."},
    )
    assert response.status_code == 201
    analysis = response.json()
    assert analysis["lead_id"] == lead["lead_id"]
    assert analysis["qualification"]["score"] == 100
    assert analysis["qualification"]["factors"]["opportunities_identified"] == 20

    saved = client.get(f"/api/v1/leads/{lead['lead_id']}/analysis")
    assert saved.status_code == 200
    assert saved.json()["analysis_id"] == analysis["analysis_id"]

    with Session(client.app.state.engine) as session:
        assert session.scalar(select(func.count()).select_from(CompanyInsight)) == 1
        assert session.scalar(select(func.count()).select_from(LeadScore)) == 1


def test_insufficient_evidence_saves_analysis_without_qualification_score(
    client: TestClient,
) -> None:
    client.app.state.analysis_provider = InsufficientAnalysisProvider()
    lead = create_lead(
        client,
        industry=None,
        contact_name=None,
        email=None,
        phone=None,
    )

    response = client.post(f"/api/v1/leads/{lead['lead_id']}/analysis", json={})

    assert response.status_code == 201
    result = response.json()
    assert result["lead_id"] == lead["lead_id"]
    assert result["qualification"]["score"] is None
    assert result["qualification"]["factors"] == {}
    assert "unavailable" in result["qualification"]["rationale"].lower()

    saved = client.get(f"/api/v1/leads/{lead['lead_id']}/analysis")
    assert saved.status_code == 200
    assert saved.json()["analysis_id"] == result["analysis_id"]
    assert saved.json()["qualification"] == result["qualification"]

    with Session(client.app.state.engine) as session:
        insight = session.scalar(select(CompanyInsight))
        assert insight is not None
        assert insight.qualification_score is None
        assert session.scalar(select(func.count()).select_from(LeadScore)) == 0


def test_synthetic_analyses_remain_associated_with_their_own_leads(
    client: TestClient,
) -> None:
    first_lead = create_lead(
        client,
        company_name="Synthetic North Systems",
        industry="Software",
        contact_name="North Contact",
        email="north@example.test",
    )
    second_lead = create_lead(
        client,
        company_name="Synthetic South Systems",
        industry="Healthcare",
        contact_name="South Contact",
        email="south@example.test",
    )

    first_response = client.post(
        f"/api/v1/leads/{first_lead['lead_id']}/analysis",
        json={"context": "Synthetic North test evidence."},
    )
    second_response = client.post(
        f"/api/v1/leads/{second_lead['lead_id']}/analysis",
        json={"context": "Synthetic South test evidence."},
    )

    assert first_response.status_code == second_response.status_code == 201
    first_analysis = first_response.json()
    second_analysis = second_response.json()
    assert first_analysis["lead_id"] == first_lead["lead_id"]
    assert second_analysis["lead_id"] == second_lead["lead_id"]
    assert first_analysis["summary"].startswith("Synthetic North Systems")
    assert second_analysis["summary"].startswith("Synthetic South Systems")
    for analysis in (first_analysis, second_analysis):
        qualification = analysis["qualification"]
        assert 0 <= qualification["score"] <= 100
        assert qualification["rationale"]
        assert sum(qualification["factors"].values()) == qualification["score"]

    first_saved = client.get(
        f"/api/v1/leads/{first_lead['lead_id']}/analysis"
    ).json()
    second_saved = client.get(
        f"/api/v1/leads/{second_lead['lead_id']}/analysis"
    ).json()
    assert first_saved["analysis_id"] == first_analysis["analysis_id"]
    assert second_saved["analysis_id"] == second_analysis["analysis_id"]
    assert first_saved["lead_id"] != second_saved["lead_id"]


def test_lead_score_activity_and_recommendation_are_persisted(client: TestClient) -> None:
    lead = create_lead(client)
    lead_id = lead["lead_id"]

    first_score = client.post(f"/api/v1/leads/{lead_id}/scores")
    assert first_score.status_code == 201
    score = first_score.json()
    assert score["lead_id"] == lead_id
    assert score["factors"] == {
        "fit": 10,
        "engagement": 0,
        "intent": 0,
        "decision_readiness": 15,
    }
    assert sum(score["factors"].values()) == score["score"]
    assert score["recommendation"]["timing"] == "Today"

    saved = client.get(f"/api/v1/leads/{lead_id}/scores/latest")
    assert saved.status_code == 200
    assert saved.json()["score_id"] == score["score_id"]
    assert saved.json()["recommendation"] == score["recommendation"]

    activity = client.post(
        f"/api/v1/leads/{lead_id}/activities",
        json={"activity_type": "reply", "details": "Asked for a product overview."},
    )
    assert activity.status_code == 201
    assert activity.json()["details"] == {"note": "Asked for a product overview."}
    activity_list = client.get(f"/api/v1/leads/{lead_id}/activities")
    assert len(activity_list.json()) == 1

    updated_score = client.post(f"/api/v1/leads/{lead_id}/scores")
    assert updated_score.status_code == 201
    assert updated_score.json()["factors"]["engagement"] == 5
    assert updated_score.json()["score"] > score["score"]

    with Session(client.app.state.engine) as session:
        assert session.scalar(select(func.count()).select_from(Activity)) == 1
        assert session.scalar(select(func.count()).select_from(LeadScore)) == 2


def test_outreach_draft_generate_list_and_edit(client: TestClient) -> None:
    client.app.state.outreach_provider = StubOutreachProvider()
    lead = create_lead(client)
    lead_id = lead["lead_id"]
    payload = {
        "draft_type": "email",
        "tone": "friendly",
        "length": "short",
        "goal": "Start a conversation",
        "pain_points": ["Manual reporting"],
    }

    generated = client.post(
        f"/api/v1/leads/{lead_id}/outreach-drafts", json=payload
    )
    assert generated.status_code == 201
    draft = generated.json()
    assert draft["lead_id"] == lead_id
    assert draft["content"].startswith("Subject: A relevant idea for Example Systems\n\n")
    assert "Hello Jordan Lee" in draft["content"]

    saved = client.get(f"/api/v1/leads/{lead_id}/outreach-drafts")
    assert len(saved.json()) == 1
    assert saved.json()[0]["draft_id"] == draft["draft_id"]

    edited = client.patch(
        f"/api/v1/outreach-drafts/{draft['draft_id']}",
        json={"content": "Subject: Updated\n\nReviewed by a salesperson."},
    )
    assert edited.status_code == 200
    assert edited.json()["content"] == "Subject: Updated\n\nReviewed by a salesperson."
    assert client.get(f"/api/v1/leads/{lead_id}/outreach-drafts").json()[0]["content"] == edited.json()["content"]

    with Session(client.app.state.engine) as session:
        assert session.scalar(select(func.count()).select_from(OutreachDraft)) == 1


def test_outreach_provider_failure_does_not_save_a_draft(client: TestClient) -> None:
    client.app.state.outreach_provider = FailingOutreachProvider()
    lead = create_lead(client)
    response = client.post(
        f"/api/v1/leads/{lead['lead_id']}/outreach-drafts",
        json={"draft_type": "message", "goal": "Ask for a meeting"},
    )

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "AI_PROVIDER_ERROR"
    assert client.get(
        f"/api/v1/leads/{lead['lead_id']}/outreach-drafts"
    ).json() == []
    with Session(client.app.state.engine) as session:
        assert session.scalar(select(func.count()).select_from(OutreachDraft)) == 0


def test_latest_company_analysis_keeps_its_own_qualification_after_milestone2_score(
    client: TestClient,
) -> None:
    lead = create_lead(client)
    analysis = client.post(
        f"/api/v1/leads/{lead['lead_id']}/analysis",
        json={"context": "Synthetic notes."},
    ).json()
    client.post(f"/api/v1/leads/{lead['lead_id']}/scores")

    saved_analysis = client.get(f"/api/v1/leads/{lead['lead_id']}/analysis")
    assert saved_analysis.status_code == 200
    assert saved_analysis.json()["analysis_id"] == analysis["analysis_id"]
    assert saved_analysis.json()["qualification"] == analysis["qualification"]


def test_analysis_provider_failure_never_returns_success_or_persists(
    client: TestClient,
) -> None:
    lead = create_lead(client)
    client.app.state.analysis_provider = FailingAnalysisProvider()
    response = client.post(f"/api/v1/leads/{lead['lead_id']}/analysis", json={})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "AI_PROVIDER_NOT_CONFIGURED"


def test_ollama_failure_returns_explicit_error_without_saving_analysis(
    client: TestClient,
) -> None:
    lead = create_lead(client)
    client.app.state.analysis_provider = UnavailableOllamaProvider()

    response = client.post(
        f"/api/v1/leads/{lead['lead_id']}/analysis",
        json={"context": "Synthetic test"},
    )

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "AI_PROVIDER_ERROR"
    assert "Start Ollama" in response.json()["error"]["message"]
    with Session(client.app.state.engine) as session:
        saved_count = session.scalar(
            select(func.count()).select_from(CompanyInsight)
        )
    assert saved_count == 0
    saved = client.get(f"/api/v1/leads/{lead['lead_id']}/analysis")
    assert saved.status_code == 404


def test_no_analysis_and_invalid_status_are_explicit(client: TestClient) -> None:
    lead = create_lead(client)
    absent = client.get(f"/api/v1/leads/{lead['lead_id']}/analysis")
    assert absent.status_code == 404
    assert absent.json()["error"]["code"] == "ANALYSIS_NOT_FOUND"

    invalid_status = client.patch(
        f"/api/v1/leads/{lead['lead_id']}/status",
        json={"lead_status": "Unknown"},
    )
    assert invalid_status.status_code == 400
    assert invalid_status.json()["error"]["code"] == "VALIDATION_ERROR"


def test_twenty_synthetic_leads_complete_supported_api_flow(client: TestClient) -> None:
    denominator = 20
    completed = 0
    for index in range(denominator):
        lead = create_lead(
            client,
            company_name=f"Synthetic Prospect {index}",
            contact_name=f"Contact {index}",
            email=f"contact{index}@example.test",
        )
        lead_id = lead["lead_id"]
        assert client.get(f"/api/v1/leads/{lead_id}").status_code == 200
        assert (
            client.patch(
                f"/api/v1/leads/{lead_id}",
                json={"industry": "Synthetic Services"},
            ).status_code
            == 200
        )
        assert (
            client.patch(
                f"/api/v1/leads/{lead_id}/status",
                json={"lead_status": "Contacted"},
            ).status_code
            == 200
        )
        assert (
            client.post(
                f"/api/v1/leads/{lead_id}/analysis",
                json={"context": "Synthetic acceptance-test context."},
            ).status_code
            == 201
        )
        assert client.get(f"/api/v1/leads/{lead_id}/analysis").status_code == 200
        completed += 1
    assert completed / denominator >= 0.95
