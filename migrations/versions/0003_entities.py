"""Create the entities table."""

from typing import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0003_entities"
down_revision: str | None = "0002_jbnhs_schema"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "entities",
        sa.Column("entity_id", sa.Integer(), primary_key=True),
        sa.Column("entity_tag", sa.Text(), nullable=False),
        sa.Column("entity_value", sa.Text(), nullable=False),
        sa.Column(
            "omeka_tag", sa.Text(), nullable=True, server_default=sa.text("''")
        ),
        sa.Column("omeka_text", sa.Text(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("entities")
