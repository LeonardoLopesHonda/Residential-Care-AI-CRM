from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.audit_store import get_audit_events
from app.db.models import get_db
from app.models.audit_models import AuditListResponse

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("", response_model=AuditListResponse)
async def get_audit_trail(limit: int = 50, db: Session = Depends(get_db)) -> AuditListResponse:
    events = get_audit_events(db, limit=limit)
    return AuditListResponse(events=events, total=len(events))
