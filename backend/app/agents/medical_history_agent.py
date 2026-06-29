import json

from app.harness.llm_harness import LLMHarness
from app.models.intake_models import IntakeRequest, MedicalSummaryOutput


MEDICAL_SYSTEM_PROMPT = """You are a clinical documentation assistant for residential care facilities.
Summarize medical history, extract risk flags, and identify care considerations.
Respond ONLY with valid JSON matching this schema:
{
  "summary": "string",
  "risk_flags": ["string"],
  "care_considerations": ["string"],
  "status": "success"
}"""


def _medical_fallback() -> MedicalSummaryOutput:
    return MedicalSummaryOutput(
        summary="Medical summary unavailable.",
        risk_flags=[],
        care_considerations=[],
        status="fallback",
    )


async def run_medical_history_agent(
    request: IntakeRequest,
    harness: LLMHarness,
) -> MedicalSummaryOutput:
    user_prompt = json.dumps(
        {
            "resident_name": request.resident_name,
            "date_of_birth": request.date_of_birth,
            "medical_notes": request.medical_notes,
            "medications": request.medications,
        }
    )
    result = await harness.run(
        task_name="medical_history_summary",
        agent_name="medical_history_agent",
        input_data=request,
        output_schema=MedicalSummaryOutput,
        system_prompt=MEDICAL_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        fallback_output=_medical_fallback(),
    )
    if result.data is None:
        return _medical_fallback()
    return MedicalSummaryOutput.model_validate(result.data)
