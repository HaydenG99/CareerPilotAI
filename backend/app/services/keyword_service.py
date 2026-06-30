"""Keyword analysis service.

Thin service wrapper around the pure ``keyword_ranker`` util so API routes and
other services depend on a stable interface rather than helper internals.
"""

from __future__ import annotations

from app.utils import keyword_ranker


class KeywordService:
    def extract(self, text: str, top_n: int = 25) -> list[str]:
        """Return the top ``top_n`` keyword terms from ``text``."""
        return [term for term, _ in keyword_ranker.extract_keywords(text, top_n)]

    def extract_scored(
        self, text: str, top_n: int = 25
    ) -> list[tuple[str, float]]:
        """Return ``(term, score)`` pairs for the top keywords."""
        return keyword_ranker.extract_keywords(text, top_n)

    def weight_for(self, term: str) -> float:
        return keyword_ranker.weight_for(term)
