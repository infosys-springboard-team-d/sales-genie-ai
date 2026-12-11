from __future__ import annotations

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from api.analysis import AnalysisContent
from api.conversations import ConversationContent
from api.outreach import OutreachContent
from api.schemas import (
    ActivityCreate,
    AnalysisRequest,
    ConversationSummaryRequest,
    CrmSyncRequest,
    LeadCreate,
    LeadPatch,
    LeadStatusUpdate,
    OutreachGenerationRequest,
)
from db.database import create_database_engine
from db.models import (
    Activity,
    Base,
    CompanyInsight,
    ConversationSummary,
    CrmSyncLog,
    Lead,
    LeadScore,
    OutreachDraft,
    SalesAnalytics,
)
from main import create_app


def _make_test_app():
    engine = create_database_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    app = create_app(engine=engine)
    return app, engine


def _route_endpoint(app, path: str, method: str = "GET"):
    for included_route in app.routes:
        original_router = getattr(included_route, "original_router", None)
        candidates = (
            original_router.routes if original_router is not None else (included_route,)
        )
        for route in candidates:
            if (
                getattr(route, "path", None) == path
                and method in getattr(route, "methods", set())
            ):
                return route.endpoint
    raise AssertionError(f"Route {method} {path} not found")


def test_analytics_summary_empty_db_does_not_fabricate_metrics() -> None:
    app, engine = _make_test_app()
    get_summary = _route_endpoint(app, "/api/v1/analytics/summary", "GET")
    try:
        with Session(engine) as session:
            data = get_summary(session=session, period="all_time", persist=False).model_dump(
                mode="json"
            )
        assert data["period"] == "all_time"
        kpis = data["kpis"]
        assert kpis["total_leads"] == 0
        assert kpis["won_leads"] == 0
        assert kpis["conversion_rate"] == 0.0
        assert kpis["pipeline_value"] == 0.0
        assert kpis["avg_response_time_hours"] is None
        assert kpis["avg_sales_cycle_days"] is None
        assert len(data["pipeline"]) == 5
        assert data["follow_up_recommendations"] == []
    finally:
        engine.dispose()


