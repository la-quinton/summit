# SUMMIT production deployment

This repository includes a production-oriented Docker Compose profile. It is a deployment starting point, not a managed hosting service or a substitute for an operational security review.

## Before deployment

1. Provision a Linux host with Docker Engine and the Compose plugin.
2. Put a TLS-terminating reverse proxy or load balancer in front of the app. Do not expose the application over plain HTTP to the public internet.
3. Copy `.env.production.example` to `.env.production` and generate unique, high-entropy values for `POSTGRES_PASSWORD` and `SECRET_KEY`. Prefer URL-safe characters in the database password because it is embedded in `DATABASE_URL`.
4. Set `PUBLIC_ORIGIN` to the exact public HTTPS origin. Keep the database and backend on the private Compose network.
5. Review host firewall rules, storage capacity, retention, privacy notices and account-deletion requirements.

## Start

```bash
docker compose --env-file .env.production -f docker-compose.production.yml up --build -d
```

The backend container applies committed Alembic migrations before starting Uvicorn. The frontend is served by Nginx and proxies `/api`, `/health`, `/docs` and `/openapi.json` to the backend over the private network.

Open `http://HOST:8080` for the app if `HTTP_PORT` remains `8080`. Put TLS and the public domain in front of that port before public launch.

## Health and logs

```bash
docker compose --env-file .env.production -f docker-compose.production.yml ps
docker compose --env-file .env.production -f docker-compose.production.yml logs -f backend
```

Nginx exposes `/healthz`; the API exposes `/health` (liveness) and `/health/ready` (database readiness).

## Backups

With `.env.production` in the project root, run:

```bash
./scripts/backup-postgres.sh
```

Set `ENV_FILE` to use a different Compose environment file, or `BACKUP_DIR` to change the output directory.

Store backups off-host, encrypt them, define retention, and regularly test restoration. The script writes a compressed SQL dump under `./backups`; it does not configure off-site storage or automated scheduling. A restore helper is provided, but it is deliberately guarded because restoring overwrites data:

```bash
RESTORE_CONFIRM=YES ./scripts/restore-postgres.sh ./backups/summit-YYYYMMDDTHHMMSSZ.sql.gz
```

Only restore into a deliberately prepared target database after taking a fresh backup and verifying the target.

## Operational requirements still to arrange

- TLS certificates and renewal at the external proxy/load balancer.
- Secret management and rotation.
- Off-host backup storage, retention and restore drills.
- Centralised logs, alerting, uptime monitoring and error reporting.
- Dependency and image vulnerability scanning.
- A tested rollback procedure for application releases and database migrations.
- Privacy, terms, support and incident-response processes.

Do not run `docker compose down -v` on production: it removes the named database volume.
