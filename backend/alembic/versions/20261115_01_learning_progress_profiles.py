"""Add learning profiles and lesson completion tracking.

Revision ID: 20261115_01
Revises: 7b5f2a91c6d3
Create Date: 2026-11-15
"""
from alembic import op
import sqlalchemy as sa

revision = "20261115_01"
down_revision = "7b5f2a91c6d3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "learning_profiles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("daily_goal_minutes", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("preferred_session_seconds", sa.Integer(), nullable=False, server_default="60"),
        sa.Column("onboarding_completed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "lesson_completions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("technique_id", sa.String(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "technique_id", name="uq_lesson_completion_user_technique"),
    )
    op.create_index("ix_lesson_completions_user_id", "lesson_completions", ["user_id"])
    op.create_index("ix_lesson_completions_technique_id", "lesson_completions", ["technique_id"])


def downgrade() -> None:
    op.drop_index("ix_lesson_completions_technique_id", table_name="lesson_completions")
    op.drop_index("ix_lesson_completions_user_id", table_name="lesson_completions")
    op.drop_table("lesson_completions")
    op.drop_table("learning_profiles")
