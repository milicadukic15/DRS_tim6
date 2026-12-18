"""Worker proces za slanje mejlova (B2 - Nina).

Radi u zasebnom procesu: u petlji uzima poruke iz Redis liste mail:queue (BLPOP) i salje
ih preko SMTP-a. Ako slanje ne uspe, pokusava ukupno 3 puta (pauze 2 s i 5 s); poruka
koja ni tada ne prodje ide u listu mail:failed.

Ako MAIL_SERVER nije podesen u .env, mejl se samo ispisuje u konzolu (za razvoj).

Pokretanje:
  - automatski, uz engine:  run.py poziva start_mail_worker()
  - zasebno (npr. poseban Docker kontejner):  python -m app.workers.mail_worker
"""
import json
import multiprocessing
import smtplib
import ssl
import sys
import time
from email.message import EmailMessage

import redis

from app.cache.mail_queue import FAILED_KEY, FAILED_MAX, QUEUE_KEY
from app.config import Config

RETRY_DELAYS = (2, 5)  # sekunde pauze izmedju pokusaja -> ukupno 3 pokusaja
POLL_SECONDS = 2       # koliko dugo BLPOP ceka pre nego sto proveri da li je roditelj ziv
SMTP_TIMEOUT = 15


def _build_message(item):
    msg = EmailMessage()
    msg["From"] = Config.MAIL_FROM or Config.MAIL_USERNAME or "no-reply@ribolovne-lokacije.local"
    msg["To"] = item["to"]
    msg["Subject"] = item["subject"]
    msg.set_content(item["body"])
    return msg


def _deliver(msg):
    if not Config.MAIL_SERVER:
        print(
            "[mail] MAIL_SERVER nije podesen, mejl se samo ispisuje:\n"
            f"  Za: {msg['To']}\n  Naslov: {msg['Subject']}\n"
            f"  {msg.get_content().strip()}",
            flush=True,
        )
        return

    if Config.MAIL_USE_SSL:
        smtp = smtplib.SMTP_SSL(
            Config.MAIL_SERVER, Config.MAIL_PORT, timeout=SMTP_TIMEOUT,
            context=ssl.create_default_context(),
        )
    else:
        smtp = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=SMTP_TIMEOUT)
    with smtp:
        if Config.MAIL_USE_TLS and not Config.MAIL_USE_SSL:
            smtp.starttls(context=ssl.create_default_context())
        if Config.MAIL_USERNAME:
            smtp.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        smtp.send_message(msg)


def _mark_failed(client, raw):
    client.lpush(FAILED_KEY, raw)
    client.ltrim(FAILED_KEY, 0, FAILED_MAX - 1)


def _process(client, raw):
    try:
        item = json.loads(raw)
        msg = _build_message(item)
    except (ValueError, KeyError, TypeError):
        print(f"[mail] neispravna poruka u redu, preskacem: {raw[:80]!r}", flush=True)
        _mark_failed(client, raw)
        return

    attempts = len(RETRY_DELAYS) + 1
    for attempt in range(1, attempts + 1):
        try:
            _deliver(msg)
            print(f"[mail] poslato: {item['to']} | {item['subject']}", flush=True)
            return
        except Exception as e:  # SMTP, mreza, pogresna lozinka...
            print(f"[mail] greska ({attempt}/{attempts}) za {item['to']}: {e}", flush=True)
            if attempt <= len(RETRY_DELAYS):
                time.sleep(RETRY_DELAYS[attempt - 1])
    _mark_failed(client, raw)
    print(f"[mail] odustajem, poruka je u listi {FAILED_KEY}: {item['to']}", flush=True)


def run_worker():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # da srpska slova ne obore ispis na Windows-u

    client = redis.Redis.from_url(Config.REDIS_URL, decode_responses=True)
    parent = multiprocessing.parent_process()  # None kad se pokrece samostalno
    print(f"[mail] worker pokrenut (pid={multiprocessing.current_process().pid})", flush=True)

    try:
        while True:
            if parent is not None and not parent.is_alive():
                break  # engine je ugasen, ne ostajemo siroce
            try:
                item = client.blpop(QUEUE_KEY, timeout=POLL_SECONDS)
            except redis.RedisError:
                time.sleep(POLL_SECONDS)
                continue
            if item is not None:
                _process(client, item[1])
    except KeyboardInterrupt:
        pass
    print("[mail] worker zaustavljen", flush=True)


def start_mail_worker():
    """Pokrece worker kao zaseban proces (poziva se iz run.py)."""
    ctx = multiprocessing.get_context("spawn")  # isto ponasanje na Windows-u i Linux-u
    process = ctx.Process(target=run_worker, name="mail-worker", daemon=True)
    process.start()
    return process


if __name__ == "__main__":
    run_worker()