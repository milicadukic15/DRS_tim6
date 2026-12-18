"""Slanje mejlova (B2 - Nina).

Ostali koriste samo:
    from app.services.mail_service import send_email
    send_email("korisnik@example.com", "Naslov", "Tekst poruke")

Funkcija ne salje mejl sama: poruku samo stavlja u Redis red (milisekunde), a stvarno
slanje radi zaseban worker proces (app/workers/mail_worker.py). Zato se HTTP zahtev
nikad ne blokira, cak ni kad je SMTP server spor ili ne radi.
Vraca True ako je poruka stavljena u red, False ako nije (Redis ne radi, nema primaoca).
Nikad ne baca izuzetak, pa greska pri slanju mejla ne moze da obori rutu.
"""
import json
import logging

import redis

from app.cache.mail_queue import QUEUE_KEY
from app.extensions import redis_client

logger = logging.getLogger(__name__)


def send_email(to, subject, body):
    if not isinstance(to, str) or "@" not in to or not subject:
        logger.warning("send_email: nedostaje primalac ili naslov (to=%r)", to)
        return False

    message = json.dumps({"to": to.strip(), "subject": subject, "body": body or ""})
    try:
        redis_client.rpush(QUEUE_KEY, message)
    except redis.RedisError:
        logger.exception("send_email: poruka nije stavljena u red")
        return False
    return True