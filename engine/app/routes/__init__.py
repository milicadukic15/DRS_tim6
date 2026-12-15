"""Svaka celina ima svoj Blueprint sa prefiksom /api/<celina>.

Novi Blueprint se dodaje ovde, npr:
    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
"""
from app.routes.health import health_bp


def register_blueprints(app):
    app.register_blueprint(health_bp, url_prefix="/api/health")