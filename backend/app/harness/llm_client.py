import json
from abc import ABC, abstractmethod

from app.models.agent_models import LLMRequest, LLMResponse


class LLMClient(ABC):
    @abstractmethod
    async def complete(self, request: LLMRequest, timeout_seconds: float) -> LLMResponse:
        pass


def parse_json_response(content: str) -> dict:
    text = content.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [line for line in lines if not line.strip().startswith("```")]
        text = "\n".join(lines)
    return json.loads(text)
