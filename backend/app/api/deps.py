"""Shared FastAPI dependencies (service wiring).

Each service is constructed per-request with its required collaborators. This
keeps routes thin and makes services trivially unit-testable in isolation.
"""

from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ats_service import ATSService
from app.services.cover_service import CoverService
from app.services.job_service import JobService
from app.services.keyword_service import KeywordService
from app.services.resume_service import ResumeService


def get_resume_service(db: Session = Depends(get_db)) -> ResumeService:
    return ResumeService(db)


def get_ats_service() -> ATSService:
    return ATSService()


def get_job_service() -> JobService:
    return JobService()


def get_keyword_service() -> KeywordService:
    return KeywordService()


def get_cover_service() -> CoverService:
    return CoverService()
