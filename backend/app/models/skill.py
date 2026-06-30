"""Candidate skills with weights used by the keyword ranker."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.resume import Resume


class Skill(Base, TimestampMixin):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(primary_key=True)
    resume_id: Mapped[int] = mapped_column(
        ForeignKey("resumes.id", ondelete="CASCADE"), index=True
    )

    name: Mapped[str] = mapped_column(String(120))
    category: Mapped[str | None] = mapped_column(String(120), default=None)
    # Relative importance (0..10) the candidate places on this skill.
    weight: Mapped[float] = mapped_column(Float, default=5.0)

    resume: Mapped[Resume] = relationship(back_populates="skills")
