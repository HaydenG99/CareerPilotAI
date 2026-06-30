"""OpenAI-backed provider (optional).

Imported lazily by :func:`app.ai.provider.get_provider` only when configured, so
the ``openai`` package is an optional dependency. Any failure to construct the
client raises a clear error that the caller can surface to the user.
"""

from __future__ import annotations

from app.ai.base import ChatMessage
from app.config import get_settings


class OpenAIProvider:
    name = "openai"

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.openai_api_key:
            raise RuntimeError(
                "AI_PROVIDER=openai but OPENAI_API_KEY is not set."
            )
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError(
                "The 'openai' package is required for AI_PROVIDER=openai. "
                "Install it with: pip install openai"
            ) from exc

        self._client = OpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_model

    def complete(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float = 0.7,
        max_tokens: int = 800,
    ) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return (response.choices[0].message.content or "").strip()
