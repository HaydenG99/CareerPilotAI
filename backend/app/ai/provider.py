"""Provider factory.

Selects and caches an :class:`AIProvider` implementation based on settings.
"""

from __future__ import annotations

from functools import lru_cache

from app.ai.base import AIProvider
from app.ai.stub import StubProvider
from app.config import get_settings


@lru_cache
def get_provider() -> AIProvider:
    """Return the configured AI provider (cached)."""
    settings = get_settings()
    provider = settings.ai_provider.lower().strip()

    if provider == "openai":
        # Imported lazily so the optional dependency is only needed when used.
        from app.ai.openai_provider import OpenAIProvider

        return OpenAIProvider()

    return StubProvider()
