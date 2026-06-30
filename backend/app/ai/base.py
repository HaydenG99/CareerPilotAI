"""AI provider interface and shared types."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class ChatMessage:
    """A single chat message with a role and content."""

    role: str  # "system" | "user" | "assistant"
    content: str


@runtime_checkable
class AIProvider(Protocol):
    """Minimal interface every AI backend must implement.

    Keeping this surface tiny means swapping OpenAI for Anthropic, a local model,
    or the offline stub requires no changes outside the ``ai`` package.
    """

    name: str

    def complete(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float = 0.7,
        max_tokens: int = 800,
    ) -> str:
        """Return the assistant's text completion for ``messages``."""
        ...
