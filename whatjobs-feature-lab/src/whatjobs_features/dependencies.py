from __future__ import annotations

from flask import current_app

from .config import Settings
from .integrations.gemini import GeminiClient
from .repositories import JsonRepository


def get_repository() -> JsonRepository:
    settings: Settings = current_app.config["SETTINGS"]
    return JsonRepository(settings.data_dir)


def get_gemini_client() -> GeminiClient:
    settings: Settings = current_app.config["SETTINGS"]
    return GeminiClient(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
        timeout_seconds=settings.ai_timeout_seconds,
        max_retries=settings.ai_max_retries,
    )