def test_analytics_kpis_pipeline_recommendations_and_persistence() -> None:
    app, engine = _make_test_app()
    create_lead = _route_endpoint(app, "/api/v1/leads", "POST")
    update_lead = _route_endpoint(app, "/api/v1/leads/{lead_id}", "PATCH")
    get_summary = _route_endpoint(app, "/api/v1/analytics/summary", "GET")
    refresh_snapshot = _route_endpoint(app, "/api/v1/analytics/refresh", "POST")
    list_history = _route_endpoint(app, "/api/v1/analytics/history", "GET")
    list_recs = _route_endpoint(app, "/api/v1/analytics/recommendations", "GET")

    now = datetime.now(timezone.utc)
    try:
        with Session(engine) as session:
            # Verify optional estimated_value via create_lead and update_lead
            created = create_lead(
                payload=LeadCreate(
                    company_name="Acme Corp",
                    industry="Software",
                    contact_name="Alex Rivera",
                    email="alex@acme.test",
                    estimated_value=100_000.0,
                ),
                session=session,
            )
            updated = update_lead(
                lead_id=created.lead_id,
                payload=LeadPatch(estimated_value=120_000.0),
                session=session,
            )
            assert updated.estimated_value == 120_000.0

            lead_new = session.get(Lead, created.lead_id)
            assert lead_new is not None
            lead_new.created_at = now - timedelta(days=5)
            lead_new.updated_at = now - timedelta(days=5)

            lead_prop = Lead(
                company_name="TechCorp",
                industry="FinTech",
                contact_name="Sarah Johnson",
                email="sarah@techcorp.test",
                lead_status="Proposal",
                estimated_value=250_000.0,
                created_at=now - timedelta(days=10),
                updated_at=now - timedelta(hours=2),
            )
            lead_won = Lead(
                company_name="NexGen",
                industry="AI",
                contact_name="Jordan Lee",
                email="jordan@nexgen.test",
                lead_status="Won",
                estimated_value=350_000.0,
                created_at=now - timedelta(days=28),
                updated_at=now,
            )
            lead_lost = Lead(
                company_name="LostCo",
                industry="Retail",
                lead_status="Lost",
                estimated_value=999_000.0,
                created_at=now - timedelta(days=15),
                updated_at=now - timedelta(days=1),
            )
            session.add_all([lead_prop, lead_won, lead_lost])
            session.flush()

            # 2-hour response time on lead_prop, 4-hour response time on lead_won -> avg 3.0h
            session.add_all(
                [
                    Activity(
                        lead_id=lead_prop.lead_id,
                        activity_type="email",
                        details={"note": "Initial outreach"},
                        occurred_at=lead_prop.created_at + timedelta(hours=2),
                    ),
                    Activity(
                        lead_id=lead_won.lead_id,
                        activity_type="call",
                        details={"note": "Discovery call"},
                        occurred_at=lead_won.created_at + timedelta(hours=4),
                    ),
                    ConversationSummary(
                        lead_id=lead_prop.lead_id,
                        interaction_type="meeting",
                        summary="Discussed technical requirements.",
                        key_points=["SOC2 compliance needed"],
                        action_items=["Send security whitepaper and schedule technical call"],
                    ),
                    LeadScore(
                        lead_id=lead_prop.lead_id,
                        score=84,
                        rationale="Strong fit and active proposal.",
                        factors={"fit": 22, "engagement": 20, "intent": 22, "decision_readiness": 20},
                        recommendation={
                            "action": "Schedule technical review",
                            "timing": "Within 24 hours",
                            "channel": "call",
                            "rationale": "Proposal stage with high score",
                        },
                    ),
                    CompanyInsight(
                        lead_id=lead_new.lead_id,
                        summary="Acme Corp builds workflow tools.",
                        potential_needs=["Pipeline automation"],
                        opportunities=["Consolidate CRM reporting"],
                        qualification_score=70,
                        qualification_rationale="Good fit",
                    ),
                ]
            )
            session.commit()

            # 1. Summary endpoint
            body = get_summary(session=session, period="all_time", persist=False).model_dump(
                mode="json"
            )
            kpis = body["kpis"]
            assert kpis["total_leads"] == 4
            assert kpis["won_leads"] == 1
            assert kpis["lost_leads"] == 1
            assert kpis["active_leads"] == 2
            assert kpis["conversion_rate"] == 25.0
            # Pipeline excludes LostCo (999k) -> 120k + 250k + 350k = 720k
            assert kpis["pipeline_value"] == 720_000.0
            assert kpis["valued_leads_count"] == 3
            assert kpis["avg_response_time_hours"] == 3.0
            assert kpis["avg_sales_cycle_days"] == 28.0

            stages = {stage["stage"]: stage for stage in body["pipeline"]}
            assert stages["New"]["count"] == 1
            assert stages["Proposal"]["count"] == 1
            assert stages["Won"]["count"] == 1
            assert stages["Proposal"]["leads"][0]["company_name"] == "TechCorp"
            assert stages["Proposal"]["leads"][0]["latest_score"] == 84

            recs = body["follow_up_recommendations"]
            assert len(recs) >= 2
            assert recs[0]["company_name"] == "TechCorp"
            assert recs[0]["priority"] == "High Priority"
            assert "security whitepaper" in recs[0]["suggested_action"].lower()

            # 2. Persist snapshot via POST /api/v1/analytics/refresh
            refresh_body = refresh_snapshot(session=session, period="this_month").model_dump(
                mode="json"
            )
            assert refresh_body["analytics_id"] is not None

            # 3. Retrieve history from Sales_Analytics table
            history = list_history(session=session, period=None, limit=20)
            assert len(history) == 1
            assert history[0].analytics_id == refresh_body["analytics_id"]
            assert history[0].period == "this_month"

            # 4. Recommendations endpoint
            recs_out = list_recs(session=session, period="all_time", limit=12)
            assert len(recs_out) >= 2

            assert session.query(SalesAnalytics).count() == 1
    finally:
        engine.dispose()


