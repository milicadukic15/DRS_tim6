from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.user import User
from app.services.image_service import delete_image, save_image
from app.utils.auth import get_current_user, login_required
from app.utils.errors import ApiError
from app.utils.user_validation import validate_password, validate_profile

profile_bp = Blueprint("profile", __name__)


@profile_bp.put("")
@login_required
def update_profile():
    """Izmena licnih podataka prijavljenog korisnika (uloga i lozinka se ovde ne menjaju)."""
    user = get_current_user()
    clean, errors = validate_profile(request.get_json(silent=True) or {})
    if errors:
        raise ApiError("Neispravni podaci.", 400, fields=errors)

    taken = User.query.filter(User.email == clean["email"], User.id != user.id).first()
    if taken:
        raise ApiError(
            "Nalog sa ovim email-om već postoji.", 409,
            fields={"email": "Email je zauzet."},
        )

    for field, value in clean.items():
        setattr(user, field, value)
    db.session.commit()
    return jsonify(user.to_dict())


@profile_bp.put("/password")
@login_required
def change_password():
    """Promena lozinke. Trazi trenutnu lozinku, da niko ne moze da je promeni sa tudjeg racunara."""
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    current = str(data.get("current_password") or "")
    new = str(data.get("new_password") or "")

    current_ok = len(current.encode("utf-8")) <= 72 and user.check_password(current)
    if not current_ok:
        raise ApiError(
            "Trenutna lozinka nije tačna.", 400,
            fields={"current_password": "Trenutna lozinka nije tačna."},
        )

    error = validate_password(new)
    if error:
        raise ApiError("Neispravna nova lozinka.", 400, fields={"new_password": error})

    user.set_password(new)
    db.session.commit()
    return jsonify({"message": "Lozinka je promenjena."})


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