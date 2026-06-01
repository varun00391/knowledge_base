"""OpenAI-compatible chat API client (Groq, OpenAI, Azure, Ollama, etc.)."""

import json
from typing import Any

import httpx

from app.core.config.settings import settings
from app.core.logging.setup import get_logger
from app.services.llm.base import BaseLLMProvider, LLMMessage, LLMResponse

logger = get_logger(__name__)


class OpenAICompatibleProvider(BaseLLMProvider):
    def __init__(
        self,
        *,
        provider_name: str,
        api_key: str,
        base_url: str,
        model: str,
        timeout: float = 120.0,
    ) -> None:
        self._provider_name = provider_name
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout

    @property
    def provider_name(self) -> str:
        return self._provider_name

    async def chat(
        self,
        messages: list[LLMMessage],
        *,
        temperature: float = 0.2,
        max_tokens: int = 2048,
        json_mode: bool = False,
    ) -> LLMResponse:
        if not self._api_key:
            raise ValueError(f"{self._provider_name} API key is not configured")

        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        url = f"{self._base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(url, headers=headers, json=payload)
            if response.status_code >= 400:
                logger.error(
                    "%s API error %s: %s",
                    self._provider_name,
                    response.status_code,
                    response.text[:500],
                )
                response.raise_for_status()
            data = response.json()

        choice = data["choices"][0]["message"]
        content = choice.get("content") or ""
        usage = data.get("usage")

        return LLMResponse(
            content=content.strip(),
            model=data.get("model", self._model),
            provider=self._provider_name,
            usage=usage,
        )


def parse_json_response(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    return json.loads(text)
