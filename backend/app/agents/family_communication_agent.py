import json

from app.harness.llm_harness import LLMHarness
from app.models.intake_models import FamilyWelcomeOutput, IntakeRequest


FAMILY_SYSTEM_PROMPT = """You are a family communication specialist for residential care facilities.
Draft a warm, professional welcome summary in plain language. Avoid overly technical clinical terms.
Respond ONLY with valid JSON matching this schema:
{
  "welcome_summary": "string",
  "family_next_steps": ["string"],
  "status": "success"
}"""


def _family_fallback() -> FamilyWelcomeOutput:
    return FamilyWelcomeOutput(
        welcome_summary="Welcome summary unavailable. Our team will reach out shortly.",
        family_next_steps=["Contact facility for welcome details"],
        status="fallback",
    )


async def run_family_communication_agent(
    request: IntakeRequest,
    harness: LLMHarness,
) -> FamilyWelcomeOutput:
    user_prompt = json.dumps(
        {
            "resident_name": request.resident_name,
            "care_plan": request.care_plan,
            "family_contact": request.family_contact.model_dump(),
        }
    )
    result = await harness.run(
        task_name="family_welcome",
        agent_name="family_communication_agent",
        input_data=request,
        output_schema=FamilyWelcomeOutput,
        system_prompt=FAMILY_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        fallback_output=_family_fallback(),
    )
    if result.data is None:
        return _family_fallback()
    return FamilyWelcomeOutput.model_validate(result.data)
