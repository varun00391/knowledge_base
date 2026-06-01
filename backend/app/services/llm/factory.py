"""Factory for LLM providers — configure via LLM_PROVIDER env var."""

from functools import lru_cache

from app.core.config.settings import settings
from app.services.llm.base import BaseLLMProvider
from app.services.llm.openai_compatible import OpenAICompatibleProvider

_PROVIDER_CONFIG: dict[str, dict[str, str]] = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "api_key_setting": "groq_api_key",
        "model_setting": "groq_model",
        "default_model": "llama-3.3-70b-versatile",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "api_key_setting": "openai_api_key",
        "model_setting": "openai_model",
        "default_model": "gpt-4o-mini",
    },
    "azure_openai": {
        "base_url_setting": "azure_openai_base_url",
        "api_key_setting": "azure_openai_api_key",
        "model_setting": "azure_openai_model",
        "default_model": "gpt-4o-mini",
    },
    "ollama": {
        "base_url_setting": "ollama_base_url",
        "api_key_setting": "",
        "model_setting": "ollama_model",
        "default_model": "llama3.2",
        "default_base_url": "http://localhost:11434/v1",
    },
}


def _resolve_base_url(provider: str, config: dict[str, str]) -> str:
    if "base_url_setting" in config:
        return getattr(settings, config["base_url_setting"], "") or config.get("default_base_url", "")
    return config.get("base_url", settings.llm_base_url or "")


def _resolve_api_key(config: dict[str, str]) -> str:
    key_setting = config.get("api_key_setting", "")
    if not key_setting:
        return "ollama"
    return getattr(settings, key_setting, "") or ""


def _resolve_model(config: dict[str, str]) -> str:
    model_setting = config.get("model_setting", "")
    if model_setting:
        return getattr(settings, model_setting, "") or config["default_model"]
    return settings.llm_model or config["default_model"]


@lru_cache
def get_llm_provider() -> BaseLLMProvider:
    provider = (settings.llm_provider or "groq").lower().strip()
    config = _PROVIDER_CONFIG.get(provider)

    if config is None:
        base_url = settings.llm_base_url or "https://api.groq.com/openai/v1"
        api_key = settings.llm_api_key or settings.groq_api_key
        model = settings.llm_model or settings.groq_model
        return OpenAICompatibleProvider(
            provider_name=provider,
            api_key=api_key,
            base_url=base_url,
            model=model,
        )

    base_url = _resolve_base_url(provider, config) or settings.llm_base_url
    if not base_url and provider == "groq":
        base_url = "https://api.groq.com/openai/v1"

    api_key = _resolve_api_key(config) or settings.llm_api_key
    model = _resolve_model(config)

    return OpenAICompatibleProvider(
        provider_name=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
    )


def clear_llm_provider_cache() -> None:
    get_llm_provider.cache_clear()
