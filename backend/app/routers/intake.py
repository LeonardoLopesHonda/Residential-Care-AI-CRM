from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.models import get_db
from app.models.intake_models import IntakeRequest, IntakeResponse
from app.workflows.intake import run_resident_intake_workflow

router = APIRouter(prefix="/api/intake", tags=["intake"])


@router.post("/run", response_model=IntakeResponse)
async def run_intake(request: IntakeRequest, db: Session = Depends(get_db)) -> IntakeResponse:
    return await run_resident_intake_workflow(db, request)
