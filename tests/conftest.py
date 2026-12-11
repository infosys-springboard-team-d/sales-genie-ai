from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
import sys
from pathlib import Path

import pytest
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from api.analysis import AnalysisContent
from api.conversations import ConversationContent
from api.outreach import OutreachContent
from api.schemas import OutreachGenerationRequest
from db.database import create_database_engine
from db.models import Base, Lead
from main import create_app


class MockAnalysisProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        return AnalysisContent(
            summary=f"{lead.company_name} is a B2B company evaluating sales automation.",
            potential_needs=["Manual lead tracking", "Slow follow-up cadence"],
            opportunities=["Automate pipeline scoring and outreach drafts"],
        )


class FailingAnalysisProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        from api.analysis import AnalysisProviderError
        raise AnalysisProviderError("Mocked AI provider unavailable.")


class MockOutreachProvider:
    def generate(self, lead: Lead, request: OutreachGenerationRequest) -> OutreachContent:
        return OutreachContent(
            subject=f"Quick idea for {lead.company_name}" if request.draft_type == "email" else None,
            body=f"Hi {lead.contact_name or 'there'}, let's connect on {request.goal}.",
        )


class MockConversationProvider:
    def summarize(self, interaction_type: str, transcript: str) -> ConversationContent:
        return ConversationContent(
            summary=f"Summarized {interaction_type} covering product fit and timeline.",
            key_points=["Needs executive KPI dashboard", "Evaluating Q1 rollout"],
            action_items=["Send pricing proposal and schedule technical review"],
        )


class MockCrmProvider:
    def __init__(self, *, configured: bool = True, fail_activities: bool = False) -> None:
        self.configured = configured
        self.fail_activities = fail_activities
        self.status_mapping = {"New": "lead", "Proposal": "proposal"}
        self.deal_stage_mapping = {"Proposal": "decisionmakerboughtin"}

    def is_configured(self) -> bool:
        return self.configured

    def stage_for_status(self, status: str) -> str | None:
        return self.deal_stage_mapping.get(status)

    def sync_contact(self, lead: Lead, external_id: str | None) -> str:
        return external_id or f"mock-contact-{lead.lead_id}"

    def sync_activity(
        self, contact_external_id: str, summary_text: str, occurred_at: datetime | None
    ) -> str:
        if self.fail_activities:
            from api.crm import CrmProviderError
            raise CrmProviderError("CRM_ACTIVITY_ERROR", "Mocked activity sync failure.")
        return f"mock-act-{contact_external_id}"

    def sync_deal_stage(self, deal_id: str, stage: str) -> str:
        return deal_id


def route_endpoint(app, path: str, method: str = "GET"):
    for included_route in app.routes:
        routes = getattr(included_route, "original_router", None)
        candidates = routes.routes if routes is not None else (included_route,)
        for route in candidates:
            if (
                getattr(route, "path", None) == path
                and method in getattr(route, "methods", set())
            ):
                return route.endpoint
    raise AssertionError(f"Route {method} {path} not found")


@pytest.fixture
def isolated_app():
    engine = create_database_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        analysis_provider=MockAnalysisProvider(),
        outreach_provider=MockOutreachProvider(),
        conversation_provider=MockConversationProvider(),
        crm_providers={
            "salesforce": MockCrmProvider(),
            "hubspot": MockCrmProvider(),
        },
    )
    fake_request = SimpleNamespace(app=app)
    try:
        yield app, engine, fake_request
    finally:
        engine.dispose()


@pytest.fixture
def db_session(isolated_app) -> Session:
    _app, engine, _req = isolated_app
    with Session(engine) as session:
        yield session
