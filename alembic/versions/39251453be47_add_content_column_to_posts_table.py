"""add content column to posts table

Revision ID: 39251453be47
Revises: 4cf1a1757477
Create Date: 2026-03-17 01:04:45.379593

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '39251453be47'
down_revision: Union[str, Sequence[str], None] = '4cf1a1757477'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', 'content')
    pass