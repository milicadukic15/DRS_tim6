"""Puni šifarnik vrsta ribe.  Pokretanje:  py -3.12 -m pipenv run python seed_fish.py"""
from app import create_app
from app.seeds.fish_species import seed_fish_species

app = create_app()

with app.app_context():
    added = seed_fish_species()
    print(f"Dodato vrsta ribe: {added}")