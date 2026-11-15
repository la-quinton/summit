# SUMMIT

**System Used for Mental Mathematics Intensive Training**

SUMMIT is a mental-mathematics learning and practice application. The **Learn** area introduces a strategy, explains why it works, and provides worked examples before linking into practice. Its educational direction is informed by *Secrets of Mental Math* by Arthur Benjamin and Michael Shermer. The app uses original explanations, examples, and generated exercises rather than reproducing the book's prose or exercise sets.

## Local development

1. Copy `.env.example` to `.env`.
2. Keep `ENVIRONMENT=development` for local development.
3. Run `docker compose up --build`.
4. The development backend waits for PostgreSQL, applies Alembic migrations, and then starts the API.
5. Open the frontend at `http://localhost:5173` and the API docs at `http://localhost:8000/docs`.

The values in `.env.example` and Compose defaults are for local development only. Use unique secrets and managed credentials outside development. The backend rejects known local development secrets and unsafe production database/CORS configuration.

## Main API areas

- `/api/v1/auth` — registration, login, and account deletion.
- `/api/v1/sessions` — guest/account-owned practice sessions and answer submission.
- `/api/v1/techniques` — legacy arithmetic-shape generator names (kept for compatibility).
- `/api/v1/curriculum` — topics, mental strategies, lessons, and worked examples.
- `/api/v1/stats` — authenticated session statistics.
- `/api/v1/progress` and `/api/v1/profile` — goals, streaks, technique progress, achievements and learner preferences.
- `/api/v1/daily-challenge` — the date-based daily technique challenge.
- `/health` and `/health/ready` — liveness and database readiness.

## Architecture and delivery notes

See [the architecture overview](docs/architecture/overview.md), [the Phases 1–5 implementation record](docs/architecture/implementation-roadmap-phases-1-5.md), and [the Phases 6–10 implementation notes](docs/architecture/roadmap-phases-6-10.md) for module boundaries, educational principles, data contracts, migrations and verification status.

## Production deployment

A production-oriented Docker configuration and operational checklist are provided in [the deployment guide](docs/deployment/production.md). They are a starting point: public hosting still requires TLS termination, managed secrets, off-host backups, monitoring and a tested restore process.

## Running backend tests manually

From `backend/`, install `requirements.txt`, then run:

```bash
pytest
```

For a local database, run Alembic migrations with `alembic upgrade head` before starting the API outside Docker Compose.
