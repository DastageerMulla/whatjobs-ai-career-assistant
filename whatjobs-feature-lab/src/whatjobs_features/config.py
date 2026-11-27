from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    flask_env: str
    secret_key: str
    gemini_api_key: str | None
    gemini_model: str
    ai_timeout_seconds: int
    ai_max_retries: int
    max_resume_bytes: int
    data_dir: Path

    @classmethod
    def from_environment(cls) -> Settings:
        project_root = Path(__file__).resolve().parents[2]
        load_dotenv(project_root / ".env")
        configured_data_dir = Path(os.getenv("DATA_DIR", "data/fixtures"))
        if not configured_data_dir.is_absolute():
            configured_data_dir = project_root / configured_data_dir
        return cls(
            flask_env=os.getenv("FLASK_ENV", "development"),
            secret_key=os.getenv("SECRET_KEY", "local-development-only"),
            gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"),
            ai_timeout_seconds=int(os.getenv("AI_TIMEOUT_SECONDS", "30")),
            ai_max_retries=int(os.getenv("AI_MAX_RETRIES", "2")),
            max_resume_bytes=int(os.getenv("MAX_RESUME_BYTES", "5242880")),
            data_dir=configured_data_dir.resolve(),
        )

