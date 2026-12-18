from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, jwt, migrate, redis_client, socketio


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    redis_client.init_app(app)
    socketio.init_app(
        app,
        cors_allowed_origins=app.config["CLIENT_URL"],
        async_mode=app.config["SOCKETIO_ASYNC_MODE"],
    )
    CORS(app, resources={r"/api/*": {"origins": app.config["CLIENT_URL"]}})

    from app.utils.jwt_handlers import register_jwt_handlers
    register_jwt_handlers(jwt)

    # Modeli moraju biti uvezeni da bi ih Flask-Migrate video
    from app import models  # noqa: F401

    from app.services import socket_service  # noqa: F401  (registruje socket dogadjaje)

    from app.routes import register_blueprints
    register_blueprints(app)

    from app.utils.errors import register_error_handlers
    register_error_handlers(app)

    return app