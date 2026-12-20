"""Allow entities to be submitted before review.

Revision ID: 6f4cd2a8b917
Revises: 2be05642d1e0
Create Date: 2026-12-07
"""
from typing import Sequence, Union
from sqlalchemy import Column, String
from alembic import op


revision: str = "6f4cd2a8b917"
down_revision: Union[str, None] = "2be05642d1e0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("entities", "reviewer_id", nullable=True)
    op.add_column("entities",Column("word_address", String(), nullable=True))
    op.add_column("pages",Column("entities_status", String(), nullable=True)) 
    op.drop_constraint("pages_status_qc_state_check",table_name="pages")




def downgrade() -> None:
    # op.alter_column("entities", "reviewer_id", nullable=False)
    op.drop_column("entities","word_address")
    op.drop_column("pages","entities_status") 


