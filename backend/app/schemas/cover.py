"""Schemas for cover-letter generation."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CoverLetterRequest(BaseModel):
    resume_id: int
    job_description: str = Field(min_length=1)
    company: str | None = None
    title: str | None = None
    tone: str = "professional"


class CoverLetterOut(BaseModel):
    content: str
    provider: str
