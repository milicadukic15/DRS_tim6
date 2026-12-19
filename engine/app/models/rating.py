from app.extensions import db


class Rating(db.Model):
    """Ocena lokacije od 1 do 5. Korisnik ima jednu ocenu po lokaciji, nova menja staru."""

    __tablename__ = "rating"
    __table_args__ = (
        db.UniqueConstraint("user_id", "location_id", name="uq_rating_user_location"),
        db.CheckConstraint("value BETWEEN 1 AND 5", name="ck_rating_value"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    location_id = db.Column(
        db.Integer, db.ForeignKey("location.id", ondelete="CASCADE"), nullable=False, index=True
    )
    value = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    def __repr__(self):
        return f"<Rating user={self.user_id} location={self.location_id} value={self.value}>"