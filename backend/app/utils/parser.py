"""Job-description text parsing helpers.

Per the project guidelines we operate on user-provided job-description text (or
supported APIs) rather than scraping sites that prohibit it. This module focuses
on cleaning and lightly structuring raw pasted text.
"""

from __future__ import annotations

import re

_WHITESPACE_RE = re.compile(r"[ \t]+")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
_BULLET_RE = re.compile(r"^[\s]*[-•*\u2022·]+\s*", re.MULTILINE)


def clean_text(raw: str) -> str:
    """Normalize whitespace and bullet glyphs in a pasted job description."""
    if not raw:
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = _BULLET_RE.sub("", text)
    text = _WHITESPACE_RE.sub(" ", text)
    text = _MULTI_NEWLINE_RE.sub("\n\n", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    """Naive sentence/line splitter suitable for requirement extraction."""
    parts = re.split(r"(?<=[.!?])\s+|\n+", text or "")
    return [p.strip() for p in parts if p.strip()]


def extract_sections(text: str) -> dict[str, list[str]]:
    """Bucket lines into ``requirements`` / ``responsibilities`` / ``other``.

    Uses lightweight heading and keyword heuristics. Returns lists of cleaned
    lines per bucket; callers may further process them.
    """
    requirements: list[str] = []
    responsibilities: list[str] = []
    other: list[str] = []

    current = other
    for line in clean_text(text).split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        lowered = stripped.lower()
        if re.match(r"(requirements|qualifications|what you.ll need|must have)", lowered):  # noqa: E501
            current = requirements
            continue
        if re.match(r"(responsibilities|what you.ll do|the role|duties)", lowered):
            current = responsibilities
            continue
        current.append(stripped)

    return {
        "requirements": requirements,
        "responsibilities": responsibilities,
        "other": other,
    }
