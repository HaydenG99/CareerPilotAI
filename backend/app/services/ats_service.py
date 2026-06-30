"""ATS match scoring.

Computes a weighted 0..100 score for how well a master resume matches a job
description, broken down into the components from the project spec:

    Skills 30% · Experience 25% · Projects 20% · Education 10%
    Keywords 10% · Formatting 5%

Every component is deterministic and explainable, which is exactly what makes the
score trustworthy (and demoable without an LLM).
"""

from __future__ import annotations

from app.models.resume import Resume
from app.schemas.resume import ATSScore
from app.services.keyword_service import KeywordService
from app.utils import similarity

# Component weights (must sum to 1.0).
WEIGHTS = {
    "skills": 0.30,
    "experience": 0.25,
    "projects": 0.20,
    "education": 0.10,
    "keywords": 0.10,
    "formatting": 0.05,
}


class ATSService:
    def __init__(self, keywords: KeywordService | None = None) -> None:
        self._keywords = keywords or KeywordService()

    def score(self, resume: Resume, job_description: str) -> ATSScore:
        """Return the full ATS score breakdown for ``resume`` vs the job."""
        job_keywords = [
            term for term, _ in self._keywords.extract_scored(job_description, 30)
        ]

        skills = self._skills_component(resume, job_keywords)
        experience = self._experience_component(resume, job_description)
        projects = self._projects_component(resume, job_description)
        education = self._education_component(resume)
        keywords, matched, missing = self._keyword_component(resume, job_keywords)
        formatting = self._formatting_component(resume)

        total = (
            skills * WEIGHTS["skills"]
            + experience * WEIGHTS["experience"]
            + projects * WEIGHTS["projects"]
            + education * WEIGHTS["education"]
            + keywords * WEIGHTS["keywords"]
            + formatting * WEIGHTS["formatting"]
        )

        return ATSScore(
            total=round(total, 1),
            skills=round(skills, 1),
            experience=round(experience, 1),
            projects=round(projects, 1),
            education=round(education, 1),
            keywords=round(keywords, 1),
            formatting=round(formatting, 1),
            matched_keywords=matched,
            missing_keywords=missing,
        )

    # --- Components (each returns 0..100) --------------------------------

    def _skills_component(self, resume: Resume, job_keywords: list[str]) -> float:
        if not job_keywords:
            return 0.0
        resume_skills = {s.name.lower() for s in resume.skills}
        if not resume_skills:
            return 0.0
        hits = sum(
            1
            for kw in job_keywords
            if any(kw in skill or skill in kw for skill in resume_skills)
        )
        return min(100.0, 100.0 * hits / len(job_keywords))

    def _experience_component(self, resume: Resume, job: str) -> float:
        bullets = [b.text for exp in resume.experiences for b in exp.bullets]
        if not bullets:
            return 0.0
        corpus = " ".join(bullets)
        # Scale cosine similarity into a friendlier 0..100 range.
        return min(100.0, similarity.cosine_similarity(job, corpus) * 250.0)

    def _projects_component(self, resume: Resume, job: str) -> float:
        texts = [
            f"{p.title} {p.description or ''} {p.technologies or ''}"
            for p in resume.projects
        ]
        if not texts:
            return 0.0
        corpus = " ".join(texts)
        return min(100.0, similarity.cosine_similarity(job, corpus) * 250.0)

    def _education_component(self, resume: Resume) -> float:
        # Presence-based: education rarely drives ATS rejection on its own.
        return 100.0 if resume.education else 40.0

    def _keyword_component(
        self, resume: Resume, job_keywords: list[str]
    ) -> tuple[float, list[str], list[str]]:
        if not job_keywords:
            return 0.0, [], []
        resume_text = self._resume_text(resume).lower()
        matched = [kw for kw in job_keywords if kw in resume_text]
        missing = [kw for kw in job_keywords if kw not in resume_text]
        score = 100.0 * len(matched) / len(job_keywords)
        return score, matched[:20], missing[:20]

    def _formatting_component(self, resume: Resume) -> float:
        # Reward complete, well-structured resumes (contact info + sections).
        checks = [
            bool(resume.email),
            bool(resume.phone or resume.location),
            bool(resume.experiences),
            bool(resume.skills),
            bool(resume.summary),
        ]
        return 100.0 * sum(checks) / len(checks)

    def _resume_text(self, resume: Resume) -> str:
        parts: list[str] = [resume.summary or "", resume.headline or ""]
        parts += [s.name for s in resume.skills]
        for exp in resume.experiences:
            parts.append(f"{exp.title} {exp.company} {exp.industry or ''}")
            parts += [b.text for b in exp.bullets]
        for proj in resume.projects:
            parts.append(
                f"{proj.title} {proj.description or ''} {proj.technologies or ''}"
            )
        return " ".join(parts)
