"""Komentari na lokacije (A7 - Milica).

GET    /api/locations/<id>/comments   lista komentara lokacije, najnoviji prvi (javno)
POST   /api/locations/<id>/comments   nov komentar (prijavljen korisnik; multipart/form-data:
                                      title, text, opciono image)
DELETE /api/comments/<id>             brisanje (autor komentara ili admin)
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import Comment, Location
from app.services.image_service import delete_image, save_image
from app.services.mail_service import send_email
from app.utils.auth import get_current_user, login_required
from app.utils.errors import ApiError

comments_bp = Blueprint("comments", __name__)

TITLE_MAX = 100
TEXT_MAX = 2000


def _get_location_or_404(location_id):
    location = db.session.get(Location, location_id)
    if location is None:
        raise ApiError("Lokacija ne postoji.", 404)
    return location


def _validate_comment(form):
    errors = {}
    title = str(form.get("title") or "").strip()
    text = str(form.get("text") or "").strip()

    if not title:
        errors["title"] = "Naslov je obavezan."
    elif len(title) > TITLE_MAX:
        errors["title"] = f"Naslov može imati najviše {TITLE_MAX} karaktera."

    if not text:
        errors["text"] = "Tekst komentara je obavezan."
    elif len(text) > TEXT_MAX:
        errors["text"] = f"Komentar može imati najviše {TEXT_MAX} karaktera."

    return title, text, errors


def _notify_author(location, comment, commenter):
    """Mejl autoru lokacije (ne kad autor komentarise svoju lokaciju ili je autor obrisan)."""
    author = location.author
    if author is None or author.id == commenter.id:
        return
    send_email(
        author.email,
        f"Nov komentar na lokaciju „{location.name}”",
        (
            f"Zdravo {author.first_name},\n\n"
            f"{commenter.first_name} {commenter.last_name} je ostavio/la komentar "
            f"na tvoju lokaciju „{location.name}”.\n\n"
            f"{comment.title}\n"
            f"{comment.text}\n"
        ),
    )


@comments_bp.get("/locations/<int:location_id>/comments")
def list_comments(location_id):
    _get_location_or_404(location_id)
    comments = (
        Comment.query.filter_by(location_id=location_id)
        .order_by(Comment.created_at.desc(), Comment.id.desc())
        .all()
    )
    return jsonify([c.to_dict() for c in comments])


@comments_bp.post("/locations/<int:location_id>/comments")
@login_required
def create_comment(location_id):
    location = _get_location_or_404(location_id)
    user = get_current_user()

    title, text, errors = _validate_comment(request.form)
    if errors:
        raise ApiError("Neispravni podaci.", 400, fields=errors)

    image = request.files.get("image")
    image_url = save_image(image, folder="comments") if image and image.filename else None

    comment = Comment(user_id=user.id, location_id=location.id, title=title, text=text, image_url=image_url)
    db.session.add(comment)
    db.session.commit()

    _notify_author(location, comment, user)
    return jsonify(comment.to_dict()), 201


@comments_bp.delete("/comments/<int:comment_id>")
@login_required
def delete_comment(comment_id):
    comment = db.session.get(Comment, comment_id)
    if comment is None:
        raise ApiError("Komentar ne postoji.", 404)

    user = get_current_user()
    if comment.user_id != user.id and user.role != "admin":
        raise ApiError("Možeš da obrišeš samo svoj komentar.", 403)

    image_url = comment.image_url
    db.session.delete(comment)
    db.session.commit()
    delete_image(image_url)
    return jsonify({"message": "Komentar je obrisan."})