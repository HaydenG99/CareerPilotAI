"""Provider-agnostic AI layer.

The rest of the app depends only on the :class:`AIProvider` protocol, never on a
concrete vendor SDK. ``get_provider`` selects an implementation from settings so
the app runs fully offline with the deterministic stub and "lights up" when a
real key is configured.
"""

from app.ai.base import AIProvider, ChatMessage
from app.ai.provider import get_provider

__all__ = ["AIProvider", "ChatMessage", "get_provider"]
