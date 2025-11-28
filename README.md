# rotorad

`rotorad` is a Django-powered credential rotation service that keeps FreeRADIUS user passwords fresh and exposes them through a simple self-service portal. It combines Microsoft Entra ID (Azure AD) SSO, a scheduled rotation job, and a profile screen so network operators can distribute short‑lived credentials without handling them manually.

## Why this project exists
- **Automatic password hygiene** – the `rotate_passwords` management command updates every `radcheck` record on a schedule you control.
- **Seamless onboarding** – login signals provision missing `radcheck` rows the first time a user signs in.
- **Ops-friendly observability** – health checks, cron logs, and logrotate configuration are baked into the Docker image.
- **Turnkey deployment** – Docker Compose brings up FreeRADIUS, PostgreSQL, and the Django/Gunicorn application with a single command.

## Repository layout
```
├── Dockerfile                   # Application container with cron + gunicorn
├── docker-compose.yml           # FreeRADIUS + Postgres + rotorad stack
├── env.example                  # Template for .env configuration
├── freeradius/                  # Custom FreeRADIUS image and config
├── rotorad/                     # Django project (apps, templates, management cmd)
│   ├── management/commands/     # rotate_passwords implementation
│   ├── pages/                   # Profile view, signals, RadCheck model
│   └── templates/               # Retro UI, login/profile/error pages
├── cron/rotate                  # Cron entry that runs rotate_passwords
├── logrotate/rotorad            # Log rotation policy for app logs
├── tests/                       # Radius dictionary + future test scaffolding
└── pyproject.toml               # Poetry-managed dependency list
```

