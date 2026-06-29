import asyncio
import random
import time
from typing import TypeVar
from uuid import uuid4

from pydantic import BaseModel, ValidationError as PydanticValidationError

from app.core.config import get_settings
from app.core.errors import LLMError, RateLimitError
from app.core.logger import get_logger
from app.harness.llm_client import LLMClient, parse_json_response
from app.harness.mock_llm_client import mock_llm_client
from app.harness.anthropic_client import AnthropicLLMClient
from app.harness.openai_client import OpenAILLMClient
from app.models.agent_models import HarnessResult, LLMRequest

logger = get_logger("llm_harness")

TInput = TypeVar("TInput", bound=BaseModel)
TOutput = TypeVar("TOutput", bound=BaseModel)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def get_llm_client() -> LLMClient:
    settings = get_settings()
    if settings.use_mock_llm:
        return mock_llm_client
    if settings.llm_provider == "openai":
        return OpenAILLMClient()
    return AnthropicLLMClient()


class LLMHarness:
    def __init__(self, client: LLMClient | None = None) -> None:
        self._client = client or get_llm_client()
        self._settings = get_settings()

    async def run(
        self,
        task_name: str,
        agent_name: str,
        input_data: TInput,
        output_schema: type[TOutput],
        system_prompt: str,
        user_prompt: str,
        fallback_output: TOutput,
        timeout_seconds: float | None = None,
        request_id: str | None = None,
    ) -> HarnessResult:
        req_id = request_id or str(uuid4())
        timeout = timeout_seconds or self._settings.request_timeout_seconds
        max_retries = self._settings.max_llm_retries
        start = time.perf_counter()
        retry_count = 0

        try:
            input_data.model_validate(input_data.model_dump())
        except PydanticValidationError as exc:
            logger.error(
                "input_validation_failed",
                task_name=task_name,
                agent_name=agent_name,
                request_id=req_id,
                error_type="validation_error",
                status="validation_error",
            )
            return HarnessResult(
                task_name=task_name,
                agent_name=agent_name,
                request_id=req_id,
                status="validation_error",
                error_type="validation_error",
                message=str(exc),
            )

        llm_request = LLMRequest(
            task_name=task_name,
            agent_name=agent_name,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            request_id=req_id,
        )

        last_error: Exception | None = None
        for attempt in range(max_retries + 1):
            try:
                response = await self._client.complete(llm_request, timeout)
                parsed = parse_json_response(response.content)
                output = output_schema.model_validate(parsed)
                latency_ms = (time.perf_counter() - start) * 1000
                status = "success_after_retry" if retry_count > 0 else "success"
                logger.info(
                    "llm_call_success",
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    retry_count=retry_count,
                    latency_ms=round(latency_ms, 2),
                    status=status,
                    fallback_used=False,
                )
                return HarnessResult(
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    status=status,
                    data=output.model_dump(),
                    retry_count=retry_count,
                    latency_ms=latency_ms,
                )
            except PydanticValidationError as exc:
                latency_ms = (time.perf_counter() - start) * 1000
                logger.warning(
                    "output_validation_failed",
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    retry_count=retry_count,
                    latency_ms=round(latency_ms, 2),
                    status="fallback",
                    fallback_used=True,
                    error_type="output_validation_error",
                )
                return HarnessResult(
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    status="fallback",
                    data=fallback_output.model_dump(),
                    fallback_used=True,
                    retry_count=retry_count,
                    latency_ms=latency_ms,
                    error_type="output_validation_error",
                    message=str(exc),
                )
            except asyncio.TimeoutError:
                latency_ms = (time.perf_counter() - start) * 1000
                logger.warning(
                    "llm_timeout",
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    retry_count=retry_count,
                    latency_ms=round(latency_ms, 2),
                    status="fallback",
                    fallback_used=True,
                    error_type="timeout",
                )
                return HarnessResult(
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    status="fallback",
                    data=fallback_output.model_dump(),
                    fallback_used=True,
                    retry_count=retry_count,
                    latency_ms=latency_ms,
                    error_type="timeout",
                    message="Request timed out",
                )
            except (RateLimitError, LLMError) as exc:
                last_error = exc
                if not self._is_retryable(exc) or attempt >= max_retries:
                    break
                retry_count += 1
                wait = self._backoff_seconds(attempt)
                logger.warning(
                    "llm_retry",
                    task_name=task_name,
                    agent_name=agent_name,
                    request_id=req_id,
                    retry_count=retry_count,
                    error_type=type(exc).__name__,
                    wait_seconds=wait,
                )
                await asyncio.sleep(wait)
            except Exception as exc:
                last_error = exc
                break

        latency_ms = (time.perf_counter() - start) * 1000
        logger.error(
            "llm_call_failed",
            task_name=task_name,
            agent_name=agent_name,
            request_id=req_id,
            retry_count=retry_count,
            latency_ms=round(latency_ms, 2),
            status="fallback",
            fallback_used=True,
            error_type=type(last_error).__name__ if last_error else "unknown",
        )
        return HarnessResult(
            task_name=task_name,
            agent_name=agent_name,
            request_id=req_id,
            status="fallback",
            data=fallback_output.model_dump(),
            fallback_used=True,
            retry_count=retry_count,
            latency_ms=latency_ms,
            error_type=type(last_error).__name__ if last_error else "unknown",
            message=str(last_error) if last_error else "Unknown error",
        )

    def _is_retryable(self, exc: Exception) -> bool:
        if isinstance(exc, asyncio.TimeoutError):
            return True
        if isinstance(exc, RateLimitError):
            return True
        if isinstance(exc, LLMError):
            return exc.status_code in RETRYABLE_STATUS_CODES
        return False

    def _backoff_seconds(self, attempt: int) -> float:
        base = 2**attempt
        jitter = random.uniform(0, 0.5)
        return base + jitter
