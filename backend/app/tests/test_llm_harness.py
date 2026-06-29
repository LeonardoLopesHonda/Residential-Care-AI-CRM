import asyncio
from unittest.mock import patch

import pytest
from pydantic import BaseModel, Field

from app.harness.llm_harness import LLMHarness
from app.harness.mock_llm_client import MockLLMClient
from app.core.redaction import redact_sensitive_data
from app.core.errors import LLMError, RateLimitError
from app.models.agent_models import LLMRequest, LLMResponse


class SampleInput(BaseModel):
    name: str
    medical_notes: str = ""


class SampleOutput(BaseModel):
    summary: str
    status: str = "success"


class InvalidOutput(BaseModel):
    required_field: str


@pytest.fixture
def mock_client():
    return MockLLMClient()


@pytest.fixture
def harness(mock_client):
    return LLMHarness(client=mock_client)


@pytest.mark.asyncio
async def test_valid_input_output_returns_success(harness):
    from app.models.intake_models import MedicalSummaryOutput

    result = await harness.run(
        task_name="medical_history_summary",
        agent_name="medical_history_agent",
        input_data=SampleInput(name="test", medical_notes="notes"),
        output_schema=MedicalSummaryOutput,
        system_prompt="test",
        user_prompt="test",
        fallback_output=MedicalSummaryOutput(summary="fallback", status="fallback"),
    )
    assert result.status in ("success", "success_after_retry")
    assert result.fallback_used is False
    assert result.data is not None


@pytest.mark.asyncio
async def test_invalid_input_does_not_call_llm(harness, mock_client):
    from pydantic import ValidationError

    called = False
    original = mock_client.complete

    async def spy(*args, **kwargs):
        nonlocal called
        called = True
        return await original(*args, **kwargs)

    mock_client.complete = spy

    with patch.object(SampleInput, "model_validate", side_effect=ValidationError.from_exception_data("SampleInput", [])):
        result = await harness.run(
            task_name="bad_input",
            agent_name="test_agent",
            input_data=SampleInput(name="test"),
            output_schema=SampleOutput,
            system_prompt="test",
            user_prompt="test",
            fallback_output=SampleOutput(summary="fallback", status="fallback"),
        )

    assert result.status == "validation_error"
    assert called is False


@pytest.mark.asyncio
async def test_429_retries_and_succeeds(mock_client):
    from app.models.intake_models import MedicalSummaryOutput

    mock_client.configure_rate_limit_retry("medical_history_summary")
    harness = LLMHarness(client=mock_client)
    result = await harness.run(
        task_name="medical_history_summary",
        agent_name="medical_history_agent",
        input_data=SampleInput(name="test"),
        output_schema=MedicalSummaryOutput,
        system_prompt="test",
        user_prompt="test",
        fallback_output=MedicalSummaryOutput(summary="fallback", status="fallback"),
    )
    assert result.retry_count >= 1
    assert result.status == "success_after_retry"


@pytest.mark.asyncio
async def test_5xx_retries_and_succeeds(mock_client):
    from app.models.intake_models import MedicalSummaryOutput

    mock_client.configure_server_error_retry("medical_history_summary")
    harness = LLMHarness(client=mock_client)
    result = await harness.run(
        task_name="medical_history_summary",
        agent_name="medical_history_agent",
        input_data=SampleInput(name="test"),
        output_schema=MedicalSummaryOutput,
        system_prompt="test",
        user_prompt="test",
        fallback_output=MedicalSummaryOutput(summary="fallback", status="fallback"),
    )
    assert result.retry_count >= 1
    assert result.status == "success_after_retry"


@pytest.mark.asyncio
async def test_timeout_returns_fallback(mock_client):
    mock_client.configure_timeout(True)
    harness = LLMHarness(client=mock_client)
    result = await harness.run(
        task_name="timeout_test",
        agent_name="test_agent",
        input_data=SampleInput(name="test"),
        output_schema=SampleOutput,
        system_prompt="test",
        user_prompt="test",
        fallback_output=SampleOutput(summary="fallback", status="fallback"),
        timeout_seconds=0.1,
    )
    assert result.status == "fallback"
    assert result.fallback_used is True
    assert result.data["summary"] == "fallback"


@pytest.mark.asyncio
async def test_invalid_output_returns_fallback(mock_client):
    mock_client.configure_invalid_output(True)
    harness = LLMHarness(client=mock_client)
    result = await harness.run(
        task_name="invalid_output",
        agent_name="test_agent",
        input_data=SampleInput(name="test"),
        output_schema=SampleOutput,
        system_prompt="test",
        user_prompt="test",
        fallback_output=SampleOutput(summary="fallback", status="fallback"),
    )
    assert result.status == "fallback"
    assert result.fallback_used is True


def test_logs_redact_sensitive_fields():
    data = {
        "task_name": "medical_history_summary",
        "resident_name": "Mary Johnson",
        "medical_notes": "Hypertension",
        "status": "success",
        "retry_count": 1,
    }
    redacted = redact_sensitive_data(data)
    assert redacted["resident_name"] == "[REDACTED]"
    assert redacted["medical_notes"] == "[REDACTED]"
    assert redacted["status"] == "success"
    assert redacted["retry_count"] == 1
