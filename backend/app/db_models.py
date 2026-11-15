from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import JSON, Column, DateTime, Index, Text, UniqueConstraint, text
from sqlmodel import Column as sa_column
from sqlmodel import Field, Relationship, SQLModel


class UserModel(SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = (Index("uq_users_email_lower", text("lower(email)"), unique=True),)

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    sessions: list["SessionModel"] = Relationship(back_populates="user")


class SessionModel(SQLModel, table=True):
    __tablename__ = "sessions"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    techniques: list[str] = Field(default_factory=list, sa_column=sa_column(JSON, nullable=False))
    duration: int
    start_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    end_time: datetime
    score: int = Field(default=0)
    user_id: Optional[UUID] = Field(default=None, foreign_key="users.id")
    user: Optional["UserModel"] = Relationship(back_populates="sessions")

    problems: list["ProblemModel"] = Relationship(back_populates="session")


class ProblemModel(SQLModel, table=True):
    __tablename__ = "problems"
    __table_args__ = (
        Index(
            "uq_problems_one_unanswered_per_session",
            "session_id",
            unique=True,
            postgresql_where=text("user_answer IS NULL"),
            sqlite_where=text("user_answer IS NULL"),
        ),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    session_id: UUID = Field(foreign_key="sessions.id")
    question: str
    answer: int
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), sa_column=Column(DateTime(timezone=True), nullable=False))
    technique_id: Optional[str] = Field(default=None, index=True)
    difficulty: Optional[str] = Field(default=None)
    skill_tags: list[str] = Field(default_factory=list, sa_column=sa_column(JSON, nullable=False))
    explanation: Optional[str] = Field(default=None, sa_column=Column(Text, nullable=True))
    solution_steps: list[str] = Field(default_factory=list, sa_column=sa_column(JSON, nullable=False))
    user_answer: Optional[int] = Field(default=None)
    submitted_at: Optional[datetime] = Field(default=None)

    session: Optional[SessionModel] = Relationship(back_populates="problems")


class LearningProfileModel(SQLModel, table=True):
    __tablename__ = "learning_profiles"

    user_id: UUID = Field(primary_key=True, foreign_key="users.id")
    daily_goal_minutes: int = Field(default=10, ge=5, le=60)
    preferred_session_seconds: int = Field(default=60, ge=30, le=300)
    onboarding_completed: bool = Field(default=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )


class LessonCompletionModel(SQLModel, table=True):
    __tablename__ = "lesson_completions"
    __table_args__ = (UniqueConstraint("user_id", "technique_id", name="uq_lesson_completion_user_technique"),)

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    technique_id: str = Field(index=True)
    completed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
