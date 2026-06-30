"""Resume/cover-letter export service.

Milestone 1 ships a dependency-free Markdown exporter so the pipeline is
end-to-end usable today. DOCX/PDF exporters are stubbed with a clear, typed
interface (and ``NotImplementedError``) to be filled in Milestone 2 using the
``.docx`` templates under ``backend/app/templates``.
"""

from __future__ import annotations

from pathlib import Path

from app.config import get_settings
from app.schemas.resume import TailoredResume


class ExportService:
    def __init__(self) -> None:
        self._exports_dir = get_settings().exports_dir
        self._exports_dir.mkdir(parents=True, exist_ok=True)

    def to_markdown(self, resume: TailoredResume) -> str:
        """Render a tailored resume to Markdown."""
        lines: list[str] = [f"# {resume.full_name}"]
        if resume.headline:
            lines.append(f"*{resume.headline}*")
        if resume.summary:
            lines += ["", "## Summary", resume.summary]

        if resume.top_skills:
            lines += ["", "## Skills", ", ".join(resume.top_skills)]

        if resume.selected_experiences:
            lines += ["", "## Experience"]
            for exp in resume.selected_experiences:
                dates = " – ".join(
                    d for d in (exp.get("start_date"), exp.get("end_date")) if d
                )
                header = f"### {exp['title']}, {exp['company']}"
                lines.append(f"{header}  {dates}".rstrip())
                for bullet in exp["bullets"]:
                    lines.append(f"- {bullet['text']}")

        if resume.selected_projects:
            lines += ["", "## Projects"]
            for proj in resume.selected_projects:
                lines.append(f"- {proj.title}")

        lines += [
            "",
            "## ATS Match",
            f"**Total: {resume.ats_score.total}/100**",
        ]
        return "\n".join(lines) + "\n"

    def save_markdown(self, resume: TailoredResume, filename: str) -> Path:
        """Write the Markdown export to the exports directory and return its path."""
        path = self._exports_dir / filename
        path.write_text(self.to_markdown(resume), encoding="utf-8")
        return path

    def save_docx(self, resume: TailoredResume, filename: str) -> Path:  # noqa: ARG002
        """Export to DOCX. Planned for Milestone 2 (python-docx + templates)."""
        raise NotImplementedError(
            "DOCX export is planned for Milestone 2 (see app/templates)."
        )

    def save_pdf(self, resume: TailoredResume, filename: str) -> Path:  # noqa: ARG002
        """Export to PDF. Planned for Milestone 2."""
        raise NotImplementedError("PDF export is planned for Milestone 2.")
