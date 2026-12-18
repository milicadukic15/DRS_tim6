"""Zajednicka seed komanda (A4). Pokretanje iz engine/ foldera:

    py -3.12 -m pipenv run python seed.py

Svaka celina dodaje svoj korak u STEPS, redom kojim tabele zavise jedna od druge.
Svaki korak mora moci da se pokrene vise puta bez pravljenja duplikata.
"""
from app import create_app
from app.seeds.users import DEFAULT_PASSWORD, seed_users
from app.seeds.role_requests import seed_role_requests

STEPS = [
    ("Korisnici", seed_users),                      # A4 - Milica
    # ("Vrste riba", seed_fish_species),            # C1 - Jovana
    # ("Lokacije", seed_locations),                 # C2 - Jovana
    ("Zahtevi za ulogu autora", seed_role_requests),  # B3 - Nina
]

app = create_app()

with app.app_context():
    for label, step in STEPS:
        added = step()
        print(f"{label}: dodato {added}")
    print(f"Gotovo. Lozinka za sve test naloge: {DEFAULT_PASSWORD}")