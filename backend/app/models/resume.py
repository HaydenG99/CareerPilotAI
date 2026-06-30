"""The master resume aggregate root.

A ``Resume`` is the candidate's single "master" record: profile fields plus all
experiences, projects, skills, and education. Tailored resumes are derived from
this aggregate at request time rather than stored as separate rows.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.education import Education
    from app.models.experience import Experience
    from app.models.project import Project
    from app.models.skill import Skill


class Resume(Base, TimestampMixin):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(primary_key=True)

    # --- Profile ---------------------------------------------------------
    full_name: Mapped[str] = mapped_column(String(200))
    headline: Mapped[str | None] = mapped_column(String(300), default=None)
    email: Mapped[str | None] = mapped_column(String(200), default=None)
    phone: Mapped[str | None] = mapped_column(String(50), default=None)
    location: Mapped[str | None] = mapped_column(String(200), default=None)
    website: Mapped[str | None] = mapped_column(String(300), default=None)
    linkedin: Mapped[str | None] = mapped_column(String(300), default=None)
    github: Mapped[str | None] = mapped_column(String(300), default=None)
    summary: Mapped[str | None] = mapped_column(Text, default=None)

    # --- Relationships ---------------------------------------------------
    experiences: Mapped[list[Experience]] = relationship(
        back_populates="resume",
        cascade="all, delete-orphan",
        order_by="Experience.sort_order",
    )
    projects: Mapped[list[Project]] = relationship(
        back_populates="resume",
        cascade="all, delete-orphan",
        order_by="Project.sort_order",
    )
    skills: Mapped[list[Skill]] = relationship(
        back_populates="resume", cascade="all, delete-orphan"
    )
    education: Mapped[list[Education]] = relationship(
        back_populates="resume",
        cascade="all, delete-orphan",
        order_by="Education.sort_order",
    )
