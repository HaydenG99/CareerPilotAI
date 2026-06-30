"""Schemas for job-description parsing and analysis."""

from __future__ import annotations

from pydantic import BaseModel, Field


class JobParseRequest(BaseModel):
    job_description: str = Field(min_length=1)


class ParsedJob(BaseModel):
    company: str | None = None
    title: str | None = None
    location: str | None = None
    requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
