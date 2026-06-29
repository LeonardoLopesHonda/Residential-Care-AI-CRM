import asyncio

from openai import APIStatusError, AsyncOpenAI, RateLimitError as OpenAIRateLimitError

from app.core.config import get_settings
from app.core.errors import LLMError, RateLimitError
from app.harness.llm_client import LLMClient
from app.models.agent_models import LLMRequest, LLMResponse


class OpenAILLMClient(LLMClient):
    def __init__(self) -> None:
        settings = get_settings()
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_model

    async def complete(self, request: LLMRequest, timeout_seconds: float) -> LLMResponse:
        try:
            response = await asyncio.wait_for(
                self._client.chat.completions.create(
                    model=self._model,
                    max_tokens=1024,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": request.system_prompt},
                        {"role": "user", "content": request.user_prompt},
                    ],
                ),
                timeout=timeout_seconds,
            )
        except OpenAIRateLimitError as exc:
            raise RateLimitError(str(exc)) from exc
        except APIStatusError as exc:
            raise LLMError(str(exc), status_code=exc.status_code) from exc

        content = response.choices[0].message.content or ""
        usage = {}
        if response.usage:
            usage = {
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
            }
        return LLMResponse(content=content, model=self._model, usage=usage)
