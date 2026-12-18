from flask import jsonify

from app.cache.token_blocklist import is_blocked


def register_jwt_handlers(jwt):
    @jwt.token_in_blocklist_loader
    def check_if_revoked(jwt_header, jwt_payload):
        return is_blocked(jwt_payload["jti"])

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({"error": "Potrebna je prijava."}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({"error": "Token nije ispravan."}), 401

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return jsonify({"error": "Sesija je istekla, prijavi se ponovo."}), 401

    @jwt.revoked_token_loader
    def revoked_token(jwt_header, jwt_payload):
        return jsonify({"error": "Odjavljena si, prijavi se ponovo."}), 401