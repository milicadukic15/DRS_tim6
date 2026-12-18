from app.extensions import db
from app.models import FishSpecies

FISH_SPECIES = [
    "Šaran", "Som", "Smuđ", "Štuka", "Bucov", "Deverika", "Mrena", "Klen",
    "Crvenperka", "Bodorka", "Karaš", "Linjak", "Kečiga", "Amur", "Tolstolobik",
    "Grgeč", "Jez", "Skobalj", "Potočna pastrmka", "Kalifornijska pastrmka",
    "Lipljen", "Mladica", "Brancin", "Orada",
]


def seed_fish_species():
    """Dodaje vrste koje još ne postoje. Može da se pokrene više puta bez duplikata."""
    existing = {name for (name,) in db.session.query(FishSpecies.name).all()}
    added = 0
    for name in FISH_SPECIES:
        if name not in existing:
            db.session.add(FishSpecies(name=name))
            added += 1
    db.session.commit()
    return added