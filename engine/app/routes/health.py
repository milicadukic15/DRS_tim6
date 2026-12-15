from flask import Blueprint, jsonify
from sqlalchemy import text

from app.extensions import db, redis_client

health_bp = Blueprint("health", __name__)


@health_bp.get("")
def health():
    status = {"engine": "ok"}

    try:
        db.session.execute(text("SELECT 1"))
        status["database"] = "ok"
    except Exception as e:  # noqa: BLE001
        status["database"] = f"greska: {e.__class__.__name__}"

    try:
        redis_client.ping()
        status["redis"] = "ok"
    except Exception as e:  # noqa: BLE001
        status["redis"] = f"greska: {e.__class__.__name__}"

    ok = status["database"] == "ok" and status["redis"] == "ok"
    return jsonify(status), (200 if ok else 503)