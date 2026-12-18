"""Zastita ruta.

Upotreba u rutama:
    from app.utils.auth import login_required, role_required, admin_required, get_current_user

    @locations_bp.post("")
    @role_required("author")
    def create_location():
        user = get_current_user()
        ...

    @admin_bp.get("/users")
    @admin_required
    def list_users(): ...
"""
from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models.user import User
from app.utils.errors import ApiError


def _load_current_user():
    """Proverava token i ucitava korisnika iz baze (uloga je uvek aktuelna)."""
    verify_jwt_in_request()
    user = db.session.get(User, int(get_jwt_identity()))
    if user is None:
        raise ApiError("Korisnik više ne postoji.", 401)
    g.current_user = user
    return user


def login_required(fn):
    """Bilo koji prijavljeni korisnik."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        _load_current_user()
        return fn(*args, **kwargs)
    return wrapper


def role_required(*roles):
    """Samo navedene uloge, npr. @role_required("author") ili @role_required("author", "admin")."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = _load_current_user()
            if user.role not in roles:
                raise ApiError("Nemaš dozvolu za ovu akciju.", 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def admin_required(fn):
    return role_required("admin")(fn)


def get_current_user():
    """Prijavljeni korisnik (radi samo u rutama sa nekim od dekoratora iznad)."""
    return g.current_user