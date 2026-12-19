"""Test lokacije sa ciljnim ribama, ocenama i omiljenima (C - Jovana).

Zavisi od koraka "Korisnici" (A4) i "Vrste riba" (C1), pa ide posle njih u seed.py.
Slike su linkovi ka picsum.photos; autor ih u aplikaciji moze zameniti pravom slikom (Izmeni).
"""
from app.extensions import db
from app.models import Favorite, FishSpecies, Location, Rating, User

LOCATIONS = [
    {
        "author": "autor1@drs.com",
        "name": "Dunav kod Banatske Palanke",
        "latitude": 44.82, "longitude": 21.33,
        "water_type": "river", "season": "all_year", "time_of_day": "morning",
        "trip_duration": "4–6 h", "difficulty": "beginner", "recommended_anglers": 2,
        "equipment": "Feeder štap 3,6 m, mašinica 4000\nGlavni najlon 0,25 mm, predvez 0,18 mm\n"
                     "Udica br. 10–12\nHrana za šarana, kuvani kukuruz, crvi",
        "technique": "1. Pronaći mirniji deo obale, dalje od glavne struje.\n"
                     "2. Napuniti feeder hranilicu i zabaciti 20–30 m od obale, uvek na isto mesto.\n"
                     "3. Prvih pola sata zabacivati na 5 minuta da se riba primami.\n"
                     "4. Kada vrh štapa zatrese, sačekati sekundu pa kontrirati.",
        "night_fishing": True, "is_free": True, "kid_friendly": True, "permit_required": True,
        "species": ["Šaran", "Som", "Deverika"],
    },
    {
        "author": "autor1@drs.com",
        "name": "Palićko jezero",
        "latitude": 46.10, "longitude": 19.76,
        "water_type": "lake", "season": "autumn", "time_of_day": "morning",
        "trip_duration": "3–4 h", "difficulty": "intermediate", "recommended_anglers": 1,
        "equipment": "Spinning štap 2,4 m, akcija 10–30 g\nVaralice i silikonci 7–10 cm\n"
                     "Čelični predvez za štuku",
        "technique": "1. Bacati varalicu uz trsku i rubove vegetacije.\n"
                     "2. Voditi je polako, uz povremene trzaje vrhom štapa.\n"
                     "3. Najbolje rano ujutru i pri oblačnom vremenu.",
        "night_fishing": False, "is_free": False, "kid_friendly": True, "permit_required": True,
        "species": ["Smuđ", "Štuka", "Grgeč"],
    },
    {
        "author": "autor1@drs.com",
        "name": "Kanal DTD kod Bečeja",
        "latitude": 45.62, "longitude": 20.04,
        "water_type": "canal", "season": "summer", "time_of_day": "evening",
        "trip_duration": "2–3 h", "difficulty": "beginner", "recommended_anglers": 3,
        "equipment": "Štap sa plovkom 4–5 m\nPlovak 2–4 g, najlon 0,16 mm, udica br. 14\nCrvi i kukuruz",
        "technique": "1. Pecati blizu dna uz obalu.\n"
                     "2. Redovno prihranjivati malim količinama hrane.\n"
                     "3. Kontrirati čim plovak potone.",
        "night_fishing": False, "is_free": True, "kid_friendly": True, "permit_required": True,
        "species": ["Šaran", "Deverika", "Crvenperka", "Karaš"],
    },
    {
        "author": "autor2@drs.com",
        "name": "Rzav kod Arilja",
        "latitude": 43.75, "longitude": 20.10,
        "water_type": "river", "season": "spring", "time_of_day": "morning",
        "trip_duration": "5–7 h", "difficulty": "advanced", "recommended_anglers": 2,
        "equipment": "Lagani spinning štap 1,8–2,1 m, akcija do 10 g\nMašinica 1000–2000\n"
                     "Najlon 0,16–0,18 mm\nMali vobleri 3–5 cm, rotirajuće blinkerice br. 1–2\n"
                     "Gumene čizme ili vejderice",
        "technique": "1. Prilaziti vodi tiho i nisko, pastrmka je veoma oprezna.\n"
                     "2. Kretati se uzvodno i zabacivati iza kamenja i u virove.\n"
                     "3. Varalicu voditi nizvodno, malo brže od toka vode.\n"
                     "4. Poštovati lovostaj i najmanju meru, sitnu ribu vratiti u vodu.",
        "night_fishing": False, "is_free": False, "kid_friendly": False, "permit_required": True,
        "species": ["Potočna pastrmka", "Lipljen", "Klen"],
    },
    {
        "author": "autor2@drs.com",
        "name": "Šljunčara Peskara kod Kovina",
        "latitude": 44.75, "longitude": 20.97,
        "water_type": "gravel_pit", "season": "summer", "time_of_day": "night",
        "trip_duration": "cela noć", "difficulty": "intermediate", "recommended_anglers": 2,
        "equipment": "Šaranski štapovi 3,6 m (3 lbs)\nSignalizatori i swinger\n"
                     "Boile 20 mm, PVA kesice",
        "technique": "1. Markerom pronaći ivicu dubine ili čisto dno.\n"
                     "2. Zabaciti montaže sa boilama i prihraniti kobrom.\n"
                     "3. Čekati udarac na signalizatoru i kontrirati odmah.",
        "night_fishing": True, "is_free": False, "kid_friendly": False, "permit_required": True,
        "species": ["Šaran", "Amur", "Som"],
    },
    {
        "author": "autor2@drs.com",
        "name": "Jadransko more – Budva",
        "latitude": 42.28, "longitude": 18.84,
        "water_type": "sea", "season": "autumn", "time_of_day": "evening",
        "trip_duration": "3 h", "difficulty": "intermediate", "recommended_anglers": 2,
        "equipment": "Morski spinning štap 2,7 m\nPleteni najlon 0,12 mm, fluorokarbon predvez\n"
                     "Varalice za brancina, kozice za oradu",
        "technique": "1. Pecati sa stena u sumrak, kada brancin prilazi obali.\n"
                     "2. Za oradu koristiti kozice na dnu uz lagano prihranjivanje.\n"
                     "3. Paziti na talase i klizave stene.",
        "night_fishing": True, "is_free": True, "kid_friendly": False, "permit_required": True,
        "species": ["Brancin", "Orada"],
    },
]

