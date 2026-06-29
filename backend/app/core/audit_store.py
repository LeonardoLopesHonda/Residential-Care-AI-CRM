import json
from uuid import uuid4

from sqlalchemy.orm import Session

from app.db.models import AuditEventRecord, _utcnow
from app.models.audit_models import AuditEvent


def add_audit_event(
    db: Session,
    workflow_type: str,
    workflow_id: str,
    status: str,
    step: str,
    details: dict | None = None,
) -> AuditEvent:
    event = AuditEvent(
        id=str(uuid4()),
        workflow_type=workflow_type,
        workflow_id=workflow_id,
        status=status,
        step=step,
        timestamp=_utcnow().isoformat(),
        details=details or {},
    )
    db.add(
        AuditEventRecord(
            id=event.id,
            workflow_type=workflow_type,
            workflow_id=workflow_id,
            status=status,
            step=step,
            timestamp=_utcnow(),
            details_json=json.dumps(details or {}),
        )
    )
    db.commit()
    return event


def get_audit_events(db: Session, limit: int = 50) -> list[AuditEvent]:
    rows = (
        db.query(AuditEventRecord)
        .order_by(AuditEventRecord.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        AuditEvent(
            id=row.id,
            workflow_type=row.workflow_type,
            workflow_id=row.workflow_id,
            status=row.status,
            step=row.step,
            timestamp=row.timestamp.isoformat(),
            details=json.loads(row.details_json or "{}"),
        )
        for row in rows
    ]
