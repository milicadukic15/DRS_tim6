import math

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, jwt_required

from app.cache.login_attempts import block_seconds_left, register_failure, reset_failures
from app.cache.token_blocklist import add_to_blocklist
from app.extensions import db
from app.models.user import User
from app.utils.auth import get_current_user, login_required
from app.utils.errors import ApiError
from app.utils.user_validation import validate_password, validate_profile

auth_bp = Blueprint("auth", __name__)


def _validate_registration(data):
    """Licni podaci + lozinka. Vraca (ocisceni podaci, greske po poljima)."""
    clean, errors = validate_profile(data)
    password = str(data.get("password") or "")
    password_error = validate_password(password)
    if password_error:
        errors["password"] = password_error
    clean["password"] = password
    return clean, errors


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    clean, errors = _validate_registration(data)
    if errors:
        raise ApiError("Neispravni podaci.", 400, fields=errors)

    if User.query.filter_by(email=clean["email"]).first():
        raise ApiError(
            "Nalog sa ovim email-om već postoji.", 409,
            fields={"email": "Email je zauzet."},
        )

    password = clean.pop("password")
    user = User(**clean)  # uloga je uvek 'angler', bez obzira sta klijent posalje
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify(user.to_dict()), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    if not email or not password:
        raise ApiError("Email i lozinka su obavezni.", 400)

    seconds = block_seconds_left(email)
    if seconds:
        minutes = math.ceil(seconds / 60)
        raise ApiError(
            f"Previše neuspešnih pokušaja. Pokušaj ponovo za {minutes} min.", 429
        )

    user = User.query.filter_by(email=email).first()
    password_ok = (
        user is not None
        and len(password.encode("utf-8")) <= 72
        and user.check_password(password)
    )

    if not password_ok:
        left = register_failure(email)
        if left == 0:
            minutes = current_app.config["LOGIN_BLOCK_MINUTES"]
            raise ApiError(
                f"Previše neuspešnih pokušaja. Pristup je blokiran na {minutes} min.", 429
            )
        raise ApiError(f"Pogrešan email ili lozinka. Preostalo pokušaja: {left}.", 401)

    reset_failures(email)
    token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return jsonify({"access_token": token, "user": user.to_dict()})

@auth_bp.post("/logout")
@jwt_required()
def logout():
    claims = get_jwt()
    add_to_blocklist(claims["jti"], claims["exp"])
    return jsonify({"message": "Uspešno si se odjavila."})


@auth_bp.get("/me")
@login_required
def me():
    """Podaci o prijavljenom korisniku. Frontend ga zove kad se stranica osvezi."""
    return jsonify(get_current_user().to_dict())
