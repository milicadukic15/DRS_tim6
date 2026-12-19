from app.extensions import db


class Comment(db.Model):
    """Komentar na lokaciju (A7 - Milica)."""

    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    location_id = db.Column(
        db.Integer, db.ForeignKey("location.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    user = db.relationship("User", lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "location_id": self.location_id,
            "title": self.title,
            "text": self.text,
            "image_url": self.image_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user": {
                "id": self.user.id,
                "first_name": self.user.first_name,
                "last_name": self.user.last_name,
                "profile_image_url": self.user.profile_image_url,
            },
        }