class _StubAnalysisProvider:
    def analyze(self, lead: Lead, context: str | None) -> AnalysisContent:
        return AnalysisContent(
            summary=f"{lead.company_name} is evaluating workflow automation.",
            potential_needs=["Unified lead tracking"],
            opportunities=["Consolidate sales analytics"],
        )


class _StubOutreachProvider:
    def generate(self, lead: Lead, request: OutreachGenerationRequest) -> OutreachContent:
        return OutreachContent(
            subject=f"Streamlining {lead.company_name} sales workflow",
            body=f"Hello {lead.contact_name or 'there'}, let's discuss your pipeline goals.",
        )


class _StubConversationProvider:
    def summarize(self, interaction_type: str, transcript: str) -> ConversationContent:
        return ConversationContent(
            summary="Discovery call covered analytics and CRM sync requirements.",
            key_points=["Needs executive KPI dashboard"],
            action_items=["Send implementation timeline and pricing proposal"],
        )


class _StubCrmProvider:
    configured = True
    status_mapping = {"Proposal": "proposal"}
    deal_stage_mapping = {"Proposal": "decisionmakerboughtin"}

    def is_configured(self) -> bool:
        return True

    def stage_for_status(self, status: str) -> str | None:
        return self.deal_stage_mapping.get(status)

    def sync_contact(self, lead: Lead, external_id: str | None) -> str:
        return external_id or f"crm-contact-{lead.lead_id}"

    def sync_activity(self, contact_external_id: str, summary_text: str, occurred_at: datetime | None) -> str:
        return f"crm-act-{contact_external_id}"

    def sync_deal_stage(self, deal_id: str, stage: str) -> str:
        return deal_id


