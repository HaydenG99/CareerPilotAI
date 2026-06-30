"""Deterministic, offline AI provider.

Produces structured, sensible text without any network calls so the full app
works in development and CI with zero credentials. It echoes salient context
back so generated artifacts are obviously placeholder yet useful for demos.
"""

from __future__ import annotations

from app.ai.base import ChatMessage


class StubProvider:
    name = "stub"

    def complete(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float = 0.7,  # noqa: ARG002 - part of provider interface
        max_tokens: int = 800,  # noqa: ARG002 - part of provider interface
    ) -> str:
        user_content = next(
            (m.content for m in reversed(messages) if m.role == "user"), ""
        )
        preview = " ".join(user_content.split())[:280]
        return (
            "[stub-generated draft — configure AI_PROVIDER=openai for live output]\n\n"
            f"{preview}\n\n"
            "This deterministic draft demonstrates the generation pipeline. "
            "Provide an OpenAI API key to produce a tailored, polished result."
        )
