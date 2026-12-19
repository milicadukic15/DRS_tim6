"""Ribolovne lokacije (C2 - Jovana).

GET    /api/locations              lista sa pretragom, filterima i stranicama (javno)
GET    /api/locations/species      sifarnik vrsta ribe za formu (javno)
GET    /api/locations/<id>         detalji lokacije (javno)
POST   /api/locations              nova lokacija (samo uloga author)
PUT    /api/locations/<id>         izmena (samo autor te lokacije)
DELETE /api/locations/<id>         brisanje (samo autor te lokacije)
POST   /api/locations/<id>/image   slika lokacije, fajl u polju "image" (samo autor te lokacije)
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import FishSpecies, Location, location_fish
from app.models.location import DIFFICULTIES, SEASONS, TIMES_OF_DAY, WATER_TYPES
from app.routes.ratings import rating_summaries
from app.services.image_service import delete_image, save_image
from app.utils.auth import get_current_user, login_required, role_required
from app.utils.errors import ApiError

locations_bp = Blueprint("locations", __name__)

# polje: (naziv za poruku, najveca duzina)
TEXT_FIELDS = {
    "name": ("Naziv", 120),
    "trip_duration": ("Trajanje izleta", 30),
    "equipment": ("Oprema i mamci", 5000),
    "technique": ("Tehnika ribolova", 5000),
}

# polje: (naziv za poruku, dozvoljene vrednosti)
CHOICE_FIELDS = {
    "water_type": ("Tip vode", WATER_TYPES),
    "season": ("Sezona", SEASONS),
    "time_of_day": ("Doba dana", TIMES_OF_DAY),
    "difficulty": ("Težina", DIFFICULTIES),
}

FLAG_FIELDS = ("night_fishing", "is_free", "kid_friendly", "permit_required")

MAX_PER_PAGE = 50


# ---------- validacija ----------

def _parse_number(value):
    """Broj iz JSON-a ili teksta; True/False se ne prihvataju kao broj."""
    if isinstance(value, bool) or value is None or value == "":
        raise ValueError
    return float(value)


def _validate_location(data):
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

    for field, low, high, label in (
        ("latitude", -90, 90, "Geografska širina"),
        ("longitude", -180, 180, "Geografska dužina"),
    ):
        try:
            number = _parse_number(data.get(field))
            if not low <= number <= high:
                errors[field] = f"{label} mora biti između {low} i {high}."
            clean[field] = round(number, 6)
        except (TypeError, ValueError):
            errors[field] = f"{label} je obavezna i mora biti broj."

    for field, (label, allowed) in CHOICE_FIELDS.items():
        value = data.get(field)
        if value not in allowed:
            errors[field] = f"{label} nije ispravno izabrana."
        clean[field] = value

    anglers = data.get("recommended_anglers")
    if isinstance(anglers, bool) or not str(anglers or "").strip().isdigit():
        errors["recommended_anglers"] = "Preporučeni broj ribolovaca mora biti ceo broj."
    else:
        anglers = int(anglers)
        if not 1 <= anglers <= 100:
            errors["recommended_anglers"] = "Preporučeni broj ribolovaca mora biti od 1 do 100."
        clean["recommended_anglers"] = anglers

    # Slika se ne salje ovde nego posebno: POST /api/locations/<id>/image

    for field in FLAG_FIELDS:
        value = data.get(field, False)
        if not isinstance(value, bool):
            errors[field] = "Vrednost mora biti true ili false."
        clean[field] = bool(value)

    species_ids = data.get("species_ids")
    if (
        not isinstance(species_ids, list)
        or not species_ids
        or not all(isinstance(i, int) and not isinstance(i, bool) for i in species_ids)
    ):
        errors["species_ids"] = "Izaberi bar jednu ciljnu ribu."
        clean["species"] = []
    else:
        ids = set(species_ids)
        species = FishSpecies.query.filter(FishSpecies.id.in_(ids)).all()
        if len(species) != len(ids):
            errors["species_ids"] = "Neka od izabranih vrsta ribe ne postoji."
        clean["species"] = species

    return clean, errors


def _get_location_or_404(location_id):
    location = db.session.get(Location, location_id)
    if location is None:
        raise ApiError("Lokacija ne postoji.", 404)
    return location


def _check_owner(location):
    """Lokaciju menja i brise samo korisnik koji ju je objavio."""
    if location.author_id != get_current_user().id:
        raise ApiError("Samo autor lokacije može da je menja ili briše.", 403)


def _parse_flag_filter(name):
    """?night_fishing=true -> True, false -> False, nema -> None"""
    value = request.args.get(name)
    if value is None or value == "":
        return None
    if value.lower() in ("true", "1"):
        return True
    if value.lower() in ("false", "0"):
        return False
    raise ApiError(f"Filter {name} mora biti true ili false.", 400)


def _parse_int_arg(name, default=None):
    value = request.args.get(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        raise ApiError(f"Parametar {name} mora biti ceo broj.", 400)


# ---------- rute ----------

@locations_bp.get("/species")
def list_species():
    species = FishSpecies.query.order_by(FishSpecies.name).all()
    return jsonify([s.to_dict() for s in species])


@locations_bp.get("")
def list_locations():
    """Primer: /api/locations?q=dunav&water_type=river&species_id=1&is_free=true&page=1"""
    query = Location.query

    q = request.args.get("q", "").strip()
    if q:
        query = query.filter(Location.name.ilike(f"%{q}%"))

    for field, (label, allowed) in CHOICE_FIELDS.items():
        value = request.args.get(field)
        if value:
            if value not in allowed:
                raise ApiError(f"Filter {field} nije ispravan.", 400)
            query = query.filter(getattr(Location, field) == value)

    for field in FLAG_FIELDS:
        value = _parse_flag_filter(field)
        if value is not None:
            query = query.filter(getattr(Location, field) == value)

    species_id = _parse_int_arg("species_id")
    if species_id is not None:
        query = query.join(location_fish).filter(location_fish.c.species_id == species_id)

    author_id = _parse_int_arg("author_id")
    if author_id is not None:
        query = query.filter(Location.author_id == author_id)

    sort = request.args.get("sort", "newest")
    if sort == "name":
        query = query.order_by(Location.name.asc())
    elif sort == "oldest":
        query = query.order_by(Location.created_at.asc(), Location.id.asc())
    else:
        query = query.order_by(Location.created_at.desc(), Location.id.desc())

    page = max(_parse_int_arg("page", 1), 1)
    per_page = min(max(_parse_int_arg("per_page", 12), 1), MAX_PER_PAGE)
    result = query.paginate(page=page, per_page=per_page, error_out=False)

    summaries = rating_summaries([loc.id for loc in result.items])
    return jsonify({
        "items": [{**loc.to_dict(), **summaries[loc.id]} for loc in result.items],
        "total": result.total,
        "page": result.page,
        "pages": result.pages,
        "per_page": per_page,
    })


@locations_bp.get("/<int:location_id>")
def get_location(location_id):
    location = _get_location_or_404(location_id)
    return jsonify({**location.to_dict(), **rating_summaries([location.id])[location.id]})


@locations_bp.post("")
@role_required("author")
def create_location():
    data = request.get_json(silent=True) or {}
    clean, errors = _validate_location(data)
    if errors:
        raise ApiError("Neispravni podaci.", 400, fields=errors)

    location = Location(author_id=get_current_user().id, **clean)
    db.session.add(location)
    db.session.commit()
    return jsonify(location.to_dict()), 201


@locations_bp.put("/<int:location_id>")
@login_required
def update_location(location_id):
    location = _get_location_or_404(location_id)
    _check_owner(location)

    data = request.get_json(silent=True) or {}
    clean, errors = _validate_location(data)
    if errors:
        raise ApiError("Neispravni podaci.", 400, fields=errors)

    for field, value in clean.items():
        setattr(location, field, value)
    db.session.commit()
    return jsonify(location.to_dict())


@locations_bp.delete("/<int:location_id>")
@login_required
def delete_location(location_id):
    location = _get_location_or_404(location_id)
    _check_owner(location)

    image_url = location.image_url
    db.session.delete(location)
    db.session.commit()
    delete_image(image_url)
    return jsonify({"message": "Lokacija je obrisana."})


@locations_bp.post("/<int:location_id>/image")
@login_required
def upload_location_image(location_id):
    """Postavlja ili menja sliku lokacije. Fajl se salje kao multipart polje 'image'."""
    location = _get_location_or_404(location_id)
    _check_owner(location)

    new_url = save_image(request.files.get("image"), folder="locations")
    old_url = location.image_url
    location.image_url = new_url
    db.session.commit()
    delete_image(old_url)
    return jsonify({**location.to_dict(), **rating_summaries([location.id])[location.id]})