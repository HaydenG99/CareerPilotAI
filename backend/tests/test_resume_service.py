"""Tests for resume persistence and the tailoring pipeline."""

from __future__ import annotations

from app.schemas.resume import ResumeCreate, TailorRequest
from app.services.resume_service import ResumeService


def test_create_and_get_roundtrip(db_session, example_resume_payload):
    service = ResumeService(db_session)
    created = service.create(ResumeCreate(**example_resume_payload))

    fetched = service.get(created.id)
    assert fetched is not None
    assert fetched.full_name == "Jordan Rivera"
    assert len(fetched.experiences) == 2
    assert len(fetched.skills) == 8


def test_tailor_selects_and_ranks(db_session, example_resume_payload, sample_job):
    service = ResumeService(db_session)
    resume = service.create(ResumeCreate(**example_resume_payload))

    tailored = service.tailor(
        resume, TailorRequest(job_description=sample_job, max_bullets_per_experience=2)
    )

    # Bullets per experience are capped by the request.
    for exp in tailored.selected_experiences:
        assert len(exp["bullets"]) <= 2
        # Ranked descending by score.
        scores = [b["score"] for b in exp["bullets"]]
        assert scores == sorted(scores, reverse=True)

    # Python should surface as a top skill for a Python-heavy job.
    assert any("python" in s.lower() for s in tailored.top_skills)
    assert tailored.ats_score.total > 0


def test_tailor_generates_summary_when_missing(
    db_session, example_resume_payload, sample_job
):
    # The example resume has summary=null, exercising the fallback generator.
    service = ResumeService(db_session)
    resume = service.create(ResumeCreate(**example_resume_payload))
    tailored = service.tailor(resume, TailorRequest(job_description=sample_job))
    assert tailored.summary
