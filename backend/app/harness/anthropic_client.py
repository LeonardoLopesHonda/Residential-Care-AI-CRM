import asyncio

from anthropic import AsyncAnthropic

from app.core.config import get_settings
from app.harness.llm_client import LLMClient
from app.models.agent_models import LLMRequest, LLMResponse


class AnthropicLLMClient(LLMClient):
    def __init__(self) -> None:
        settings = get_settings()
        self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._model = settings.anthropic_model

    async def complete(self, request: LLMRequest, timeout_seconds: float) -> LLMResponse:
        response = await asyncio.wait_for(
            self._client.messages.create(
                model=self._model,
                max_tokens=1024,
                system=request.system_prompt,
                messages=[{"role": "user", "content": request.user_prompt}],
            ),
            timeout=timeout_seconds,
        )
        content = response.content[0].text if response.content else ""
        usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        return LLMResponse(content=content, model=self._model, usage=usage)
