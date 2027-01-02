"""Global settings, read once from the environment / .env.

Everything configurable lives here. Other modules call `get_settings()`,
never `os.environ` directly.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root (…/assistant-sinistre-auto), so .env is found whatever the
# working directory is (the notebook runs from notebooks/).
ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")

    # LLM
    llm_provider: Literal["mistral", "openai"] = "mistral"
    llm_model: str = "mistral-small-latest"
    llm_temperature: float = 0.0
    mistral_api_key: str | None = None
    openai_api_key: str | None = None

    # Short-term memory (LangGraph checkpointer). The state holds PII
    # (plate, phone, location): keep Redis local and expire entries.
    redis_url: str = "redis://localhost:6379"
    checkpoint_ttl_minutes: int = 60


@lru_cache
def get_settings() -> Settings:
    """Return the settings, built on first call and cached afterwards."""
    return Settings()
