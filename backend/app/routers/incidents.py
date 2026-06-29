from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.db.models import get_db
from app.models.incident_models import IncidentRequest, IncidentWorkflowResponse
from app.workflows.incident import (
    fetch_incident_workflow,
    resume_incident_workflow,
    run_incident_reporting_workflow,
)

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.post("/workflows", response_model=IncidentWorkflowResponse)
async def start_incident_workflow(
    request: IncidentRequest,
    db: Session = Depends(get_db),
) -> IncidentWorkflowResponse:
    return await run_incident_reporting_workflow(db, request)


@router.patch("/workflows/{workflow_id}", response_model=IncidentWorkflowResponse)
async def continue_incident_workflow(
    workflow_id: str,
    request: IncidentRequest,
    db: Session = Depends(get_db),
) -> IncidentWorkflowResponse:
    try:
        return await resume_incident_workflow(db, workflow_id, request)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/workflows/{workflow_id}", response_model=IncidentWorkflowResponse)
async def get_incident_workflow(
    workflow_id: str,
    db: Session = Depends(get_db),
) -> IncidentWorkflowResponse:
    try:
        return fetch_incident_workflow(db, workflow_id)
    except AppError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

