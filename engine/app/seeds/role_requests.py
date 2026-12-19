"""Test zahtevi za ulogu autora (B3 - Nina).

Tri ribolovca imaju zahtev na cekanju, pa admin panel (B4) ima sta da prikaze.
"""
from app.extensions import db
from app.models.role_request import RoleRequest
from app.models.user import User

REQUESTERS = ["ribolovac1@drs.com", "ribolovac2@drs.com", "ribolovac3@drs.com"]


def seed_role_requests():
    """Dodaje zahtev samo onima koji jos nemaju nijedan. Moze da se pokrene vise puta."""
    added = 0
    for email in REQUESTERS:
        user = User.query.filter_by(email=email).first()
        if user is None or user.role != "angler":
            continue
        if RoleRequest.query.filter_by(user_id=user.id).first():
            continue
        db.session.add(RoleRequest(user_id=user.id, status="pending"))
        added += 1
    db.session.commit()
    return added