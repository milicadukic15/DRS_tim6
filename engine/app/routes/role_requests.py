"""Zahtevi za ulogu autora (B3 - Nina).

POST /api/role-requests      ribolovac salje zahtev (samo uloga angler, jedan na cekanju)
GET  /api/role-requests/me   moj poslednji zahtev i njegov status (ili null)

Odobravanje i odbijanje (admin) dodaje B4 u zaseban Blueprint.
"""
import logging

from flask import Blueprint, jsonify

from app.extensions import db
from app.models.role_request import RoleRequest
from app.services.socket_service import admins_room, emit_to
from app.utils.auth import get_current_user, login_required
from app.utils.errors import ApiError

logger = logging.getLogger(__name__)

role_requests_bp = Blueprint("role_requests", __name__)


@role_requests_bp.post("")
@login_required
def create_role_request():
    user = get_current_user()

    # Zakljucava red korisnika do kraja transakcije: dva istovremena klika na dugme
    # ne mogu oba da prodju proveru ispod i naprave dva zahteva na cekanju.
    db.session.refresh(user, with_for_update=True)

    if user.role == "author":
        raise ApiError("Već imaš ulogu autora.", 409)
    if user.role != "angler":
        raise ApiError("Samo ribolovac može da traži ulogu autora.", 403)

    pending = RoleRequest.query.filter_by(user_id=user.id, status="pending").first()
    if pending:
        raise ApiError("Već imaš zahtev koji čeka odluku administratora.", 409)

    role_request = RoleRequest(user_id=user.id, status="pending")
    db.session.add(role_request)
    db.session.commit()

    # Admin panel (B4) slusa ovaj dogadjaj. Greska pri slanju ne sme da obori zahtev.
    try:
        emit_to(admins_room(), "role_request_created", role_request.to_dict())
    except Exception:  # noqa: BLE001
        logger.exception("role_request_created nije poslat")

    return jsonify(role_request.to_dict()), 201


@role_requests_bp.get("/me")
@login_required
def my_role_request():
    latest = (
        RoleRequest.query.filter_by(user_id=get_current_user().id)
        .order_by(RoleRequest.created_at.desc(), RoleRequest.id.desc())
        .first()
    )
    return jsonify({"request": latest.to_dict() if latest else None})