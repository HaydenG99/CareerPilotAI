"""Job endpoints: parse a description and compute an ATS score."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.api.deps import get_ats_service, get_job_service, get_resume_service
from app.schemas.job import JobParseRequest, ParsedJob
from app.schemas.resume import ATSScore
from app.services.ats_service import ATSService
from app.services.job_service import JobService
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/jobs", tags=["jobs"])


class ScoreRequest(BaseModel):
    resume_id: int
    job_description: str = Field(min_length=1)


@router.post("/parse", response_model=ParsedJob)
def parse_job(
    payload: JobParseRequest,
    service: JobService = Depends(get_job_service),
) -> ParsedJob:
    """Parse a raw job description into structured fields + keywords."""
    return service.parse_description(payload.job_description)


@router.post("/score", response_model=ATSScore)
def score_job(
    payload: ScoreRequest,
    resumes: ResumeService = Depends(get_resume_service),
    ats: ATSService = Depends(get_ats_service),
) -> ATSScore:
    """Compute the ATS match score for a resume against a job description."""
    resume = resumes.get(payload.resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return ats.score(resume, payload.job_description)
