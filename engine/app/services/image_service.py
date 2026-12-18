"""Zajednicki servis za slike (A5 - Milica). Slike se cuvaju lokalno u engine/uploads/.

Upotreba u bilo kojoj ruti:
    from app.services.image_service import save_image, delete_image

    file = request.files.get("image")
    location.image_url = save_image(file, folder="locations")

Vraca putanju oblika /uploads/locations/<ime>.jpg, koja se upisuje u kolonu *_image_url.
Engine sliku posluzuje na http://localhost:5000/uploads/locations/<ime>.jpg
"""
import os
import uuid

from flask import current_app

from app.utils.errors import ApiError

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_IMAGE_MB = 5
URL_PREFIX = "/uploads/"


def _extension(filename):
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def _looks_like_image(header):
    """Proverava prve bajtove fajla, da se ne bi prihvatio npr. .exe preimenovan u .jpg."""
    return (
        header.startswith(b"\xff\xd8\xff")                      # JPEG
        or header.startswith(b"\x89PNG\r\n\x1a\n")              # PNG
        or (header[:4] == b"RIFF" and header[8:12] == b"WEBP")  # WEBP
    )


def _validate(file):
    if file is None or not file.filename:
        raise ApiError("Slika nije izabrana.", 400, fields={"image": "Izaberi sliku."})

    if _extension(file.filename) not in ALLOWED_EXTENSIONS:
        raise ApiError(
            "Nedozvoljen format slike.", 400,
            fields={"image": "Dozvoljeni formati: JPG, PNG, WEBP."},
        )

    file.stream.seek(0, os.SEEK_END)
    size = file.stream.tell()
    file.stream.seek(0)
    if size > MAX_IMAGE_MB * 1024 * 1024:
        raise ApiError(
            "Slika je prevelika.", 400,
            fields={"image": f"Najveća dozvoljena veličina je {MAX_IMAGE_MB} MB."},
        )

    header = file.stream.read(12)
    file.stream.seek(0)
    if not _looks_like_image(header):
        raise ApiError(
            "Fajl nije ispravna slika.", 400,
            fields={"image": "Fajl nije ispravna slika."},
        )


def save_image(file, folder):
    """Cuva sliku u engine/uploads/<folder>/ pod nasumicnim imenom i vraca njenu putanju."""
    _validate(file)

    target_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], folder)
    os.makedirs(target_dir, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.{_extension(file.filename)}"
    file.save(os.path.join(target_dir, filename))
    return f"{URL_PREFIX}{folder}/{filename}"


def delete_image(url):
    """Brise staru sliku (npr. kad korisnik promeni sliku profila). Tiho preskace ako je nema."""
    if not url or not url.startswith(URL_PREFIX):
        return
    root = os.path.realpath(current_app.config["UPLOAD_FOLDER"])
    path = os.path.realpath(os.path.join(root, url[len(URL_PREFIX):]))
    if path.startswith(root + os.sep) and os.path.isfile(path):
        os.remove(path)