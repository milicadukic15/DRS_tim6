"""Pracenje neuspesnih prijava u Redis-u.

Kljucevi:
  login_fail:<email>   broj neuspesnih pokusaja (TTL = LOGIN_BLOCK_MINUTES)
  login_block:<email>  postoji dok je email blokiran (TTL = LOGIN_BLOCK_MINUTES)
"""
from flask import current_app

from app.extensions import redis_client


def _fail_key(email):
    return f"login_fail:{email}"


def _block_key(email):
    return f"login_block:{email}"


def block_seconds_left(email):
    """Koliko sekundi je email jos blokiran (0 = nije blokiran)."""
    ttl = redis_client.ttl(_block_key(email))
    return ttl if ttl and ttl > 0 else 0


def register_failure(email):
    """Belezi neuspesan pokusaj. Vraca broj preostalih pokusaja (0 = upravo blokiran)."""
    max_attempts = current_app.config["LOGIN_MAX_ATTEMPTS"]
    block_seconds = current_app.config["LOGIN_BLOCK_MINUTES"] * 60

    key = _fail_key(email)
    count = redis_client.incr(key)
    if count == 1:
        redis_client.expire(key, block_seconds)

    if count >= max_attempts:
        redis_client.set(_block_key(email), 1, ex=block_seconds)
        redis_client.delete(key)
        return 0
    return max_attempts - count


def reset_failures(email):
    redis_client.delete(_fail_key(email))