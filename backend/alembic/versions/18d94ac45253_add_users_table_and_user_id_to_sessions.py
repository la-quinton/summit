"""add users table and user_id to sessions

Revision ID: 18d94ac45253
Revises: 3053bd888264
Create Date: 2026-02-19 13:18:41.718691

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "18d94ac45253"
down_revision: Union[str, None] = "3053bd888264"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("hashed_password", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.add_column("sessions", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(None, "sessions", "users", ["user_id"], ["id"])


def downgrade() -> None:
    op.drop_constraint(None, "sessions", type_="foreignkey")
    op.drop_column("sessions", "user_id")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
