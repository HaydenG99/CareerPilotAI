"""Tests for the ATS scoring service."""

from __future__ import annotations

from app.schemas.resume import ResumeCreate
from app.services.ats_service import WEIGHTS, ATSService
from app.services.resume_service import ResumeService


def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9


def test_score_components_in_range(db_session, example_resume_payload, sample_job):
    resume = ResumeService(db_session).create(ResumeCreate(**example_resume_payload))
    score = ATSService().score(resume, sample_job)

    for component in (
        score.total,
        score.skills,
        score.experience,
        score.projects,
        score.education,
        score.keywords,
        score.formatting,
    ):
        assert 0.0 <= component <= 100.0


def test_relevant_resume_outscores_irrelevant_job(
    db_session, example_resume_payload, sample_job
):
    resume = ResumeService(db_session).create(ResumeCreate(**example_resume_payload))
    ats = ATSService()

    relevant = ats.score(resume, sample_job)
    irrelevant = ats.score(
        resume, "Seeking a pastry chef skilled in croissants and macarons."
    )
    assert relevant.total > irrelevant.total


def test_matched_keywords_populated(db_session, example_resume_payload, sample_job):
    resume = ResumeService(db_session).create(ResumeCreate(**example_resume_payload))
    score = ATSService().score(resume, sample_job)
    assert "python" in score.matched_keywords
