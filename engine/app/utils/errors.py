from flask import jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    """Baci iz bilo koje rute:
        raise ApiError("Lokacija ne postoji", 404)
        raise ApiError("Neispravni podaci", 400, fields={"email": "Obavezno polje."})
    """

    def __init__(self, message, status_code=400, fields=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.fields = fields


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(e):
        body = {"error": e.message}
        if e.fields:
            body["fields"] = e.fields
        return jsonify(body), e.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        if e.code == 413:
            return jsonify({"error": "Fajl je prevelik (najviše 5 MB)."}), 413
        return jsonify({"error": e.description}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        app.logger.exception(e)
        return jsonify({"error": "Interna greska servera"}), 500