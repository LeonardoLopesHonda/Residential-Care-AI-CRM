import json
from uuid import uuid4

from sqlalchemy.orm import Session

from app.db.models import IntakeWorkflowRecord, _utcnow
from app.models.intake_models import IntakeRequest, IntakeResponse


def save_intake_workflow(db: Session, request: IntakeRequest, response: IntakeResponse) -> str:
    workflow_id = f"wf_intake_{request.resident_id}_{uuid4().hex[:8]}"
    db.add(
        IntakeWorkflowRecord(
            id=workflow_id,
            resident_id=request.resident_id,
            status=response.status,
            request_json=json.dumps(request.model_dump()),
            response_json=json.dumps(response.model_dump()),
            created_at=_utcnow(),
        )
    )
    db.commit()
    return workflow_id
