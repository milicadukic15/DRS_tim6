from app.extensions import db

# Dozvoljene vrednosti za Enum kolone (koriste se i za validaciju u C2)
WATER_TYPES = ("river", "lake", "canal", "sea", "gravel_pit", "other")
SEASONS = ("spring", "summer", "autumn", "winter", "all_year")
TIMES_OF_DAY = ("morning", "day", "evening", "night", "any")
DIFFICULTIES = ("beginner", "intermediate", "advanced")


# Vezna tabela: ciljne ribe lokacije (jedna lokacija ima više vrsta)
location_fish = db.Table(
    "location_fish",
    db.Column(
        "location_id",
        db.Integer,
        db.ForeignKey("location.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "species_id",
        db.Integer,
        db.ForeignKey("fish_species.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
)


class Location(db.Model):
    __tablename__ = "location"

    id = db.Column(db.Integer, primary_key=True)

    # NULL kad je autor obrisan (lokacija ostaje)
    author_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    name = db.Column(db.String(120), nullable=False)
    latitude = db.Column(db.Numeric(9, 6), nullable=False)
    longitude = db.Column(db.Numeric(9, 6), nullable=False)

    water_type = db.Column(db.Enum(*WATER_TYPES, name="water_type"), nullable=False)
    season = db.Column(db.Enum(*SEASONS, name="season"), nullable=False)
    time_of_day = db.Column(db.Enum(*TIMES_OF_DAY, name="time_of_day"), nullable=False)
    trip_duration = db.Column(db.String(30), nullable=False)
    difficulty = db.Column(db.Enum(*DIFFICULTIES, name="difficulty"), nullable=False)
    recommended_anglers = db.Column(db.Integer, nullable=False)

    equipment = db.Column(db.Text, nullable=False)
    technique = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(255), nullable=True)

    night_fishing = db.Column(db.Boolean, nullable=False, default=False)
    is_free = db.Column(db.Boolean, nullable=False, default=False)
    kid_friendly = db.Column(db.Boolean, nullable=False, default=False)
    permit_required = db.Column(db.Boolean, nullable=False, default=False)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now(),
    )

    # Autor lokacije (None kad je autor obrisan)
    author = db.relationship("User", lazy="joined")

    # Ciljne ribe: location.species je lista FishSpecies objekata
    species = db.relationship(
        "FishSpecies",
        secondary=location_fish,
        lazy="selectin",
        passive_deletes=True,
    )

    def to_dict(self):
        return {
            "id": self.id,
            "author_id": self.author_id,
            "author": (
                {
                    "id": self.author.id,
                    "first_name": self.author.first_name,
                    "last_name": self.author.last_name,
                }
                if self.author
                else None
            ),
            "name": self.name,
            "latitude": float(self.latitude) if self.latitude is not None else None,
            "longitude": float(self.longitude) if self.longitude is not None else None,
            "water_type": self.water_type,
            "season": self.season,
            "time_of_day": self.time_of_day,
            "trip_duration": self.trip_duration,
            "difficulty": self.difficulty,
            "recommended_anglers": self.recommended_anglers,
            "equipment": self.equipment,
            "technique": self.technique,
            "image_url": self.image_url,
            "night_fishing": self.night_fishing,
            "is_free": self.is_free,
            "kid_friendly": self.kid_friendly,
            "permit_required": self.permit_required,
            "species": [s.to_dict() for s in self.species],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<Location {self.id} {self.name}>"