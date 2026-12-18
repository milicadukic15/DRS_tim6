"""Redis kljucevi za red mejlova (B2 - Nina).

  mail:queue   Redis lista; send_email() dodaje (RPUSH), mejl worker uzima (BLPOP).
               Nema TTL-a: poruka stoji u redu dok je worker ne preuzme.
  mail:failed  poruke koje nisu poslate ni posle 3 pokusaja (poslednjih 100, za analizu).
"""
QUEUE_KEY = "mail:queue"
FAILED_KEY = "mail:failed"
FAILED_MAX = 100