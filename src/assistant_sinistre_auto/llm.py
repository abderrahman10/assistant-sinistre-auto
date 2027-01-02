"""The chat model used by every LLM node. Switch provider/model in .env only."""

from functools import lru_cache

from langchain_core.language_models import BaseChatModel

from assistant_sinistre_auto.config import get_settings


@lru_cache
def get_llm() -> BaseChatModel:
    """Return the shared chat model, created on first call."""
    s = get_settings()
    if s.llm_provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=s.llm_model, temperature=s.llm_temperature, api_key=s.openai_api_key
        )

    from langchain_mistralai import ChatMistralAI

    return ChatMistralAI(
        model=s.llm_model, temperature=s.llm_temperature, api_key=s.mistral_api_key
    )
