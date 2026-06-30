"""Cover-letter endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_cover_service, get_resume_service
from app.schemas.cover import CoverLetterOut, CoverLetterRequest
from app.services.cover_service import CoverService
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/cover-letters", tags=["cover-letters"])


@router.post("", response_model=CoverLetterOut)
def generate_cover_letter(
    request: CoverLetterRequest,
    resumes: ResumeService = Depends(get_resume_service),
    cover: CoverService = Depends(get_cover_service),
) -> CoverLetterOut:
    """Generate a cover letter for a resume + job description."""
    resume = resumes.get(request.resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return cover.generate(resume, request)
