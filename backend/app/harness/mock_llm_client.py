import asyncio
import json
import random
from typing import Any

from app.core.errors import LLMError, RateLimitError
from app.harness.llm_client import LLMClient
from app.models.agent_models import LLMRequest, LLMResponse


class MockLLMClient(LLMClient):
    """Mock LLM client for offline development and tests."""

    def __init__(self) -> None:
        self._rate_limit_attempts: dict[str, int] = {}
        self._simulate_timeout: bool = False
        self._simulate_5xx_attempts: dict[str, int] = {}
        self._invalid_output: bool = False

    def configure_rate_limit_retry(self, task_name: str) -> None:
        self._rate_limit_attempts[task_name] = 0

    def configure_timeout(self, enabled: bool = True) -> None:
        self._simulate_timeout = enabled

    def configure_server_error_retry(self, task_name: str) -> None:
        self._simulate_5xx_attempts[task_name] = 0

    def configure_invalid_output(self, enabled: bool = True) -> None:
        self._invalid_output = enabled

    async def complete(self, request: LLMRequest, timeout_seconds: float) -> LLMResponse:
        if self._simulate_timeout:
            await asyncio.sleep(timeout_seconds + 1)
            raise asyncio.TimeoutError("Simulated timeout")

        if request.task_name in self._rate_limit_attempts:
            attempt = self._rate_limit_attempts[request.task_name]
            self._rate_limit_attempts[request.task_name] = attempt + 1
            if attempt == 0:
                raise RateLimitError("Simulated 429 rate limit")

        if request.task_name in self._simulate_5xx_attempts:
            attempt = self._simulate_5xx_attempts[request.task_name]
            self._simulate_5xx_attempts[request.task_name] = attempt + 1
            if attempt == 0:
                raise LLMError("Simulated 500 server error", status_code=500)

        if self._invalid_output:
            return LLMResponse(content='{"invalid": true}', model="mock")

        await asyncio.sleep(random.uniform(0.05, 0.15))
        payload = self._build_response(request)
        return LLMResponse(content=json.dumps(payload), model="mock-claude")

    def _build_response(self, request: LLMRequest) -> dict[str, Any]:
        task = request.task_name
        agent = request.agent_name

        if task == "rate_limit_demo":
            return {"message": "Rate limit demo succeeded", "status": "success"}

        if agent == "medical_history_agent":
            return {
                "summary": "Resident has hypertension, diabetes, mild cognitive impairment, and a recent fall history.",
                "risk_flags": ["fall risk", "medication supervision", "cognitive support"],
                "care_considerations": [
                    "Monitor blood pressure",
                    "Provide medication reminders",
                    "Use fall prevention checks",
                ],
                "status": "success",
            }

        if agent == "compliance_agent":
            return {
                "state": "California",
                "compliance_status": "needs_review",
                "missing_items": ["emergency contact confirmation", "fall risk documentation"],
                "recommendations": [
                    "Confirm emergency contact information",
                    "Add documented fall prevention protocol",
                ],
                "status": "success",
            }

        if agent == "family_communication_agent":
            return {
                "welcome_summary": (
                    "Welcome to our care community. Our team will support the resident with daily care, "
                    "medication reminders, fall prevention, and regular family updates."
                ),
                "family_next_steps": [
                    "Confirm emergency contact details",
                    "Review care preferences",
                    "Schedule welcome call",
                ],
                "status": "success",
            }

        if task == "incident_classification":
            return {
                "incident_type": "fall",
                "confidence": 0.91,
                "reasoning": "The report describes the resident slipping while walking.",
            }

        return {"status": "success", "message": f"Mock response for {task}"}


mock_llm_client = MockLLMClient()
