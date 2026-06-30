"""Keyword extraction and weighting.

Deterministic, dependency-free keyword tooling. The ranker assigns higher weight
to in-demand technical skills and lower weight to generic soft skills, mirroring
how an ATS over-indexes on hard requirements. Weights are intentionally simple
and data-driven so they are easy to tune later.
"""

from __future__ import annotations

import re
from collections import Counter

# Curated baseline weights. Anything not listed falls back to ``DEFAULT_WEIGHT``.
# Keys are lower-cased. Multi-word skills are matched as substrings.
SKILL_WEIGHTS: dict[str, float] = {
    "python": 10.0,
    "sql": 9.0,
    "fastapi": 9.0,
    "react": 9.0,
    "typescript": 8.5,
    "javascript": 8.0,
    "docker": 8.0,
    "kubernetes": 8.0,
    "aws": 8.0,
    "postgres": 8.0,
    "postgresql": 8.0,
    "excel": 8.0,
    "machine learning": 9.0,
    "tensorflow": 8.0,
    "pytorch": 8.0,
    "pandas": 7.5,
    "numpy": 7.0,
    "git": 6.5,
    "rest": 6.5,
    "api": 6.0,
    "communication": 6.0,
    "leadership": 5.0,
    "teamwork": 4.5,
}

DEFAULT_WEIGHT = 5.0

# Common English stopwords plus boilerplate frequently found in job posts.
STOPWORDS: frozenset[str] = frozenset(
    """
    a an and are as at be by for from has have in is it its of on or that the to
    with will you your we our us they their this these those be been being able
    role job work team teams company strong excellent good great ability years
    experience experiences required preferred plus must should responsibilities
    requirements who what when where why how etc using use used including include
    such across within into out over more most other than then them he she his her
    """.split()
)

# Word tokens that keep internal tech punctuation (node.js, c#, c++, ci-cd) but
# drop trailing punctuation so "docker." and "required." normalize cleanly.
_TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9+#]*(?:[.\-][a-zA-Z0-9+#]+)*")


def tokenize(text: str) -> list[str]:
    """Lower-case word tokens, preserving tech punctuation (c++, c#, node.js)."""
    return [m.group(0).lower() for m in _TOKEN_RE.finditer(text or "")]


def weight_for(term: str) -> float:
    """Return the configured weight for ``term`` (case-insensitive)."""
    return SKILL_WEIGHTS.get(term.lower().strip(), DEFAULT_WEIGHT)


def extract_keywords(text: str, top_n: int | None = None) -> list[tuple[str, float]]:
    """Extract candidate keywords from ``text`` ranked by weight x frequency.

    Returns a list of ``(term, score)`` tuples sorted by score descending. Known
    multi-word skills (e.g. "machine learning") are detected and boosted in
    addition to single-token frequencies.
    """
    lowered = (text or "").lower()
    tokens = [t for t in tokenize(text) if t not in STOPWORDS and len(t) > 1]
    freq = Counter(tokens)

    scores: dict[str, float] = {}
    for term, count in freq.items():
        scores[term] = weight_for(term) * (1 + 0.15 * (count - 1))

    # Boost recognized multi-word skills that single-token counting would miss.
    for phrase, w in SKILL_WEIGHTS.items():
        if " " in phrase and phrase in lowered:
            scores[phrase] = max(scores.get(phrase, 0.0), w)

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    return ranked[:top_n] if top_n else ranked
