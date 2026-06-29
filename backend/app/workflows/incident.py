from sqlalchemy.orm import Session

from app.harness.llm_harness import LLMHarness
from app.models.incident_models import IncidentRequest, IncidentWorkflowResponse
from app.services.incident import continue_incident_workflow, get_incident_workflow, start_incident_workflow


async def run_incident_reporting_workflow(
    db: Session,
    request: IncidentRequest,
    harness: LLMHarness | None = None,
) -> IncidentWorkflowResponse:
    """Start a new persisted incident workflow (first validation pass)."""
    return await start_incident_workflow(db, request, harness=harness)


async def resume_incident_workflow(
    db: Session,
    workflow_id: str,
    request: IncidentRequest,
    harness: LLMHarness | None = None,
) -> IncidentWorkflowResponse:
    """Continue an in-progress workflow with updated incident data."""
    return await continue_incident_workflow(db, workflow_id, request, harness=harness)


def fetch_incident_workflow(db: Session, workflow_id: str) -> IncidentWorkflowResponse:
    return get_incident_workflow(db, workflow_id)
