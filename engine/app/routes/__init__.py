"""Svaka celina ima svoj Blueprint sa prefiksom /api/<celina>."""
from app.routes.auth import auth_bp
from app.routes.health import health_bp


def register_blueprints(app):
    app.register_blueprint(health_bp, url_prefix="/api/health")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")