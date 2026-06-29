from sqlalchemy.orm import Session

from app.agents.orchestrator_agent import run_intake_orchestrator
from app.models.intake_models import IntakeRequest, IntakeResponse
from app.harness.llm_harness import LLMHarness
from app.services.intake import save_intake_workflow


async def run_resident_intake_workflow(
    db: Session,
    request: IntakeRequest,
    harness: LLMHarness | None = None,
) -> IntakeResponse:
    response = await run_intake_orchestrator(db, request, harness=harness)
    save_intake_workflow(db, request, response)
    return response
