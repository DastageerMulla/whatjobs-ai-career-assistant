from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from whatjobs_features import create_app  # noqa: E402


@pytest.fixture()
def app():
    application = create_app({"TESTING": True})
    application.config["SETTINGS"] = replace(
        application.config["SETTINGS"],
        gemini_api_key=None,
    )
    return application


@pytest.fixture()
def client(app):
    return app.test_client()

