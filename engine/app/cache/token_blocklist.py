"""Crna lista JWT tokena u Redis-u.

Kljuc:  jwt_blocklist:<jti>  postoji dok token ne istekne (TTL = preostalo trajanje tokena)
"""
import time

from app.extensions import redis_client


def _key(jti):
    return f"jwt_blocklist:{jti}"


def add_to_blocklist(jti, exp):
    ttl = max(int(exp - time.time()), 1)
    redis_client.set(_key(jti), 1, ex=ttl)


def is_blocked(jti):
    return redis_client.exists(_key(jti)) == 1