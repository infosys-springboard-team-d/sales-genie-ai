from __future__ import annotations

import re
from datetime import datetime, timezone
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class LeadStatus(str, Enum):
    NEW = "New"
    CONTACTED = "Contacted"
    QUALIFIED = "Qualified"
    PROPOSAL = "Proposal"
    WON = "Won"
    LOST = "Lost"


class SignupRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=12, max_length=256)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("email")
    @classmethod
    def email_is_valid(cls, value: str) -> str:
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Must be a valid email address.")
        return value


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=256)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("email")
    @classmethod
    def email_is_valid(cls, value: str) -> str:
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Must be a valid email address.")
        return value


class AuthUserOut(BaseModel):
    user_id: int
    email: str
    role: str
    status: str


class SignupOut(BaseModel):
    message: str


class LoginOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    user: AuthUserOut


class AdminUserOut(BaseModel):
    user_id: int
    email: str
    status: str
    created_at: datetime


class LeadCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_name: str = Field(min_length=1, max_length=255)
    industry: str | None = Field(default=None, max_length=120)
    contact_name: str | None = Field(default=None, max_length=255)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=64)
    estimated_value: float | None = Field(default=None, ge=0)
    lead_status: LeadStatus = LeadStatus.NEW
    estimated_value: float | None = Field(default=None, ge=0)

    @field_validator("company_name", "industry", "contact_name", "email", "phone", mode="before")
    @classmethod
    def normalize_text(cls, value: object) -> object:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("company_name")
    @classmethod
    def company_name_is_required(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("company_name is required.")
        return value

    @field_validator("email")
    @classmethod
    def email_is_valid(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Must be a valid email address.")
        return value


class CsvLeadInput(LeadCreate):
    lead_status: LeadStatus = LeadStatus.NEW

    @field_validator("lead_status", mode="before")
    @classmethod
    def blank_status_uses_default(cls, value: object) -> object:
        if value is None or (isinstance(value, str) and not value.strip()):
            return LeadStatus.NEW
        return value.strip() if isinstance(value, str) else value


class LeadPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_name: str | None = Field(default=None, min_length=1, max_length=255)
    industry: str | None = Field(default=None, max_length=120)
    contact_name: str | None = Field(default=None, max_length=255)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=64)
    estimated_value: float | None = Field(default=None, ge=0)

    @field_validator("company_name", "industry", "contact_name", "email", "phone", mode="before")
    @classmethod
    def normalize_text(cls, value: object) -> object:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("email")
    @classmethod
    def email_is_valid(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Must be a valid email address.")
        return value


class LeadStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lead_status: LeadStatus


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lead_id: int
    company_name: str
    industry: str | None
    contact_name: str | None
    email: str | None
    phone: str | None
    lead_status: LeadStatus
    estimated_value: float | None = None
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at")
    @classmethod
    def timestamps_are_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class LeadPage(BaseModel):
    items: list[LeadOut]
    page: int
    page_size: int
    total: int


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    context: str | None = Field(default=None, max_length=5000)

    @field_validator("context", mode="before")
    @classmethod
    def normalize_context(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or None
        return value


class QualificationOut(BaseModel):
    score: int | None = Field(ge=0, le=100)
    rationale: str
    factors: dict[str, int]


class AnalysisOut(BaseModel):
    analysis_id: int
    lead_id: int
    summary: str
    potential_needs: list[str]
    opportunities: list[str]
    qualification: QualificationOut
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class ImportRowIssue(BaseModel):
    row: int
    code: str
    message: str


class ImportResult(BaseModel):
    created: int
    duplicates: int
    rejected: int
    committed: bool
    row_errors: list[ImportRowIssue]
    duplicate_rows: list[int]
    rolled_back_rows: list[int]


class LeadScoreRecommendation(BaseModel):
    action: str
    timing: str
    channel: str
    rationale: str


class LeadScoreOut(BaseModel):
    score_id: int
    lead_id: int
    score: int = Field(ge=0, le=100)
    score_label: Literal["low", "moderate", "high"]
    rationale: str
    factors: dict[str, int]
    recommendation: LeadScoreRecommendation
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def score_timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class ActivityCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    activity_type: Literal["call", "email", "meeting", "reply", "note"]
    details: str | None = Field(default=None, max_length=2000)

    @field_validator("details", mode="before")
    @classmethod
    def normalize_activity_details(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or None
        return value


class ActivityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    activity_id: int
    lead_id: int
    activity_type: str
    details: dict[str, str]
    occurred_at: datetime

    @field_validator("occurred_at")
    @classmethod
    def activity_timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class OutreachGenerationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    draft_type: Literal["email", "message"] = "email"
    tone: Literal["professional", "friendly", "concise", "persuasive"] = "professional"
    length: Literal["short", "medium", "long"] = "medium"
    goal: str = Field(min_length=1, max_length=500)
    pain_points: list[str] = Field(default_factory=list, max_length=10)

    @field_validator("goal")
    @classmethod
    def normalize_goal(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("goal cannot be blank.")
        return normalized

    @field_validator("pain_points")
    @classmethod
    def normalize_pain_points(cls, values: list[str]) -> list[str]:
        normalized = [value.strip() for value in values if value.strip()]
        if any(len(value) > 500 for value in normalized):
            raise ValueError("Each pain point must be at most 500 characters.")
        return normalized


class OutreachDraftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    draft_id: int
    lead_id: int
    draft_type: Literal["email", "message"]
    content: str
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def outreach_timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class OutreachDraftUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=1, max_length=6000)

    @field_validator("content")
    @classmethod
    def normalize_draft_content(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("content cannot be blank.")
        return normalized


class ConversationSummaryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    interaction_type: Literal["call", "meeting"] = "call"
    transcript: str = Field(min_length=1, max_length=40000)

    @field_validator("transcript")
    @classmethod
    def normalize_transcript(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("transcript cannot be blank.")
        return normalized


class ConversationSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    summary_id: int
    lead_id: int
    interaction_type: Literal["call", "meeting"]
    summary: str
    key_points: list[str]
    action_items: list[str]
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def conversation_timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class CrmSyncRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: Literal["salesforce", "hubspot"]
    include_activities: bool = True
    deal_id: str | None = Field(default=None, max_length=128)

    @field_validator("deal_id", mode="before")
    @classmethod
    def normalize_deal_id(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or None
        return value


class CrmSyncOperationOut(BaseModel):
    entity_type: Literal["contact", "activity", "deal_stage"]
    status: Literal["succeeded", "failed"]
    external_id: str | None = None
    error_code: str | None = None


class CrmSyncOut(BaseModel):
    provider: Literal["salesforce", "hubspot"]
    status: Literal["succeeded", "partial"]
    contact_external_id: str
    activities_synced: int
    activities_failed: int
    deal_stage_status: Literal["not_requested", "succeeded", "failed"]
    operations: list[CrmSyncOperationOut]


class CrmSyncLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    crm_sync_log_id: int
    lead_id: int | None
    provider: Literal["salesforce", "hubspot"]
    entity_type: Literal["contact", "activity", "deal_stage"]
    record_ref: str
    status: Literal["succeeded", "failed"]
    external_id: str | None
    error_code: str | None
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def crm_sync_timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


AnalyticsPeriod = Literal["this_month", "this_quarter", "this_year", "all_time"]


class PipelineLeadCardOut(BaseModel):
    lead_id: int
    company_name: str
    contact_name: str | None
    industry: str | None
    lead_status: LeadStatus
    estimated_value: float | None
    latest_score: int | None
    updated_at: datetime


class PipelineStageOut(BaseModel):
    stage: LeadStatus
    label: str
    count: int
    total_value: float
    leads: list[PipelineLeadCardOut]


class FollowUpRecommendationOut(BaseModel):
    lead_id: int
    company_name: str
    contact_name: str | None
    lead_status: LeadStatus
    priority: Literal["High Priority", "Medium Priority", "Low Priority"]
    title: str
    reason: str
    suggested_action: str
    recommended_channel: Literal["email", "call", "meeting", "review"]
    score: int | None = None
    timestamp: datetime


class AnalyticsKpisOut(BaseModel):
    total_leads: int
    active_leads: int
    won_leads: int
    lost_leads: int
    conversion_rate: float
    conversion_rate_delta: float | None = None
    pipeline_value: float
    pipeline_value_delta_pct: float | None = None
    valued_leads_count: int
    avg_response_time_hours: float | None = None
    avg_response_time_delta_minutes: float | None = None
    avg_sales_cycle_days: float | None = None
    avg_sales_cycle_delta_days: float | None = None


class AnalyticsSummaryOut(BaseModel):
    period: AnalyticsPeriod
    analytics_id: int | None = None
    computed_at: datetime
    kpis: AnalyticsKpisOut
    pipeline: list[PipelineStageOut]
    follow_up_recommendations: list[FollowUpRecommendationOut]
    recent_automation_activity: list["AutomationActivityItemOut"] = Field(default_factory=list)


class AutomationActivityItemOut(BaseModel):
    kind: Literal["insight", "score", "outreach", "conversation", "snapshot"]
    title: str
    description: str
    timestamp: datetime
    lead_id: int | None = None


class SalesAnalyticsSnapshotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    analytics_id: int
    period: AnalyticsPeriod
    total_leads: int
    won_leads: int
    conversion_rate: float
    pipeline_value: float
    avg_response_time_hours: float | None
    avg_sales_cycle_days: float | None
    stage_breakdown: dict[str, object]
    follow_up_recommendations: list[dict[str, object]]
    computed_at: datetime

    @field_validator("computed_at")
    @classmethod
    def analytics_timestamp_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
