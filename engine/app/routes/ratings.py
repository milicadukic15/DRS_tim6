"""Ocene i omiljene lokacije (C4 - Jovana). Isti prefiks kao lokacije: /api/locations

GET    /api/locations/favorites            moje omiljene lokacije (prijavljen korisnik)
GET    /api/locations/<id>/stats           prosecna ocena, broj ocena, broj omiljenih,
                                           i za prijavljenog: moja ocena i da li mi je omiljena
PUT    /api/locations/<id>/rating          {"value": 1-5} nova ocena ili izmena stare
POST   /api/locations/<id>/favorite        dodaj u omiljene
DELETE /api/locations/<id>/favorite        ukloni iz omiljenih
"""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models import Favorite, Location, Rating
from app.utils.auth import get_current_user, login_required
from app.utils.errors import ApiError

ratings_bp = Blueprint("ratings", __name__)


def rating_summaries(location_ids):
    """{location_id: {"avg_rating": 4.3, "ratings_count": 7}} za vise lokacija jednim upitom."""
    if not location_ids:
        return {}
    rows = (
        db.session.query(Rating.location_id, db.func.avg(Rating.value), db.func.count(Rating.id))
        .filter(Rating.location_id.in_(location_ids))
        .group_by(Rating.location_id)
        .all()
    )
    result = {loc_id: {"avg_rating": None, "ratings_count": 0} for loc_id in location_ids}
    for loc_id, avg, count in rows:
        result[loc_id] = {"avg_rating": round(float(avg), 2), "ratings_count": count}
    return result


def _get_location_or_404(location_id):
    location = db.session.get(Location, location_id)
    if location is None:
        raise ApiError("Lokacija ne postoji.", 404)
    return location


def _optional_user_id():
    """ID prijavljenog korisnika ako je poslat token, inace None (ruta je javna)."""
    verify_jwt_in_request(optional=True)
    identity = get_jwt_identity()
    return int(identity) if identity else None


def _stats(location_id, user_id=None):
    summary = rating_summaries([location_id])[location_id]
    stats = {
        **summary,
        "favorites_count": Favorite.query.filter_by(location_id=location_id).count(),
        "my_rating": None,
        "is_favorite": False,
    }
    if user_id:
        mine = Rating.query.filter_by(location_id=location_id, user_id=user_id).first()
        stats["my_rating"] = mine.value if mine else None
        stats["is_favorite"] = (
            Favorite.query.filter_by(location_id=location_id, user_id=user_id).first() is not None
        )
    return stats


@ratings_bp.get("/favorites")
@login_required
def my_favorites():
    user = get_current_user()
    locations = (
        Location.query.join(Favorite, Favorite.location_id == Location.id)
        .filter(Favorite.user_id == user.id)
        .order_by(Favorite.created_at.desc(), Favorite.id.desc())
        .all()
    )
    summaries = rating_summaries([loc.id for loc in locations])
    return jsonify([{**loc.to_dict(), **summaries[loc.id]} for loc in locations])


@ratings_bp.get("/<int:location_id>/stats")
def location_stats(location_id):
    _get_location_or_404(location_id)
    return jsonify(_stats(location_id, _optional_user_id()))


@ratings_bp.put("/<int:location_id>/rating")
@login_required
def rate_location(location_id):
    location = _get_location_or_404(location_id)
    user = get_current_user()
    if location.author_id == user.id:
        raise ApiError("Ne možeš da oceniš svoju lokaciju.", 403)

    value = (request.get_json(silent=True) or {}).get("value")
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
        raise ApiError("Neispravni podaci.", 400, fields={"value": "Ocena mora biti ceo broj od 1 do 5."})

    rating = Rating.query.filter_by(location_id=location_id, user_id=user.id).first()
    if rating:
        rating.value = value  # nova ocena menja staru
    else:
        db.session.add(Rating(location_id=location_id, user_id=user.id, value=value))
    db.session.commit()
    return jsonify(_stats(location_id, user.id))


@ratings_bp.post("/<int:location_id>/favorite")
@login_required
def add_favorite(location_id):
    _get_location_or_404(location_id)
    user = get_current_user()
    if not Favorite.query.filter_by(location_id=location_id, user_id=user.id).first():
        db.session.add(Favorite(location_id=location_id, user_id=user.id))
        db.session.commit()
    return jsonify(_stats(location_id, user.id))


@ratings_bp.delete("/<int:location_id>/favorite")
@login_required
def remove_favorite(location_id):
    _get_location_or_404(location_id)
    user = get_current_user()
    Favorite.query.filter_by(location_id=location_id, user_id=user.id).delete()
    db.session.commit()
    return jsonify(_stats(location_id, user.id))