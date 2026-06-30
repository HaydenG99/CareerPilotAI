"""Resume endpoints: master-resume CRUD + tailored-resume generation."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_resume_service
from app.models.resume import Resume
from app.schemas.resume import (
    ResumeCreate,
    ResumeOut,
    TailoredResume,
    TailorRequest,
)
from app.services.export_service import ExportService
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("", response_model=ResumeOut, status_code=status.HTTP_201_CREATED)
def create_resume(
    payload: ResumeCreate,
    service: ResumeService = Depends(get_resume_service),
) -> Resume:
    """Create (import) a master resume from a full JSON payload."""
    return service.create(payload)


@router.get("", response_model=list[ResumeOut])
def list_resumes(
    service: ResumeService = Depends(get_resume_service),
) -> list[Resume]:
    return service.list_all()


@router.get("/{resume_id}", response_model=ResumeOut)
def get_resume(
    resume_id: int,
    service: ResumeService = Depends(get_resume_service),
) -> Resume:
    resume = service.get(resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


@router.delete(
    "/{resume_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None
)
def delete_resume(
    resume_id: int,
    service: ResumeService = Depends(get_resume_service),
) -> None:
    if not service.delete(resume_id):
        raise HTTPException(status_code=404, detail="Resume not found")


@router.post("/{resume_id}/tailor", response_model=TailoredResume)
def tailor_resume(
    resume_id: int,
    request: TailorRequest,
    service: ResumeService = Depends(get_resume_service),
) -> TailoredResume:
    """Generate a tailored resume + ATS score for a job description."""
    resume = service.get(resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return service.tailor(resume, request)


@router.post("/{resume_id}/export/markdown")
def export_markdown(
    resume_id: int,
    request: TailorRequest,
    service: ResumeService = Depends(get_resume_service),
) -> dict[str, str]:
    """Tailor then export the resume to Markdown; returns the rendered text."""
    resume = service.get(resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    tailored = service.tailor(resume, request)
    markdown = ExportService().to_markdown(tailored)
    return {"format": "markdown", "content": markdown}
