"""creator social posts and discovery visibility

Revision ID: creator001
Revises: collab001
Create Date: 2026-12-20
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "creator001"
down_revision: Union[str, None] = "collab001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "creator_profiles",
        sa.Column("is_discoverable", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_table(
        "creator_posts",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "creator_id",
            sa.String(length=36),
            sa.ForeignKey("creator_profiles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("content_type", sa.String(length=20), nullable=False),
        sa.Column("media_url", sa.String(length=600), nullable=False),
        sa.Column("caption", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("moderation_note", sa.Text(), nullable=False),
        sa.Column("reviewed_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_creator_posts_creator_id", "creator_posts", ["creator_id"])
    op.create_index("ix_creator_posts_status_created", "creator_posts", ["status", "created_at"])
    op.create_index("ix_creator_posts_creator_created", "creator_posts", ["creator_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_creator_posts_creator_created", table_name="creator_posts")
    op.drop_index("ix_creator_posts_status_created", table_name="creator_posts")
    op.drop_index("ix_creator_posts_creator_id", table_name="creator_posts")
    op.drop_table("creator_posts")
    op.drop_column("creator_profiles", "is_discoverable")
