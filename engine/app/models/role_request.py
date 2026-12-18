from app.extensions import db

ROLE_REQUEST_STATUSES = ("pending", "approved", "rejected")


class RoleRequest(db.Model):
    """Zahtev ribolovca za ulogu autora (B3 - Nina). Odluku donosi admin (B4)."""

    __tablename__ = "role_request"

    id = db.Column(db.Integer, primary_key=True)

    # ko trazi ulogu; kad se nalog obrise, brisu se i njegovi zahtevi
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status = db.Column(
        db.Enum(*ROLE_REQUEST_STATUSES, name="role_request_status"),
        nullable=False,
        default="pending",
    )
    # obavezan kad je status 'rejected' (to proverava backend, ne baza)
    rejection_reason = db.Column(db.Text, nullable=True)

    # admin koji je odlucio; NULL dok je zahtev na cekanju ili ako je admin obrisan
    decided_by_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    decided_at = db.Column(db.DateTime, nullable=True)

    # Dve veze ka User tabeli, pa se mora naglasiti koja je koja
    user = db.relationship("User", foreign_keys=[user_id], lazy="joined")
    decided_by = db.relationship("User", foreign_keys=[decided_by_id], lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user": (
                {
                    "id": self.user.id,
                    "first_name": self.user.first_name,
                    "last_name": self.user.last_name,
                    "email": self.user.email,
                }
                if self.user
                else None
            ),
            "status": self.status,
            "rejection_reason": self.rejection_reason,
            "decided_by_id": self.decided_by_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "decided_at": self.decided_at.isoformat() if self.decided_at else None,
        }

    def __repr__(self):
        return f"<RoleRequest {self.id} user={self.user_id} {self.status}>"