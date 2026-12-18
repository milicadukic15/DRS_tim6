"""Validacija korisnickih podataka. Koriste je registracija (A1) i izmena profila (A6)."""
import re
from datetime import date

from app.models.user import GENDERS

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# polje: (naziv za poruku, najveca duzina)
TEXT_FIELDS = {
    "first_name": ("Ime", 50),
    "last_name": ("Prezime", 50),
    "country": ("Država", 60),
    "street": ("Ulica", 100),
    "street_number": ("Broj", 10),
}


def validate_profile(data):
    """Licni podaci (sve osim lozinke). Vraca (ocisceni podaci, greske po poljima)."""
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


def validate_password(password):
    """Vraca poruku o gresci ili None ako je lozinka u redu."""
    if len(password) < 8:
        return "Lozinka mora imati najmanje 8 karaktera."
    if len(password.encode("utf-8")) > 72:
        return "Lozinka je predugačka."
    return None