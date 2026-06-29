from unittest.mock import AsyncMock, patch

import pytest

from app.agents.orchestrator_agent import run_intake_orchestrator
from app.harness.llm_harness import LLMHarness
from app.harness.mock_llm_client import MockLLMClient
from app.models.intake_models import IntakeRequest
from app.workflows.intake import run_resident_intake_workflow


def _sample_intake() -> IntakeRequest:
    return IntakeRequest(
        resident_id="R-1001",
        resident_name="Mary Johnson",
        date_of_birth="1942-04-12",
        state="California",
        medical_notes="Hypertension and fall history.",
        medications=["Lisinopril"],
        care_plan="Medication reminders and fall prevention.",
        family_contact={
            "name": "Sarah Johnson",
            "relationship": "Daughter",
            "email": "sarah@example.com",
            "phone": "555-123-4567",
        },
    )


@pytest.mark.asyncio
async def test_all_agents_succeed(db):
    harness = LLMHarness(client=MockLLMClient())
    result = await run_resident_intake_workflow(db, _sample_intake(), harness=harness)
    assert result.status == "completed"
    assert result.medical_summary is not None
    assert result.compliance_review is not None
    assert result.family_welcome_summary is not None
    assert result.incomplete == []


@pytest.mark.asyncio
async def test_one_subagent_fails_workflow_continues(db):
    harness = LLMHarness(client=MockLLMClient())
    with patch(
        "app.agents.orchestrator_agent.run_compliance_agent",
        new_callable=AsyncMock,
        side_effect=RuntimeError("Compliance agent failed"),
    ):
        result = await run_intake_orchestrator(db, _sample_intake(), harness=harness)
    assert result.status == "completed_with_warnings"
    assert result.medical_summary is not None
    assert result.compliance_review is None
    assert result.family_welcome_summary is not None
    assert "compliance_review" in result.incomplete


@pytest.mark.asyncio
async def test_incomplete_field_flagged(db):
    harness = LLMHarness(client=MockLLMClient())
    with patch(
        "app.agents.orchestrator_agent.run_compliance_agent",
        new_callable=AsyncMock,
        side_effect=RuntimeError("Compliance agent failed"),
    ):
        result = await run_intake_orchestrator(db, _sample_intake(), harness=harness)
    assert "compliance_review" in result.incomplete


@pytest.mark.asyncio
async def test_response_matches_schema(db):
    harness = LLMHarness(client=MockLLMClient())
    result = await run_resident_intake_workflow(db, _sample_intake(), harness=harness)
    data = result.model_dump()
    assert "resident_id" in data
    assert "status" in data
    assert "incomplete" in data