## Prerequisites
- Docker + Docker Compose plugin (v2)
- Access to a container registry (or edit `docker-compose.yml` to use local tags)
- Python 3.12 & [Poetry](https://python-poetry.org/) for local development
- An Azure AD / Microsoft Entra application for OAuth if you plan to use SSO

## Quick start (Docker Compose)
1. **Create your `.env` file**
   ```bash
   cp env.example .env
   # edit .env to add Django secret key, SSO info, DB connection, etc.
   ```
2. **Build the images (or push them to the registry referenced in `docker-compose.yml`)**
   ```bash
   docker build -t localhost:5000/rotorad:latest .
   docker build -t localhost:5000/freeradius:latest freeradius
   docker push localhost:5000/rotorad:latest
   docker push localhost:5000/freeradius:latest
   # or change docker-compose.yml to use the local tags you prefer
   ```
3. **Create the required Docker secrets**
   ```bash
   # repeat for each secret listed below
   echo "supersecret" | docker secret create DB_PASSWORD -
   echo "rotorad"     | docker secret create DB_NAME -
   echo "5432"        | docker secret create DB_PORT -
   echo "rotorad"     | docker secret create DB_USER -
   echo "rotorad"     | docker secret create POSTGRES_USER -
   # ...
   ```
4. **Launch the stack**
   ```bash
   docker compose up -d
   ```
   - PostgreSQL loads the FreeRADIUS schema from `freeradius/mods-config/sql/main/postgresql/schema.sql`.
   - The rotorad container waits for Postgres, runs migrations, performs an immediate rotation, starts cron, and serves Gunicorn on `:8000`.
5. **Visit the portal** – navigate to `http://localhost:8000/pages/profile/`, sign in via the Microsoft SSO button, and you will see the current FreeRADIUS password plus the timestamp of the last rotation.

Use `docker compose logs -f rotorad` or inspect `/var/log/rotorad/*.log` inside the container for troubleshooting.

## Environment & secret configuration

### `.env` variables (mounted into the rotorad container)
| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Django secret key. Generate with `python -c 'import secrets; print(secrets.token_urlsafe(50))'`. |
| `DEBUG` | Optional (`True`/`False`). Defaults to `True`. |
| `PASSWORD_DIGITS` | Number of digits appended to generated passwords. Defaults to 4. |
| `ROTATE_SECONDS` | Minimum seconds between password rotations. Defaults to 28,800 (8 hours). |
| `LOG_DIR` | Directory where Django/allauth/rotorad logs are written inside the container (`/var/log/rotorad` by default). |
| `SSO_CLIENT_ID`, `SSO_CLIENT_SECRET`, `SSO_TENANT_ID`, `SSO_LOGIN_URL` | Azure AD application credentials for `django-allauth`’s Microsoft provider. |
| `SOCIALACCOUNT_ONLY` | Optional flag to disable local auth and force SSO. |
| `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_PORT` | Connection details for the Postgres database that stores both Django data and the FreeRADIUS `radcheck` table. |

### Docker swarm secrets (referenced in `docker-compose.yml`)
| Secret | Used by | Notes |
| --- | --- | --- |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Postgres container | Compose uses `*_FILE` env vars so the DB reads credentials from secrets. |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | FreeRADIUS container | Needed so FreeRADIUS can query the same database as the Django app. |
| `SHARED_SECRET` | FreeRADIUS | Secret shared between RADIUS clients and the server. |

The snippet that used to live in the old README still applies:
```bash
echo "<password>" | docker secret create <NAME> -
```

## Credential rotation flow
1. **User authentication** – Login goes through `django-allauth`. Once Azure AD redirects back, the `user_logged_in` signal triggers `rotorad.pages.signals.ensure_freeradius_user` to populate the `radcheck` record if it is missing.
2. **Password generation** – `rotorad.password.generate_password()` combines a Faker word with `PASSWORD_DIGITS` random digits (configurable).
3. **Rotation tracking** – The `RotationTracker` model (stored in the default Django database) records when the last successful rotation ran.
4. **Cron + management command** – `cron/rotate` executes `python /app/manage.py rotate_passwords` every two minutes. The command skips work unless at least `ROTATE_SECONDS` have elapsed, fetches all `radcheck` rows (`attribute="Cleartext-Password"`), assigns new passwords, and updates `RotationTracker`.
5. **UI** – `/pages/profile/` reads the password from the FreeRADIUS database and displays it along with the last rotation timestamp. If the secondary database is unavailable, the user sees `templates/error.html`.

You can always trigger a manual rotation:
```bash
docker compose exec rotorad python manage.py rotate_passwords
```

## Local development (without containers)
1. **Bootstrap Python**
   ```bash
   pyenv install 3.12.9   # optional
   python -m venv .venv
   source .venv/bin/activate
   pip install poetry
   poetry install
   ```
2. **Environment**
   ```bash
   cp env.example .env
   # adjust DB creds to point at your local Postgres/FreeRADIUS database
   ```
3. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser  # optional for Django admin access
   ```
4. **Run the dev server**
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```
   Start a FreeRADIUS/Postgres stack (for example via `docker compose up freeradius postgres`) so the page can read from the `radcheck` table.

### Helpful management commands
- `python manage.py rotate_passwords` – force a rotation immediately.
- `python manage.py shell` – inspect `RadCheck` entries with Django ORM (`RadCheck.objects.using("freeradius")`).
- `python manage.py check --deploy` – run Django’s deployment checklist once you configure production settings.

## Logging & maintenance
- Application logs live under `/var/log/rotorad/` (`rotorad.log`, `django.log`, `allauth.log`, `rotate_passwords.log`). `logrotate/rotorad` keeps 4 days of compressed history.
- Cron output for the rotation task is redirected to `/var/log/rotorad/rotate_passwords.log`.
- The FreeRADIUS container self-generates a CA, server certificate, and key on startup (see `freeradius/entrypoint.sh`). Replace this logic with your CA if you need production-grade certificates.
- PostgreSQL data persists inside `./data/postgres` so you can wipe credentials safely by removing that directory.

## Testing & code quality
- **Unit tests:** none are committed yet, but the project is set up for `pytest` or Django’s test runner. Start by creating tests under `rotorad/pages/tests.py` or `tests/`.
- **Static analysis:** `mypy` is configured (see `mypy.ini`). Run `mypy rotorad` as you add type hints.
- **Formatting/linting:** follow standard Python tooling (e.g., `ruff` or `black`) if you introduce them; keep the repo ASCII-only unless required.

## Contributing
1. Create a feature branch from `main`.
2. Keep changes small and focused; add/update tests where it makes sense.
3. Run `python manage.py test`, `mypy`, and any additional linters before submitting a PR.
4. Document new configuration knobs or workflow changes in this README.

## Troubleshooting tips
- **FreeRADIUS healthcheck fails:** ensure PostgreSQL is reachable from inside the rotorad container and that the `radcheck` table exists (the schema is mounted into Postgres at startup).
- **SSO login loops:** double-check the Azure redirect URI (`https://<host>/auth/microsoft/login/callback/`) and client secret.
- **Passwords not updating:** inspect `/var/log/rotorad/rotate_passwords.log` and confirm `ROTATE_SECONDS` is lower than your cron cadence.
- **Docker secrets unavailable:** swarm secrets only work in swarm mode; for local Compose v2 you can use `docker secret` with `docker swarm init` or switch the compose file to environment variables for development.

Feel free to open an issue with questions or ideas—the project is intentionally small so it can evolve with your radius automation needs.
