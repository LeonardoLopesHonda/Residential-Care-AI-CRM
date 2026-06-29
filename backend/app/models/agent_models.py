from typing import Any, Literal

from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    task_name: str
    agent_name: str
    system_prompt: str
    user_prompt: str
    request_id: str | None = None


class LLMResponse(BaseModel):
    content: str
    model: str
    usage: dict[str, int] = Field(default_factory=dict)


class HarnessResult(BaseModel):
    task_name: str
    agent_name: str
    request_id: str
    status: Literal["success", "fallback", "validation_error", "success_after_retry"]
    data: dict[str, Any] | None = None
    fallback_used: bool = False
    retry_count: int = 0
    latency_ms: float = 0.0
    error_type: str | None = None
    message: str | None = None
