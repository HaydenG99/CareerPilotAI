"""Application configuration.

Centralizes all environment-driven settings so the rest of the codebase never
reads ``os.environ`` directly. Backed by ``pydantic-settings`` so values can be
supplied via environment variables or a local ``.env`` file.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repository layout anchors. ``BACKEND_DIR`` is ``.../CareerPilotAI/backend``.
BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Typed application settings.

    Attributes are populated from environment variables (case-insensitive) or a
    ``.env`` file located at the backend root.
    """

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- General ---------------------------------------------------------
    app_name: str = "CareerPilot AI"
    environment: str = "development"
    debug: bool = True

    # --- Database --------------------------------------------------------
    # Default to a file-based SQLite DB inside the project ``data`` directory.
    database_url: str = f"sqlite:///{PROJECT_ROOT / 'data' / 'careerpilot.db'}"

    # --- CORS ------------------------------------------------------------
    # Comma-separated list of allowed origins for the frontend dashboard.
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # --- AI provider -----------------------------------------------------
    # ``stub`` requires no credentials and powers deterministic local runs.
    # Set to ``openai`` (and provide ``openai_api_key``) to use a real LLM.
    ai_provider: str = "stub"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    # --- Filesystem ------------------------------------------------------
    exports_dir: Path = PROJECT_ROOT / "exports"
    data_dir: Path = PROJECT_ROOT / "data"

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse ``cors_origins`` into a clean list of origin strings."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return a cached ``Settings`` instance (single source of truth)."""
    return Settings()
