from app.extensions import db


class Favorite(db.Model):
    """Omiljena lokacija korisnika. Jedan red po korisniku i lokaciji."""

    __tablename__ = "favorite"
    __table_args__ = (
        db.UniqueConstraint("user_id", "location_id", name="uq_favorite_user_location"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    location_id = db.Column(
        db.Integer, db.ForeignKey("location.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    def __repr__(self):
        return f"<Favorite user={self.user_id} location={self.location_id}>"