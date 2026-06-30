"""Resume service: master-resume persistence + tailored-resume generation.

This is the heart of the product. Persistence methods manage the master resume
aggregate; ``tailor`` runs the deterministic ranking pipeline described in the
spec:

    load master -> analyze job -> rank bullets -> rank projects ->
    choose summary -> build tailored resume -> attach ATS score
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.education import Education
from app.models.experience import Bullet, Experience
from app.models.project import Project
from app.models.resume import Resume
from app.models.skill import Skill
from app.schemas.resume import (
    RankedProject,
    ResumeCreate,
    TailoredResume,
    TailorRequest,
)
from app.services.ats_service import ATSService
from app.services.keyword_service import KeywordService
from app.utils import similarity


class ResumeService:
    def __init__(
        self,
        db: Session,
        ats: ATSService | None = None,
        keywords: KeywordService | None = None,
    ) -> None:
        self._db = db
        self._ats = ats or ATSService()
        self._keywords = keywords or KeywordService()

    # --- Persistence -----------------------------------------------------

    def create(self, payload: ResumeCreate) -> Resume:
        """Persist a full master resume (profile + nested collections)."""
        resume = Resume(
            **payload.model_dump(
                exclude={"experiences", "projects", "skills", "education"}
            )
        )
        for exp in payload.experiences:
            experience = Experience(
                **exp.model_dump(exclude={"bullets"}),
                bullets=[Bullet(**b.model_dump()) for b in exp.bullets],
            )
            resume.experiences.append(experience)
        resume.projects = [Project(**p.model_dump()) for p in payload.projects]
        resume.skills = [Skill(**s.model_dump()) for s in payload.skills]
        resume.education = [Education(**e.model_dump()) for e in payload.education]

        self._db.add(resume)
        self._db.commit()
        self._db.refresh(resume)
        return resume

    def get(self, resume_id: int) -> Resume | None:
        stmt = (
            select(Resume)
            .where(Resume.id == resume_id)
            .options(
                selectinload(Resume.experiences).selectinload(Experience.bullets),
                selectinload(Resume.projects),
                selectinload(Resume.skills),
                selectinload(Resume.education),
            )
        )
        return self._db.execute(stmt).scalar_one_or_none()

    def list_all(self) -> list[Resume]:
        stmt = select(Resume).order_by(Resume.created_at.desc())
        return list(self._db.execute(stmt).scalars().all())

    def delete(self, resume_id: int) -> bool:
        resume = self._db.get(Resume, resume_id)
        if resume is None:
            return False
        self._db.delete(resume)
        self._db.commit()
        return True

    # --- Tailoring pipeline ---------------------------------------------

    def tailor(self, resume: Resume, request: TailorRequest) -> TailoredResume:
        """Generate a tailored resume + ATS score for a job description."""
        job = request.job_description

        selected_experiences = [
            self._tailor_experience(exp, job, request.max_bullets_per_experience)
            for exp in resume.experiences
        ]
        # Drop experiences that contributed no relevant bullets.
        selected_experiences = [e for e in selected_experiences if e["bullets"]]

        selected_projects = self._rank_projects(resume, job, request.max_projects)
        top_skills = self._select_top_skills(resume, job)
        summary = self._choose_summary(resume, top_skills)
        ats_score = self._ats.score(resume, job)

        return TailoredResume(
            full_name=resume.full_name,
            headline=resume.headline,
            summary=summary,
            top_skills=top_skills,
            selected_experiences=selected_experiences,
            selected_projects=selected_projects,
            ats_score=ats_score,
        )

    def _tailor_experience(
        self, exp: Experience, job: str, max_bullets: int
    ) -> dict:
        ranked = self._rank_bullets(exp, job)[:max_bullets]
        return {
            "company": exp.company,
            "title": exp.title,
            "start_date": exp.start_date,
            "end_date": exp.end_date,
            "bullets": [
                {"text": text, "score": round(score, 3)} for text, score in ranked
            ],
        }

    def _rank_bullets(
        self, exp: Experience, job: str
    ) -> list[tuple[str, float]]:
        if not exp.bullets:
            return []
        texts = [b.text for b in exp.bullets]
        ranked = similarity.rank_against(job, texts)
        results: list[tuple[str, float]] = []
        for idx, sim in ranked:
            bullet = exp.bullets[idx]
            # Blend semantic similarity with author-provided impact as tie-break.
            score = sim + 0.02 * bullet.impact_score
            results.append((bullet.text, score))
        results.sort(key=lambda pair: pair[1], reverse=True)
        return results

    def _rank_projects(
        self, resume: Resume, job: str, max_projects: int
    ) -> list[RankedProject]:
        if not resume.projects:
            return []
        texts = [
            f"{p.title} {p.description or ''} {p.technologies or ''}"
            for p in resume.projects
        ]
        ranked = similarity.rank_against(job, texts)
        results: list[RankedProject] = []
        for idx, sim in ranked:
            project = resume.projects[idx]
            score = sim + 0.02 * project.impact_score
            results.append(
                RankedProject(title=project.title, score=round(score, 3))
            )
        results.sort(key=lambda p: p.score, reverse=True)
        return results[:max_projects]

    def _select_top_skills(
        self, resume: Resume, job: str, limit: int = 12
    ) -> list[str]:
        job_keywords = {
            term for term, _ in self._keywords.extract_scored(job, 40)
        }
        scored: list[tuple[str, float]] = []
        for skill in resume.skills:
            name = skill.name.lower()
            relevant = any(name in kw or kw in name for kw in job_keywords)
            score = skill.weight + (10.0 if relevant else 0.0)
            scored.append((skill.name, score))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return [name for name, _ in scored[:limit]]

    def _choose_summary(self, resume: Resume, top_skills: list[str]) -> str | None:
        if resume.summary:
            return resume.summary
        if not top_skills:
            return resume.headline
        skills_str = ", ".join(top_skills[:5])
        headline = resume.headline or "Professional"
        return f"{headline} with demonstrated strengths in {skills_str}."