# (email ribolovca, naziv lokacije, ocena)
RATINGS = [
    ("ribolovac1@drs.com", "Dunav kod Banatske Palanke", 5),
    ("ribolovac2@drs.com", "Dunav kod Banatske Palanke", 4),
    ("ribolovac3@drs.com", "Dunav kod Banatske Palanke", 5),
    ("ribolovac1@drs.com", "Palićko jezero", 4),
    ("ribolovac2@drs.com", "Palićko jezero", 3),
    ("ribolovac1@drs.com", "Rzav kod Arilja", 5),
    ("ribolovac3@drs.com", "Rzav kod Arilja", 4),
    ("ribolovac2@drs.com", "Šljunčara Peskara kod Kovina", 4),
    ("ribolovac3@drs.com", "Kanal DTD kod Bečeja", 3),
    ("autor2@drs.com", "Palićko jezero", 5),
    ("autor1@drs.com", "Jadransko more – Budva", 4),
]

# (email korisnika, naziv lokacije)
FAVORITES = [
    ("ribolovac1@drs.com", "Dunav kod Banatske Palanke"),
    ("ribolovac1@drs.com", "Rzav kod Arilja"),
    ("ribolovac2@drs.com", "Palićko jezero"),
    ("ribolovac3@drs.com", "Dunav kod Banatske Palanke"),
    ("ribolovac3@drs.com", "Jadransko more – Budva"),
]


def seed_locations():
    """Dodaje lokacije, ocene i omiljene koji jos ne postoje. Moze da se pokrene vise puta."""
    users = {u.email: u for u in User.query.all()}
    species = {s.name: s for s in FishSpecies.query.all()}
    locations = {loc.name: loc for loc in Location.query.all()}
    added = 0

    for data in LOCATIONS:
        data = dict(data)
        author = users.get(data.pop("author"))
        names = data.pop("species")
        if data["name"] in locations or author is None:
            continue
        loc = Location(
            author_id=author.id,
            image_url=f"https://picsum.photos/seed/drs-lokacija-{len(locations) + 1}/800/400",
            species=[species[n] for n in names if n in species],
            **data,
        )
        db.session.add(loc)
        locations[loc.name] = loc
        added += 1
    db.session.flush()

    for email, name, value in RATINGS:
        user, loc = users.get(email), locations.get(name)
        if user and loc and loc.author_id != user.id and not Rating.query.filter_by(
            user_id=user.id, location_id=loc.id
        ).first():
            db.session.add(Rating(user_id=user.id, location_id=loc.id, value=value))

    for email, name in FAVORITES:
        user, loc = users.get(email), locations.get(name)
        if user and loc and not Favorite.query.filter_by(user_id=user.id, location_id=loc.id).first():
            db.session.add(Favorite(user_id=user.id, location_id=loc.id))

    db.session.commit()
    return added