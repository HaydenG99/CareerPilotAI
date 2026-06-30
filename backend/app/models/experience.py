"""Work experience and its constituent bullet points.

Bullets are first-class rows because the ranking algorithm scores each bullet
independently against a job description and selects the strongest ones.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.resume import Resume


class Experience(Base, TimestampMixin):
    __tablename__ = "experiences"

    id: Mapped[int] = mapped_column(primary_key=True)
    resume_id: Mapped[int] = mapped_column(
        ForeignKey("resumes.id", ondelete="CASCADE"), index=True
    )

    company: Mapped[str] = mapped_column(String(200))
    title: Mapped[str] = mapped_column(String(200))
    location: Mapped[str | None] = mapped_column(String(200), default=None)
    start_date: Mapped[str | None] = mapped_column(String(50), default=None)
    end_date: Mapped[str | None] = mapped_column(String(50), default=None)
    industry: Mapped[str | None] = mapped_column(String(120), default=None)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    resume: Mapped[Resume] = relationship(back_populates="experiences")
    bullets: Mapped[list[Bullet]] = relationship(
        back_populates="experience",
        cascade="all, delete-orphan",
        order_by="Bullet.sort_order",
    )


class Bullet(Base, TimestampMixin):
    __tablename__ = "bullets"

    id: Mapped[int] = mapped_column(primary_key=True)
    experience_id: Mapped[int] = mapped_column(
        ForeignKey("experiences.id", ondelete="CASCADE"), index=True
    )

    text: Mapped[str] = mapped_column(Text)
    # Comma-separated keyword tags surfaced by the author (optional hints).
    keywords: Mapped[str | None] = mapped_column(Text, default=None)
    category: Mapped[str | None] = mapped_column(String(120), default=None)
    # Author-assigned 0..10 impact score used as a tie-breaker in ranking.
    impact_score: Mapped[float] = mapped_column(Float, default=5.0)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    experience: Mapped[Experience] = relationship(back_populates="bullets")

    @property
    def keyword_list(self) -> list[str]:
        if not self.keywords:
            return []
        return [k.strip() for k in self.keywords.split(",") if k.strip()]
