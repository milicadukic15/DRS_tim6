"""Uvoz u ostatku koda:  from app.extensions import db, jwt, redis_client"""
import redis
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
socketio = SocketIO()


class _RedisProxy:
    """Redis klijent koji se povezuje tek u init_app (posle ucitavanja konfiguracije)."""

    def __init__(self):
        self._client = None

    def init_app(self, app):
        self._client = redis.Redis.from_url(app.config["REDIS_URL"], decode_responses=True)

    def __getattr__(self, name):
        if self._client is None:
            raise RuntimeError("Redis nije inicijalizovan (pozovi create_app)")
        return getattr(self._client, name)


redis_client = _RedisProxy()