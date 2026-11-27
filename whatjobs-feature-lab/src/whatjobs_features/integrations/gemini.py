from __future__ import annotations

import time
from typing import TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel

from ..errors import AppError

ResponseT = TypeVar("ResponseT", bound=BaseModel)


class GeminiClient:
    def __init__(self, api_key: str | None, model: str, timeout_seconds: int, max_retries: int):
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def generate_structured(self, prompt: str, schema: type[ResponseT]) -> ResponseT:
        if not self.api_key:
            raise AppError(
                "Gemini is not configured. Add GEMINI_API_KEY to the .env file.",
                503,
                "ai_not_configured",
            )

        client = genai.Client(
            api_key=self.api_key,
            http_options=types.HttpOptions(timeout=self.timeout_seconds * 1000),
        )
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        response_mime_type="application/json",
                        response_json_schema=schema.model_json_schema(),
                    ),
                )
                if not response.text:
                    raise ValueError("Gemini returned an empty response")
                return schema.model_validate_json(response.text)
            except Exception as error:  # SDK exposes several transport-specific errors
                last_error = error
                if attempt < self.max_retries:
                    time.sleep(0.25 * (2**attempt))

        raise AppError(
            f"The AI service could not complete the request: {last_error}",
            502,
            "ai_service_error",
        ) from last_error

