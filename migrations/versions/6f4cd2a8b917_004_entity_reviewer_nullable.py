"""Allow entities to be submitted before review.

Revision ID: 6f4cd2a8b917
Revises: 2be05642d1e0
Create Date: 2026-12-07
"""
from typing import Sequence, Union

from alembic import op


revision: str = "6f4cd2a8b917"
down_revision: Union[str, None] = "2be05642d1e0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("entities", "reviewer_id", nullable=True)
    op.add_column("entities","page_address",nullable=False)



def downgrade() -> None:
    op.alter_column("entities", "reviewer_id", nullable=False)
    op.drop_column("entities","page_address",nullable=False)

