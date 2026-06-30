"""Job-description parsing service.

Turns raw pasted job text into a lightly structured :class:`ParsedJob` using the
text utilities and simple, well-tested heuristics for company/title/location.
"""

from __future__ import annotations

import re

from app.schemas.job import ParsedJob
from app.services.keyword_service import KeywordService
from app.utils import parser

_AT_COMPANY_RE = re.compile(r"\bat\s+([A-Z][\w&.\- ]{1,40})")
_TITLE_HINTS = (
    "engineer",
    "developer",
    "scientist",
    "manager",
    "analyst",
    "designer",
    "architect",
    "intern",
    "lead",
)
_LOCATION_RE = re.compile(
    r"\b(remote|hybrid|on-?site|[A-Z][a-z]+,\s?[A-Z]{2})\b"
)


class JobService:
    def __init__(self, keywords: KeywordService | None = None) -> None:
        self._keywords = keywords or KeywordService()

    def parse_description(self, raw: str) -> ParsedJob:
        """Parse a raw job description into structured fields."""
        cleaned = parser.clean_text(raw)
        sections = parser.extract_sections(raw)
        lines = [ln for ln in cleaned.split("\n") if ln.strip()]

        return ParsedJob(
            company=self._company(cleaned),
            title=self._title(lines),
            location=self._location(cleaned),
            requirements=sections["requirements"][:20],
            responsibilities=sections["responsibilities"][:20],
            keywords=self._keywords.extract(cleaned, top_n=25),
        )

    def _company(self, text: str) -> str | None:
        match = _AT_COMPANY_RE.search(text)
        if match:
            return match.group(1).strip(" .")
        return None

    def _title(self, lines: list[str]) -> str | None:
        for line in lines[:8]:
            lowered = line.lower()
            if any(hint in lowered for hint in _TITLE_HINTS) and len(line) < 80:
                return line.strip()
        return lines[0].strip() if lines else None

    def _location(self, text: str) -> str | None:
        match = _LOCATION_RE.search(text)
        return match.group(0) if match else None