def test_end_to_end_six_module_integration() -> None:
    """Verify end-to-end data flow across all 6 SalesGenie modules."""
    engine = create_database_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        analysis_provider=_StubAnalysisProvider(),
        outreach_provider=_StubOutreachProvider(),
        conversation_provider=_StubConversationProvider(),
        crm_providers={"hubspot": _StubCrmProvider()},
    )
    fake_request = SimpleNamespace(app=app)

    create_lead = _route_endpoint(app, "/api/v1/leads", "POST")
    get_lead = _route_endpoint(app, "/api/v1/leads/{lead_id}", "GET")
    update_status = _route_endpoint(app, "/api/v1/leads/{lead_id}/status", "PATCH")
    analyze_lead = _route_endpoint(app, "/api/v1/leads/{lead_id}/analysis", "POST")
    get_analysis = _route_endpoint(app, "/api/v1/leads/{lead_id}/analysis", "GET")
    generate_outreach = _route_endpoint(app, "/api/v1/leads/{lead_id}/outreach-drafts", "POST")
    create_activity = _route_endpoint(app, "/api/v1/leads/{lead_id}/activities", "POST")
    create_score = _route_endpoint(app, "/api/v1/leads/{lead_id}/scores", "POST")
    get_score = _route_endpoint(app, "/api/v1/leads/{lead_id}/scores/latest", "GET")
    summarize_conv = _route_endpoint(app, "/api/v1/leads/{lead_id}/conversation-summaries", "POST")
    sync_crm = _route_endpoint(app, "/api/v1/leads/{lead_id}/crm-sync", "POST")
    list_crm_logs = _route_endpoint(app, "/api/v1/leads/{lead_id}/crm-sync-logs", "GET")
    get_summary = _route_endpoint(app, "/api/v1/analytics/summary", "GET")
    refresh_snapshot = _route_endpoint(app, "/api/v1/analytics/refresh", "POST")
    list_history = _route_endpoint(app, "/api/v1/analytics/history", "GET")

    try:
        with Session(engine) as session:
            # Module 1: Lead Management
            lead = create_lead(
                payload=LeadCreate(
                    company_name="Vertex Systems",
                    industry="SaaS",
                    contact_name="Maya Lin",
                    email="maya@vertex.test",
                    estimated_value=180_000.0,
                ),
                session=session,
            )
            fetched = get_lead(lead_id=lead.lead_id, session=session)
            assert fetched.company_name == "Vertex Systems"

            updated = update_status(
                lead_id=lead.lead_id,
                payload=LeadStatusUpdate(lead_status="Proposal"),
                session=session,
            )
            assert updated.lead_status == "Proposal"

            # Module 2: Lead Intelligence & Company Analysis
            analysis = analyze_lead(
                lead_id=lead.lead_id,
                payload=AnalysisRequest(context="Evaluating AI sales suite"),
                session=session,
                request=fake_request,
            )
            assert "Vertex Systems" in analysis.summary
            saved_analysis = get_analysis(lead_id=lead.lead_id, session=session)
            assert saved_analysis.analysis_id == analysis.analysis_id

            # Module 3: Outreach Generation & Activity Tracking
            draft = generate_outreach(
                lead_id=lead.lead_id,
                payload=OutreachGenerationRequest(
                    draft_type="email",
                    tone="professional",
                    goal="Schedule a product demo",
                ),
                session=session,
                request=fake_request,
            )
            assert "Subject:" in draft.content
            activity = create_activity(
                lead_id=lead.lead_id,
                payload=ActivityCreate(activity_type="call", details="Discovery call"),
                session=session,
            )
            assert activity.lead_id == lead.lead_id

            # Module 4: Lead Scoring & Recommendations
            score = create_score(lead_id=lead.lead_id, session=session)
            assert 0 <= score.score <= 100
            latest_score = get_score(lead_id=lead.lead_id, session=session)
            assert latest_score.score_id == score.score_id

            # Module 5: Conversation Intelligence & CRM Sync
            raw_transcript = "SECRET_TRANSCRIPT_TEXT_SHOULD_NOT_BE_STORED"
            conv = summarize_conv(
                lead_id=lead.lead_id,
                payload=ConversationSummaryRequest(
                    interaction_type="call",
                    transcript=raw_transcript,
                ),
                session=session,
                request=fake_request,
            )
            assert conv.action_items == ["Send implementation timeline and pricing proposal"]
            stored_conv = session.get(ConversationSummary, conv.summary_id)
            assert stored_conv is not None
            assert raw_transcript not in stored_conv.summary

            crm_result = sync_crm(
                lead_id=lead.lead_id,
                payload=CrmSyncRequest(provider="hubspot", deal_id="deal-99"),
                session=session,
                request=fake_request,
            )
            assert crm_result.status == "succeeded"
            crm_logs = list_crm_logs(lead_id=lead.lead_id, session=session)
            assert len(crm_logs) >= 1

            # Module 6: Dashboard & Sales Analytics
            summary = get_summary(session=session, period="all_time", persist=False).model_dump(
                mode="json"
            )
            assert summary["kpis"]["total_leads"] == 1
            assert summary["kpis"]["pipeline_value"] == 180_000.0
            stages = {s["stage"]: s for s in summary["pipeline"]}
            assert stages["Proposal"]["count"] == 1
            assert stages["Proposal"]["leads"][0]["latest_score"] == score.score
            assert len(summary["follow_up_recommendations"]) == 1
            assert len(summary["recent_automation_activity"]) >= 3

            snapshot = refresh_snapshot(session=session, period="all_time")
            assert snapshot.analytics_id is not None
            history = list_history(session=session, period="all_time", limit=10)
            assert len(history) == 1
            assert session.query(OutreachDraft).count() == 1
            assert session.query(CrmSyncLog).count() >= 1
    finally:
        engine.dispose()
