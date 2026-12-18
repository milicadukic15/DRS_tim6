import re
from datetime import date

from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.user import GENDERS, User
from app.utils.errors import ApiError

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# polje: (naziv za poruku, najveca duzina)
TEXT_FIELDS = {
    "first_name": ("Ime", 50),
    "last_name": ("Prezime", 50),
    "country": ("Država", 60),
    "street": ("Ulica", 100),
    "street_number": ("Broj", 10),
}


def _validate_registration(data):
    """Vraca (ocisceni podaci, greske po poljima)."""
    errors = {}
    clean = {}

    for field, (label, max_len) in TEXT_FIELDS.items():
        value = str(data.get(field) or "").strip()
        if not value:
            errors[field] = f"{label} je obavezno polje."
        elif len(value) > max_len:
            errors[field] = f"{label} može imati najviše {max_len} karaktera."
        clean[field] = value

    email = str(data.get("email") or "").strip().lower()
    if not email:
        errors["email"] = "Email je obavezno polje."
    elif len(email) > 120 or not EMAIL_RE.match(email):
        errors["email"] = "Email nije ispravan."
    clean["email"] = email

    password = str(data.get("password") or "")
    if len(password) < 8:
        errors["password"] = "Lozinka mora imati najmanje 8 karaktera."
    elif len(password.encode("utf-8")) > 72:
        errors["password"] = "Lozinka je predugačka."
    clean["password"] = password

    try:
        dob = date.fromisoformat(str(data.get("date_of_birth") or ""))
        if dob >= date.today() or dob.year < 1900:
            errors["date_of_birth"] = "Datum rođenja nije ispravan."
        clean["date_of_birth"] = dob
    except ValueError:
        errors["date_of_birth"] = "Datum rođenja je obavezan (format GGGG-MM-DD)."

    gender = data.get("gender")
    if gender not in GENDERS:
        errors["gender"] = "Pol mora biti 'male' ili 'female'."
    clean["gender"] = gender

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