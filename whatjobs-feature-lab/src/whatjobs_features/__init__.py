from __future__ import annotations

from flask import Flask

from .api import api
from .config import Settings
from .errors import register_error_handlers
from .web import web


def create_app(test_config: dict | None = None) -> Flask:
    settings = Settings.from_environment()
    app = Flask(__name__)
    app.config.update(
        DEBUG=settings.flask_env == "development",
        SECRET_KEY=settings.secret_key,
        SETTINGS=settings,
        MAX_CONTENT_LENGTH=settings.max_resume_bytes + 1_048_576,
        SEND_FILE_MAX_AGE_DEFAULT=0 if settings.flask_env == "development" else 43_200,
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)

    app.register_blueprint(web)
    app.register_blueprint(api, url_prefix="/api/v1")
    register_error_handlers(app)
    return app

