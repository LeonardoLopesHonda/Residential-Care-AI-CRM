from typing import Any

from pydantic import BaseModel, Field


class AuditEvent(BaseModel):
    id: str
    workflow_type: str
    workflow_id: str
    status: str
    step: str
    timestamp: str
    details: dict[str, Any] = Field(default_factory=dict)


class AuditListResponse(BaseModel):
    events: list[AuditEvent]
    total: int
