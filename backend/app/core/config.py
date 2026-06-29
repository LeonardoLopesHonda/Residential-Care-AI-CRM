from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

LLMProvider = Literal["anthropic", "openai"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-sonnet-latest"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    llm_provider: LLMProvider = "openai"
    use_mock_llm: bool = True
    frontend_origin: str = "http://localhost:3000"
    request_timeout_seconds: int = 15
    max_llm_retries: int = 3
    incident_max_iterations: int = 3
    database_url: str = "sqlite:///./care_crm.db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
