"""track creator deliverable revision lineage

Revision ID: collab002
Revises: creator002
Create Date: 2026-12-21
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "collab002"
down_revision: Union[str, None] = "creator002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("collaboration_deliverables") as batch_op:
        batch_op.add_column(
            sa.Column(
                "revision_of_id",
                sa.String(length=36),
                sa.ForeignKey(
                    "collaboration_deliverables.id",
                    name="fk_collaboration_deliverables_revision_of",
                    ondelete="SET NULL",
                ),
                nullable=True,
            )
        )
    op.create_index(
        "ix_deliverables_revision_of",
        "collaboration_deliverables",
        ["revision_of_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_deliverables_revision_of", table_name="collaboration_deliverables")
    with op.batch_alter_table("collaboration_deliverables") as batch_op:
        batch_op.drop_column("revision_of_id")
