from __future__ import annotations

from flask import Flask, jsonify, request
from pydantic import ValidationError


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, code: str = "bad_request"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return jsonify({"error": {"code": error.code, "message": error.message}}), error.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        return jsonify({"error": {"code": "validation_error", "details": error.errors()}}), 422

    @app.errorhandler(404)
    def handle_not_found(_error):
        if request.path.startswith("/api/"):
            return jsonify({"error": {"code": "not_found", "message": "Resource not found"}}), 404
        return "Page not found", 404

    @app.errorhandler(413)
    def handle_request_too_large(_error):
        return jsonify(
            {
                "error": {
                    "code": "request_too_large",
                    "message": "The uploaded file is too large. Maximum resume size is 5 MB.",
                }
            }
        ), 413

    @app.errorhandler(500)
    def handle_server_error(error):
        app.logger.exception("Unhandled application error", exc_info=error)
        return jsonify({"error": {"code": "internal_error", "message": "Unexpected error"}}), 500

