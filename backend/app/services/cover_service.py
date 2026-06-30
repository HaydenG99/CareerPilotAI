"""Cover-letter generation service.

Builds a structured prompt from the master resume + job context and delegates
text generation to the configured AI provider. With the default stub provider
this returns a deterministic draft; with OpenAI configured it returns a tailored
letter.
"""

from __future__ import annotations

from app.ai import ChatMessage, get_provider
from app.config import BACKEND_DIR
from app.models.resume import Resume
from app.schemas.cover import CoverLetterOut, CoverLetterRequest

PROMPTS_DIR = BACKEND_DIR / "app" / "prompts"


class CoverService:
    def __init__(self) -> None:
        self._provider = get_provider()

    def _load_prompt(self, name: str) -> str:
        path = PROMPTS_DIR / name
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def _resume_brief(self, resume: Resume) -> str:
        """Compact text summary of the resume for prompt context."""
        skills = ", ".join(s.name for s in resume.skills[:15])
        lines = [f"Name: {resume.full_name}"]
        if resume.headline:
            lines.append(f"Headline: {resume.headline}")
        if resume.summary:
            lines.append(f"Summary: {resume.summary}")
        if skills:
            lines.append(f"Skills: {skills}")
        for exp in resume.experiences[:4]:
            lines.append(f"- {exp.title} at {exp.company}")
            for bullet in exp.bullets[:3]:
                lines.append(f"    * {bullet.text}")
        return "\n".join(lines)

    def generate(self, resume: Resume, request: CoverLetterRequest) -> CoverLetterOut:
        """Generate a cover letter for ``resume`` targeting the job."""
        template = self._load_prompt("cover_prompt.txt")
        company = request.company or "the company"
        title = request.title or "the role"

        user_prompt = template.format(
            company=company,
            title=title,
            tone=request.tone,
            resume_brief=self._resume_brief(resume),
            job_description=request.job_description,
        )

        messages = [
            ChatMessage(
                role="system",
                content=(
                    "You are an expert career writer. Produce concise, specific, "
                    "achievement-oriented cover letters with no clichés."
                ),
            ),
            ChatMessage(role="user", content=user_prompt),
        ]
        content = self._provider.complete(messages, temperature=0.7, max_tokens=700)
        return CoverLetterOut(content=content, provider=self._provider.name)
