# Run Sentinel with Docker

One command starts PostgreSQL, the API and the analyst web app with synthetic data. It uses
rule scoring and the rule-based investigator, so it needs no model key or AI account.

> **Image build not tested yet (December 18, 2026).** Docker was not running when this was
> written. The Compose file validates, and the install, database setup, API start and web
> build steps were run outside Docker on Windows. The images themselves have not been built.

## Start

From the project root in PowerShell, create two random local passwords once:

```powershell
"SENTINEL_DB_OWNER_PASSWORD=$([guid]::NewGuid().ToString('N'))`nSENTINEL_DB_RUNTIME_PASSWORD=$([guid]::NewGuid().ToString('N'))" | Out-File -Encoding ascii .env
```

Build and start. The first build downloads the base images and packages:

```powershell
docker compose up --build --detach
```

Create a session token. It prints once and lasts 8 hours, so keep it private:

```powershell
docker compose run --rm setup python -m sentinel.cli create-session
```

Open `http://127.0.0.1:8080` and paste the token. The case list starts empty. Use **Record a
synthetic transaction** to add one; a debit of 100000 minor units (1,000 USD) or more raises
an alert.

## Stop

```powershell
docker compose down
```

Add `--volumes` to delete the database as well.

## How it is set up

- **Separate database roles.** The `setup` step uses the owner account for migrations, then
  exits. The API connects as `sentinel_runtime`, which can't change tables or create sessions.
- **No secrets in images.** Passwords come from `.env`, which Git and the image build ignore.
- **Local only.** The web app listens on 127.0.0.1. The API and database have no host port.
- **Health checks.** Each service waits for the one it needs.
- **Pinned inputs.** Base images use digests, and packages come from the lockfiles.

Changing a password in `.env` later doesn't change the owner password already stored in the
database volume. Document uploads, the trained model and live AI roles are not included here.
