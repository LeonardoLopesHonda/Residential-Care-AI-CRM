from typing import Any, Literal

from pydantic import BaseModel, Field


IncidentType = Literal[
    "fall",
    "medication_error",
    "abuse_allegation",
    "elopement",
    "injury",
    "behavioral_event",
    "other",
]

RouteType = Literal[
    "family_notification_and_internal_review",
    "clinical_review_and_family_notification",
    "immediate_human_escalation_and_regulatory_review",
    "urgent_internal_review_and_family_notification",
    "family_notification_and_care_plan_review",
    "internal_review",
]


class IncidentRequest(BaseModel):
    incident_id: str
    resident_id: str
    reported_by: str
    incident_datetime: str
    description: str
    witness_statement: str = ""
    injury_details: str = ""
    action_taken: str = ""
    state: str


class IncidentClassificationOutput(BaseModel):
    incident_type: IncidentType
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


class RegulatoryRouteOutput(BaseModel):
    route: RouteType
    required_fields: list[str]


class AuditTrailStep(BaseModel):
    step: str
    status: str
    timestamp: str
    iteration: int | None = None
    route: str | None = None
    missing_fields: list[str] | None = None


class IncidentWorkflowResponse(BaseModel):
    workflow_id: str
    incident_id: str
    status: Literal["in_progress", "completed", "human_review_required"]
    classification: IncidentClassificationOutput | None = None
    route: str | None = None
    iterations: int = 0
    missing_fields: list[str] = Field(default_factory=list)
    audit_trail: list[AuditTrailStep] = Field(default_factory=list)
    can_retry: bool = False
    extra: dict[str, Any] = Field(default_factory=dict)
