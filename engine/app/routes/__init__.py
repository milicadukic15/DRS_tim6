"""Svaka celina ima svoj Blueprint sa prefiksom /api/<celina>."""
from app.routes.auth import auth_bp
from app.routes.comments import comments_bp
from app.routes.health import health_bp
from app.routes.locations import locations_bp
from app.routes.profile import profile_bp
from app.routes.role_requests import role_requests_bp
from app.routes.uploads import uploads_bp
from app.routes.locations import locations_bp
from app.routes.ratings import ratings_bp
from app.routes.admin import admin_bp


def register_blueprints(app):
    app.register_blueprint(health_bp, url_prefix="/api/health")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(locations_bp, url_prefix="/api/locations")
    app.register_blueprint(role_requests_bp, url_prefix="/api/role-requests")
    app.register_blueprint(profile_bp, url_prefix="/api/profile")
    app.register_blueprint(uploads_bp, url_prefix="/uploads")
    app.register_blueprint(locations_bp, url_prefix="/api/locations")
    app.register_blueprint(ratings_bp, url_prefix="/api/locations")
    app.register_blueprint(comments_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
