import os
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://maths:maths@localhost:5432/maths_db")

engine = create_engine(DATABASE_URL, echo=False)


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def create_db_tables() -> None:
    SQLModel.metadata.create_all(engine)
