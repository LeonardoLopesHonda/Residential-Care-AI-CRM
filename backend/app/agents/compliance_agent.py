import json

from app.harness.llm_harness import LLMHarness
from app.models.intake_models import ComplianceReviewOutput, IntakeRequest


COMPLIANCE_SYSTEM_PROMPT = """You are a regulatory compliance reviewer for residential care facilities.
Review the care plan against state requirements. Use simplified assessment rules.
Respond ONLY with valid JSON matching this schema:
{
  "state": "string",
  "compliance_status": "compliant|needs_review|non_compliant",
  "missing_items": ["string"],
  "recommendations": ["string"],
  "status": "success"
}"""


def _compliance_fallback(state: str) -> ComplianceReviewOutput:
    return ComplianceReviewOutput(
        state=state,
        compliance_status="needs_review",
        missing_items=[],
        recommendations=["Manual compliance review required."],
        status="fallback",
    )


async def run_compliance_agent(
    request: IntakeRequest,
    harness: LLMHarness,
) -> ComplianceReviewOutput | None:
    user_prompt = json.dumps(
        {
            "state": request.state,
            "care_plan": request.care_plan,
            "medical_notes": request.medical_notes,
            "medications": request.medications,
        }
    )
    result = await harness.run(
        task_name="compliance_review",
        agent_name="compliance_agent",
        input_data=request,
        output_schema=ComplianceReviewOutput,
        system_prompt=COMPLIANCE_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        fallback_output=_compliance_fallback(request.state),
    )
    if result.data is None:
        return _compliance_fallback(request.state)
    return ComplianceReviewOutput.model_validate(result.data)
