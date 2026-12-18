from app.extensions import db


class FishSpecies(db.Model):
    """Šifarnik vrsta ribe. Puni se samo seed skriptom, korisnik bira sa liste."""

    __tablename__ = "fish_species"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    def to_dict(self):
        return {"id": self.id, "name": self.name}

    def __repr__(self):
        return f"<FishSpecies {self.name}>"