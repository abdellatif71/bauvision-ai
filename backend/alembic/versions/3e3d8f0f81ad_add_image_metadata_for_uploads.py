"""add image metadata for uploads

Revision ID: 3e3d8f0f81ad
Revises: 28d1d3864550
Create Date: 2026-11-17 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3e3d8f0f81ad'
down_revision: Union[str, None] = '28d1d3864550'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('images', sa.Column('room_name', sa.String(length=255), nullable=True))
    op.add_column('images', sa.Column('description', sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column('images', 'description')
    op.drop_column('images', 'room_name')
