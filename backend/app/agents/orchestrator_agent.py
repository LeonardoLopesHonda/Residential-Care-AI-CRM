import asyncio

from sqlalchemy.orm import Session

from app.core.audit_store import add_audit_event
from app.harness.llm_harness import LLMHarness
from app.models.intake_models import IntakeRequest
from app.agents.medical_history_agent import run_medical_history_agent
from app.agents.compliance_agent import run_compliance_agent
from app.agents.family_communication_agent import run_family_communication_agent
from app.models.intake_models import IntakeResponse


async def run_intake_orchestrator(
    db: Session,
    request: IntakeRequest,
    harness: LLMHarness | None = None,
    fail_agent: str | None = None,
) -> IntakeResponse:
    harness = harness or LLMHarness()
    workflow_id = f"wf_intake_{request.resident_id}"

    async def _maybe_fail(agent_name: str):
        if fail_agent == agent_name:
            raise RuntimeError(f"Simulated failure for agent {agent_name}")

    results = await asyncio.gather(
        run_medical_history_agent(request, harness) if fail_agent != "medical_history_agent" else _maybe_fail("medical_history_agent"),
        run_compliance_agent(request, harness) if fail_agent != "compliance_agent" else _maybe_fail("compliance_agent"),
        run_family_communication_agent(request, harness) if fail_agent != "family_communication_agent" else _maybe_fail("family_communication_agent"),
        return_exceptions=True,
    )

    medical_summary = None
    compliance_review = None
    family_welcome_summary = None
    incomplete: list[str] = []

    if isinstance(results[0], Exception):
        incomplete.append("medical_summary")
        add_audit_event(db, "intake", workflow_id, "failed", "medical_history_agent", {"error": str(results[0])})
    else:
        medical_summary = results[0]
        add_audit_event(db, "intake", workflow_id, medical_summary.status, "medical_history_agent", medical_summary.model_dump())

    if isinstance(results[1], Exception):
        incomplete.append("compliance_review")
        add_audit_event(db, "intake", workflow_id, "failed", "compliance_agent", {"error": str(results[1])})
    else:
        compliance_review = results[1]
        add_audit_event(db, "intake", workflow_id, compliance_review.status, "compliance_agent", compliance_review.model_dump())

    if isinstance(results[2], Exception):
        incomplete.append("family_welcome_summary")
        add_audit_event(db, "intake", workflow_id, "failed", "family_communication_agent", {"error": str(results[2])})
    else:
        family_welcome_summary = results[2]
        add_audit_event(
            db, "intake", workflow_id, family_welcome_summary.status, "family_communication_agent", family_welcome_summary.model_dump()
        )

    status = "completed_with_warnings" if incomplete else "completed"
    add_audit_event(db, "intake", workflow_id, status, "orchestrator", {"incomplete": incomplete})

    return IntakeResponse(
        resident_id=request.resident_id,
        medical_summary=medical_summary,
        compliance_review=compliance_review,
        family_welcome_summary=family_welcome_summary,
        incomplete=incomplete,
        status=status,
    )
