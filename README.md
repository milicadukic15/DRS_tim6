# DRS_tim6 – Platforma za razmenu ribolovnih lokacija i ulova

Projekat iz Distribuiranih računarskih sistema 2026/2027.

| Komponenta | Tehnologija | Folder | Adresa |
| --- | --- | --- | --- |
| Client | React + Vite | `client/` | http://localhost:5173 |
| Engine | Python Flask | `engine/` | http://localhost:5000 |
| Baza | MySQL 8 (Docker) | – | port 3307 |
| Keš | Redis 7 (Docker) | – | port 6379 |

## 1. Šta treba instalirati

- **VS Code** + ekstenzija **Python** (Microsoft)
- **Git**
- **Python 3.12** – svi koristimo istu verziju. Proveri sa `py --list`; ako 3.12 nije na spisku, instaliraj je sa python.org.
- **Node.js** 20 ili noviji
- **Docker Desktop**

Zatim instaliraj pipenv:

```
py -3.12 -m pip install --user pipenv
py -3.12 -m pipenv --version
```

> **Windows napomena:** ako komanda `python` otvara Microsoft Store ili javlja „Python was not found”, isključi prečicu u
> Settings → Apps → Advanced app settings → App execution aliases → `python.exe` i `python3.exe` na Off.
> U ovom projektu koristimo `py -3.12`, ne `python`.

## 2. Prvo podizanje projekta

Docker Desktop mora biti pokrenut.

**Kloniranje**

```
git clone <adresa repoa>
cd DRS_tim6
code .
```

Sve ostale komande kucaj u terminalu VS Code-a (Terminal → New Terminal).

**Baza i Redis**

U korenu repoa napravi fajl `.env` sa istim sadržajem kao `.env.example`, pa pokreni:

```
docker compose up -d
docker compose ps
```

Sačekaj da oba servisa imaju status **(healthy)** (MySQL-u treba oko 30 sekundi).

**Engine**

U `engine/` napravi `.env` sa istim sadržajem kao `engine/.env.example`, pa:

```
cd engine
py -3.12 -m pipenv install
py -3.12 -m pipenv run flask --app run.py db upgrade
py -3.12 -m pipenv run python run.py
```

U VS Code-u: **Ctrl+Shift+P → Python: Select Interpreter** → izaberi onaj sa **engine** i **Pipenv** u nazivu (inače su importi podvučeni crveno).

Provera: http://localhost:5000/api/health treba da vrati `"database": "ok"`, `"redis": "ok"`.

**Client** (u drugom terminalu)

**Test podaci**

```
cd engine
py -3.12 -m pipenv run python seed.py
```

| Email | Uloga |
| --- | --- |
| admin@drs.com | admin |
| autor1@drs.com, autor2@drs.com | autor |
| ribolovac1@drs.com, ribolovac2@drs.com, ribolovac3@drs.com | ribolovac |

Lozinka za sve naloge: `lozinka123`. Komanda može da se pokrene više puta – ne pravi duplikate.

U `client/` napravi `.env` sa istim sadržajem kao `client/.env.example`, pa:

```
cd client
npm install
npm run dev
```

Otvori http://localhost:5173 – na početnoj strani treba da piše **ok** za engine, database i redis.

## 3. Svakodnevni rad

```
docker compose up -d                                   # koren repoa
cd engine; py -3.12 -m pipenv run python run.py        # terminal 1
cd client; npm run dev                                 # terminal 2
```

Server se gasi sa **Ctrl+C**. Docker kontejneri se gase sa `docker compose stop`.

Posle svakog `git pull`:

```
cd engine
py -3.12 -m pipenv install
py -3.12 -m pipenv run flask --app run.py db upgrade
cd ../client
npm install
```

## 4. Struktura projekta

```
engine/
  run.py                 pokretanje servera
  app/__init__.py        create_app – sklapa aplikaciju
  app/config.py          podešavanja iz .env
  app/extensions.py      db, migrate, jwt, redis_client
  app/models/            jedan fajl po modelu, uvezen u models/__init__.py
  app/routes/            jedan Blueprint po celini, registrovan u routes/__init__.py
  app/services/          poslovna logika, spoljni API-ji, mejl
  app/workers/           zasebni procesi
  app/cache/             Redis ključevi, TTL i invalidacija
  app/utils/errors.py    ApiError i JSON greške
  migrations/            migracije baze (ne menjati ručno)

client/src/
  api/client.js          jedna axios instanca; svaka celina pravi svoj fajl u api/
  pages/                 stranice
  components/            delovi stranica
  context/               React context
  App.jsx                sve rute
```

## 5. Pravila

**Kod**
- Rute: `/api/<celina>/...`, npr. `/api/auth/login`, `/api/locations/5`
- Greške uvek kao `{"error": "poruka"}`. U ruti: `raise ApiError("Lokacija ne postoji", 404)`
- Validacija i na klijentu i na serveru.
- Tajne samo u `.env`. Nova promenljiva se dodaje i u `.env.example`.

**Biblioteke**
- Python: `py -3.12 -m pipenv install <naziv>` (commit-uju se `Pipfile` i `Pipfile.lock`)
- npm: `npm install <naziv>` u `client/` (commit-uju se `package.json` i `package-lock.json`)
- Javi u grupi kad dodaš biblioteku.

**Migracije** – kad dodaš ili izmeniš model:

```
git pull
py -3.12 -m pipenv run flask --app run.py db upgrade
py -3.12 -m pipenv run flask --app run.py db migrate -m "dodat model Location"
py -3.12 -m pipenv run flask --app run.py db upgrade
```

Uvek prvo `git pull` i `db upgrade`, pa tek onda `db migrate` – inače nastanu dve migracije koje se sudaraju.

**Git**
- Na `main` se ne radi direktno.
- Grana po zadatku, sa oznakom iz plana: `A1-registracija`, `C1-model-location`, `D1-prognoza`...

```
git checkout main
git pull
git checkout -b C1-model-location
```

- Spajanje preko Pull Request-a na GitHub-u, uz pregled bar jedne članice.
- Kad spojiš zadatak koji drugi čekaju, javi u grupi: „A3 spojeno”.
- Pre `git add` proveri `git status` – `.env` i `node_modules` nikad ne idu na GitHub.
