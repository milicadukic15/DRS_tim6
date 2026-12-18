"""Test nalozi (A4 - Milica). Lozinka za sve: lozinka123"""
from datetime import date

from app.extensions import db
from app.models.user import User

DEFAULT_PASSWORD = "lozinka123"

TEST_USERS = [
    # email, ime, prezime, uloga, pol, datum rodjenja, ulica, broj
    ("admin@drs.com", "Admin", "Adminović", "admin", "female", date(1990, 1, 15), "Bulevar oslobođenja", "1"),
    ("autor1@drs.com", "Marko", "Petrović", "author", "male", date(1985, 6, 3), "Zmaj Jovina", "12"),
    ("autor2@drs.com", "Jelena", "Jovanović", "author", "female", date(1992, 9, 21), "Dunavska", "7a"),
    ("ribolovac1@drs.com", "Petar", "Nikolić", "angler", "male", date(1998, 3, 11), "Futoška", "45"),
    ("ribolovac2@drs.com", "Ana", "Ilić", "angler", "female", date(2001, 11, 2), "Bulevar cara Lazara", "88"),
    ("ribolovac3@drs.com", "Stefan", "Marković", "angler", "male", date(1995, 7, 30), "Kisačka", "3"),
]


def seed_users():
    """Dodaje naloge koji jos ne postoje. Moze da se pokrene vise puta bez duplikata."""
    existing = {email for (email,) in db.session.query(User.email).all()}
    added = 0
    for email, first, last, role, gender, dob, street, number in TEST_USERS:
        if email in existing:
            continue
        user = User(
            email=email, first_name=first, last_name=last, role=role,
            gender=gender, date_of_birth=dob, country="Srbija",
            street=street, street_number=number,
        )
        user.set_password(DEFAULT_PASSWORD)
        db.session.add(user)
        added += 1
    db.session.commit()
    return added