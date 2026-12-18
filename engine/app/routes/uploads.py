from flask import Blueprint, current_app, send_from_directory

uploads_bp = Blueprint("uploads", __name__)


@uploads_bp.get("/<path:filename>")
def serve_upload(filename):
    """Posluzuje sacuvane slike: GET /uploads/profiles/<ime>.jpg"""
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)