"""Schemas for the master resume aggregate and tailored-resume output."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class BulletBase(BaseModel):
    text: str
    keywords: str | None = None
    category: str | None = None
    impact_score: float = 5.0
    sort_order: int = 0


class BulletCreate(BulletBase):
    pass


class BulletOut(BulletBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ExperienceBase(BaseModel):
    company: str
    title: str
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    industry: str | None = None
    sort_order: int = 0


class ExperienceCreate(ExperienceBase):
    bullets: list[BulletCreate] = Field(default_factory=list)


class ExperienceOut(ExperienceBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    bullets: list[BulletOut] = Field(default_factory=list)


class ProjectBase(BaseModel):
    title: str
    description: str | None = None
    technologies: str | None = None
    keywords: str | None = None
    url: str | None = None
    difficulty: float = 5.0
    impact_score: float = 5.0
    sort_order: int = 0


class ProjectCreate(ProjectBase):
    pass


class ProjectOut(ProjectBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class SkillBase(BaseModel):
    name: str
    category: str | None = None
    weight: float = 5.0


class SkillCreate(SkillBase):
    pass


class SkillOut(SkillBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class EducationBase(BaseModel):
    school: str
    degree: str | None = None
    field_of_study: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    gpa: str | None = None
    sort_order: int = 0


class EducationCreate(EducationBase):
    pass


class EducationOut(EducationBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ResumeBase(BaseModel):
    full_name: str
    headline: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    website: str | None = None
    linkedin: str | None = None
    github: str | None = None
    summary: str | None = None


class ResumeCreate(ResumeBase):
    """Full master-resume payload, used to import a master resume JSON."""

    experiences: list[ExperienceCreate] = Field(default_factory=list)
    projects: list[ProjectCreate] = Field(default_factory=list)
    skills: list[SkillCreate] = Field(default_factory=list)
    education: list[EducationCreate] = Field(default_factory=list)


class ResumeOut(ResumeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    experiences: list[ExperienceOut] = Field(default_factory=list)
    projects: list[ProjectOut] = Field(default_factory=list)
    skills: list[SkillOut] = Field(default_factory=list)
    education: list[EducationOut] = Field(default_factory=list)


# --- Tailored resume generation -----------------------------------------


class TailorRequest(BaseModel):
    """Request to generate a tailored resume for a job description."""

    job_description: str = Field(min_length=1)
    max_bullets_per_experience: int = 4
    max_projects: int = 3


class RankedBullet(BaseModel):
    text: str
    score: float
    experience: str


class RankedProject(BaseModel):
    title: str
    score: float


class TailoredResume(BaseModel):
    """Deterministically tailored resume plus the ATS score breakdown."""

    full_name: str
    headline: str | None = None
    summary: str | None = None
    top_skills: list[str]
    selected_experiences: list[dict]
    selected_projects: list[RankedProject]
    ats_score: ATSScore


class ATSScore(BaseModel):
    """Weighted ATS match score and its components (all 0..100)."""

    total: float
    skills: float
    experience: float
    projects: float
    education: float
    keywords: float
    formatting: float
    matched_keywords: list[str] = Field(default_factory=list)
    missing_keywords: list[str] = Field(default_factory=list)


TailoredResume.model_rebuild()
