"""Add generated problem timestamps and technique-specific solution metadata.

Revision ID: 7b5f2a91c6d3
Revises: ca4328240cf4
"""
from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from alembic import op

revision: str = "7b5f2a91c6d3"
down_revision: Union[str, None] = "ca4328240cf4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Protect case-insensitive email uniqueness against concurrent registrations.
    op.create_index("uq_users_email_lower", "users", [sa.text("lower(email)")], unique=True)
    op.add_column("problems", sa.Column("generated_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("problems", sa.Column("technique_id", sa.String(), nullable=True))
    op.add_column("problems", sa.Column("difficulty", sa.String(), nullable=True))
    op.add_column("problems", sa.Column("skill_tags", sa.JSON(), nullable=True))
    op.add_column("problems", sa.Column("explanation", sa.Text(), nullable=True))
    op.add_column("problems", sa.Column("solution_steps", sa.JSON(), nullable=True))
    op.execute("UPDATE problems SET generated_at = COALESCE(submitted_at AT TIME ZONE 'UTC', CURRENT_TIMESTAMP) WHERE generated_at IS NULL")
    op.execute("UPDATE problems SET solution_steps = '[]' WHERE solution_steps IS NULL")
    op.execute("UPDATE problems SET skill_tags = '[]' WHERE skill_tags IS NULL")
    op.alter_column("problems", "generated_at", nullable=False)
    op.alter_column("problems", "solution_steps", nullable=False)
    op.alter_column("problems", "skill_tags", nullable=False)
    op.create_index("ix_problems_technique_id", "problems", ["technique_id"], unique=False)
    # Keep exactly one unanswered problem per session, including under concurrent
    # next-problem requests. Retain the earliest pending problem if old data has
    # duplicates from earlier application versions.
    op.execute("""
        DELETE FROM problems
        WHERE id IN (
            SELECT id FROM (
                SELECT id, ROW_NUMBER() OVER (
                    PARTITION BY session_id ORDER BY generated_at, id
                ) AS pending_number
                FROM problems WHERE user_answer IS NULL
            ) pending
            WHERE pending_number > 1
        )
    """)
    op.create_index(
        "uq_problems_one_unanswered_per_session",
        "problems",
        ["session_id"],
        unique=True,
        postgresql_where=sa.text("user_answer IS NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_users_email_lower", table_name="users")
    op.drop_index("uq_problems_one_unanswered_per_session", table_name="problems")
    op.drop_index("ix_problems_technique_id", table_name="problems")
    op.drop_column("problems", "solution_steps")
    op.drop_column("problems", "explanation")
    op.drop_column("problems", "skill_tags")
    op.drop_column("problems", "difficulty")
    op.drop_column("problems", "technique_id")
    op.drop_column("problems", "generated_at")
