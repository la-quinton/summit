from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url,
    echo=settings.sql_echo,
    pool_pre_ping=True,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and always close it after the request."""
    with Session(engine) as session:
        yield session


def create_db_tables() -> None:
    """Create tables from registered SQLModel metadata (primarily for local use)."""
    import app.db_models  # noqa: F401 — register table definitions before create_all

    SQLModel.metadata.create_all(engine)
