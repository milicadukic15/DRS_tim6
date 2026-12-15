from flask import jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    """Baci iz bilo koje rute:  raise ApiError("Lokacija ne postoji", 404)"""

    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(e):
        return jsonify({"error": e.message}), e.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        return jsonify({"error": e.description}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        app.logger.exception(e)
        return jsonify({"error": "Interna greska servera"}), 500