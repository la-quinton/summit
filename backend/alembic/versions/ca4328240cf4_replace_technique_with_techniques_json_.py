"""replace technique with techniques json column

Revision ID: ca4328240cf4
Revises: 18d94ac45253
Create Date: 2026-02-19 21:17:21.843161

"""
from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'ca4328240cf4'
down_revision: Union[str, None] = '18d94ac45253'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('sessions', sa.Column('techniques', sa.JSON(), nullable=True))
    op.execute("UPDATE sessions SET techniques = '[]'::json")
    op.alter_column('sessions', 'techniques', nullable=False)
    op.drop_column('sessions', 'technique')


def downgrade() -> None:
    op.add_column('sessions', sa.Column('technique', sa.String(), nullable=True))
    op.execute("UPDATE sessions SET technique = ''")
    op.alter_column('sessions', 'technique', nullable=False)
    op.drop_column('sessions', 'techniques')
    