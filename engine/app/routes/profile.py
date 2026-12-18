from flask import Blueprint, jsonify, request

from app.extensions import db
from app.services.image_service import delete_image, save_image
from app.utils.auth import get_current_user, login_required

profile_bp = Blueprint("profile", __name__)


@profile_bp.post("/image")
@login_required
def upload_profile_image():
    """Postavlja sliku profila prijavljenog korisnika. Fajl se salje kao polje 'image'."""
    user = get_current_user()
    new_url = save_image(request.files.get("image"), folder="profiles")
    old_url = user.profile_image_url

    user.profile_image_url = new_url
    db.session.commit()
    delete_image(old_url)
    return jsonify(user.to_dict())