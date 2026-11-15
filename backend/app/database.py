"""Compatibility exports; new code should import from app.core.database."""

from app.core.database import create_db_tables, engine, get_db

__all__ = ["create_db_tables", "engine", "get_db"]
