"""Admin panel (B4 - Nina). Sve rute samo za ulogu admin.

GET    /api/admin/users                          lista svih korisnika
DELETE /api/admin/users/<id>                     brisanje naloga
GET    /api/admin/role-requests                  zahtevi za ulogu (?status=pending|approved|rejected)
POST   /api/admin/role-requests/<id>/approve     odobravanje (korisnik postaje autor)
POST   /api/admin/role-requests/<id>/reject      odbijanje, obavezno {"reason": "..."}
"""
import logging
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models.role_request import ROLE_REQUEST_STATUSES, RoleRequest
from app.models.user import User
from app.services.mail_service import send_email
from app.services.socket_service import admins_room, emit_to, user_room
from app.utils.auth import admin_required, get_current_user
from app.utils.errors import ApiError

logger = logging.getLogger(__name__)

admin_bp = Blueprint("admin", __name__)

MAX_REASON_LENGTH = 1000


def _now():
    # MySQL u Dockeru radi u UTC, pa i ovde cuvamo UTC (bez vremenske zone)
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _notify(event, role_request, room):
    """Slanje WebSocket dogadjaja. Greska ne sme da obori zahtev."""
    try:
        emit_to(room, event, role_request.to_dict())
    except Exception:  # noqa: BLE001
        logger.exception("%s nije poslat", event)


def _load_pending_request(request_id):
    """Zakljucava red zahteva, da dva admina ne odluce istovremeno o istom zahtevu."""
    role_request = db.session.get(RoleRequest, request_id, with_for_update=True)
    if role_request is None:
        raise ApiError("Zahtev ne postoji.", 404)
    if role_request.status != "pending":
        raise ApiError("O ovom zahtevu je već odlučeno.", 409)
    return role_request


# ---------- korisnici ----------

@admin_bp.get("/users")
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc(), User.id.desc()).all()
    return jsonify({"users": [u.to_dict() for u in users]})


@admin_bp.delete("/users/<int:user_id>")
@admin_required
def delete_user(user_id):
    admin = get_current_user()
    if user_id == admin.id:
        raise ApiError("Ne možeš obrisati sopstveni nalog.", 400)

    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("Korisnik ne postoji.", 404)

    # Ocene, komentari, zahtevi itd. se brisu u bazi (ON DELETE CASCADE),
    # a lokacije korisnika ostaju sa author_id = NULL (ON DELETE SET NULL).
    db.session.delete(user)
    db.session.commit()
    return jsonify({"deleted": user_id})


# ---------- zahtevi za ulogu ----------

@admin_bp.get("/role-requests")
@admin_required
def list_role_requests():
    query = RoleRequest.query
    status = request.args.get("status")
    if status:
        if status not in ROLE_REQUEST_STATUSES:
            raise ApiError("Nepoznat status.", 400)
        query = query.filter_by(status=status)
    items = query.order_by(RoleRequest.created_at.desc(), RoleRequest.id.desc()).all()
    return jsonify({"requests": [r.to_dict() for r in items]})


@admin_bp.post("/role-requests/<int:request_id>/approve")
@admin_required
def approve_role_request(request_id):
    admin = get_current_user()
    role_request = _load_pending_request(request_id)

    user = role_request.user
    if user.role == "angler":
        user.role = "author"

    role_request.status = "approved"
    role_request.rejection_reason = None
    role_request.decided_by_id = admin.id
    role_request.decided_at = _now()
    db.session.commit()

    send_email(
        user.email,
        "Zahtev za ulogu autora je odobren",
        f"Zdravo {user.first_name},\n\n"
        "administrator je odobrio tvoj zahtev. Sada imaš ulogu autora "
        "i možeš da objavljuješ ribolovne lokacije.\n",
    )
    _notify("role_request_decided", role_request, user_room(user.id))
    _notify("role_request_updated", role_request, admins_room())
    return jsonify(role_request.to_dict())


@admin_bp.post("/role-requests/<int:request_id>/reject")
@admin_required
def reject_role_request(request_id):
    admin = get_current_user()
    data = request.get_json(silent=True) or {}
    reason = str(data.get("reason") or "").strip()
    if not reason:
        raise ApiError("Razlog odbijanja je obavezan.", 400, fields={"reason": "Obavezno polje."})
    if len(reason) > MAX_REASON_LENGTH:
        raise ApiError(
            "Razlog je predugačak.", 400,
            fields={"reason": f"Najviše {MAX_REASON_LENGTH} karaktera."},
        )

    role_request = _load_pending_request(request_id)
    role_request.status = "rejected"
    role_request.rejection_reason = reason
    role_request.decided_by_id = admin.id
    role_request.decided_at = _now()
    db.session.commit()

    user = role_request.user
    send_email(
        user.email,
        "Zahtev za ulogu autora je odbijen",
        f"Zdravo {user.first_name},\n\n"
        "administrator je odbio tvoj zahtev za ulogu autora.\n"
        f"Razlog: {reason}\n\n"
        "Možeš da pošalješ novi zahtev sa svog profila.\n",
    )
    _notify("role_request_decided", role_request, user_room(user.id))
    _notify("role_request_updated", role_request, admins_room())
    return jsonify(role_request.to_dict())