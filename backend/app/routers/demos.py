from pydantic import BaseModel

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.orchestrator_agent import run_intake_orchestrator
from app.core.config import get_settings
from app.db.models import get_db
from app.harness.llm_harness import LLMHarness
from app.harness.mock_llm_client import MockLLMClient
from app.models.agent_models import HarnessResult
from app.models.incident_models import IncidentRequest, IncidentWorkflowResponse
from app.models.intake_models import IntakeRequest, IntakeResponse
from app.services.incident import continue_incident_workflow, start_incident_workflow

router = APIRouter(prefix="/api/demos", tags=["demos"])


class RateLimitDemoResponse(BaseModel):
    task_name: str
    status: str
    retry_count: int
    message: str


class DemoHarnessOutput(BaseModel):
    message: str
    status: str


@router.post("/rate-limit", response_model=RateLimitDemoResponse)
async def demo_rate_limit() -> RateLimitDemoResponse:
    mock = MockLLMClient()
    mock.configure_rate_limit_retry("rate_limit_demo")
    harness = LLMHarness(client=mock)
    result: HarnessResult = await harness.run(
        task_name="rate_limit_demo",
        agent_name="demo_agent",
        input_data=DemoHarnessOutput(message="demo", status="success"),
        output_schema=DemoHarnessOutput,
        system_prompt="Return JSON with message and status fields.",
        user_prompt="Run rate limit demo",
        fallback_output=DemoHarnessOutput(message="fallback", status="fallback"),
    )
    status = "success_after_retry" if result.retry_count > 0 else result.status
    return RateLimitDemoResponse(
        task_name="rate_limit_demo",
        status=status,
        retry_count=result.retry_count,
        message="Simulated rate-limit handled successfully.",
    )


@router.post("/intake-subagent-failure", response_model=IntakeResponse)
async def demo_intake_subagent_failure(db: Session = Depends(get_db)) -> IntakeResponse:
    sample = IntakeRequest(
        resident_id="R-1001",
        resident_name="Mary Johnson",
        date_of_birth="1942-04-12",
        state="California",
        medical_notes="Resident has hypertension, mild cognitive impairment, and a recent fall history.",
        medications=["Lisinopril", "Metformin"],
        care_plan="Assist with bathing, medication reminders, fall prevention checks, and weekly family updates.",
        family_contact={
            "name": "Sarah Johnson",
            "relationship": "Daughter",
            "email": "sarah@example.com",
            "phone": "555-123-4567",
        },
    )
    return await run_intake_orchestrator(db, sample, fail_agent="compliance_agent")


@router.post("/incident-loop-guard", response_model=IncidentWorkflowResponse)
async def demo_incident_loop_guard(db: Session = Depends(get_db)) -> IncidentWorkflowResponse:
    sample = IncidentRequest(
        incident_id="INC-1001",
        resident_id="R-1001",
        reported_by="staff-22",
        incident_datetime="2026-06-24T10:30:00Z",
        description="Resident slipped while walking to the dining room. No major injury observed.",
        witness_statement="",
        injury_details="No visible injury.",
        action_taken="Resident was assisted back to chair and monitored.",
        state="California",
    )
    workflow = await start_incident_workflow(db, sample)
    settings = get_settings()
    remaining_passes = max(settings.incident_max_iterations - 1, 0)
    for _ in range(remaining_passes):
        if workflow.status != "in_progress":
            break
        workflow = await continue_incident_workflow(db, workflow.workflow_id, sample)
    return workflow
