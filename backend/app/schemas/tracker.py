"""Schemas for the application tracker."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.models.application import ApplicationStatus


class ApplicationBase(BaseModel):
    company: str
    title: str
    location: str | None = None
    url: str | None = None
    job_description: str | None = None
    status: ApplicationStatus = ApplicationStatus.saved
    ats_score: float | None = None
    notes: str | None = None


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    company: str | None = None
    title: str | None = None
    location: str | None = None
    url: str | None = None
    job_description: str | None = None
    status: ApplicationStatus | None = None
    ats_score: float | None = None
    notes: str | None = None


class ApplicationOut(ApplicationBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
