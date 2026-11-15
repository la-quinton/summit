#!/bin/sh
set -eu

# Development only: wait for PostgreSQL via Compose healthcheck, then apply
# committed schema migrations before serving requests.
alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
