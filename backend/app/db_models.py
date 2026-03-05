from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import JSON
from sqlmodel import Column as sa_column
from sqlmodel import Field, Relationship, SQLModel


class UserModel(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    sessions: list["SessionModel"] = Relationship(back_populates="user")


class SessionModel(SQLModel, table=True):
    __tablename__ = "sessions"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    techniques: list[str] = Field(default=[], sa_column=sa_column(JSON, nullable=False))
    duration: int
    start_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    end_time: datetime
    score: int = Field(default=0)
    user_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    user: Optional["UserModel"] = Relationship(back_populates="sessions")

    problems: list["ProblemModel"] = Relationship(back_populates="session")


class ProblemModel(SQLModel, table=True):
    __tablename__ = "problems"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    session_id: UUID = Field(foreign_key="sessions.id")
    question: str
    answer: int
    user_answer: Optional[int] = Field(default=None)
    submitted_at: Optional[datetime] = Field(default=None)

    session: Optional[SessionModel] = Relationship(back_populates="problems")
