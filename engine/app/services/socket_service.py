"""WebSocket infrastruktura (B1 - Nina).

Sobe (rooms):
  user_<id>      - svaki prijavljeni korisnik (licna obavestenja)
  admins         - samo korisnici sa ulogom admin (zahtevi za ulogu u realnom vremenu)
  location_<id>  - korisnik se pridruzuje sa dogadjajem "join_location" (obavestenja o ulovu)

Ostali koriste samo:  emit_to(room, event, data)
  npr.  emit_to(admins_room(), "role_request_created", {...})
        emit_to(location_room(5), "new_catch", {...})

Klijent salje JWT pri konekciji:  io(url, { auth: { token } })
Dok A2 (prijava) nije spojen, SOCKETIO_REQUIRE_AUTH=0 i konekcija bez tokena je dozvoljena
(bez soba korisnika). Cim A2 bude spojen, u .env se postavlja SOCKETIO_REQUIRE_AUTH=1.
"""
from flask import current_app, request
from flask_jwt_extended import decode_token
from flask_socketio import emit, join_room, leave_room, rooms

from app.extensions import socketio

ADMIN_ROLE = "admin"


def user_room(user_id):
    return f"user_{user_id}"


def admins_room():
    return "admins"


def location_room(location_id):
    return f"location_{location_id}"


def emit_to(room, event, data):
    """Salje dogadjaj svima u sobi. Moze se pozvati iz bilo koje rute ili servisa."""
    socketio.emit(event, data, to=room)


def _parse_location_id(data):
    value = data.get("location_id") if isinstance(data, dict) else data
    if isinstance(value, bool):
        return None
    try:
        location_id = int(value)
    except (TypeError, ValueError):
        return None
    return location_id if location_id > 0 else None


@socketio.on("connect")
def handle_connect(auth):
    token = auth.get("token") if isinstance(auth, dict) else None
    user_id, role = None, None

    if token:
        try:
            claims = decode_token(token)
        except Exception:  # istekao, pogresan potpis, los format...
            return False
        if claims.get("type") != "access":
            return False
        user_id, role = claims["sub"], claims.get("role")
        # TODO (kad A2 bude spojen): odbiti token cija je jti na crnoj listi u Redis-u
    elif current_app.config["SOCKETIO_REQUIRE_AUTH"]:
        return False

    if user_id is not None:
        join_room(user_room(user_id))
        if role == ADMIN_ROLE:
            join_room(admins_room())

    emit("connected", {
        "authenticated": user_id is not None,
        "user_id": user_id,
        "rooms": sorted(r for r in rooms() if r != request.sid),
    })


@socketio.on("join_location")
def handle_join_location(data):
    location_id = _parse_location_id(data)
    if location_id is None:
        return {"ok": False, "error": "Neispravan location_id"}
    join_room(location_room(location_id))
    emit_to(location_room(location_id), "location_joined", {"location_id": location_id})
    return {"ok": True}


@socketio.on("leave_location")
def handle_leave_location(data):
    location_id = _parse_location_id(data)
    if location_id is None:
        return {"ok": False, "error": "Neispravan location_id"}
    leave_room(location_room(location_id))
    return {"ok": True}