"""creator media, interactions, moderation and social connection state

Revision ID: creator002
Revises: creator001
Create Date: 2026-12-21
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "creator002"
down_revision: Union[str, None] = "creator001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade() -> None:
    op.add_column("creator_posts", sa.Column("media_storage_key", sa.String(500)))
    op.add_column("creator_posts", sa.Column("media_content_type", sa.String(100), nullable=False, server_default=""))
    op.add_column("creator_posts", sa.Column("media_size_bytes", sa.Integer()))
    op.add_column("creator_posts", sa.Column("visibility", sa.String(20), nullable=False, server_default="public"))

    op.create_table(
        "creator_follows",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("follower_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("creator_id", sa.String(36), sa.ForeignKey("creator_profiles.id", ondelete="CASCADE"), nullable=False),
        *_timestamps(),
        sa.UniqueConstraint("follower_user_id", "creator_id", name="uq_creator_follow_user_profile"),
    )
    op.create_index("ix_creator_follows_creator", "creator_follows", ["creator_id"])

    op.create_table(
        "creator_blocks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("blocker_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("blocked_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        *_timestamps(),
        sa.UniqueConstraint("blocker_user_id", "blocked_user_id", name="uq_creator_block_pair"),
    )
    op.create_index("ix_creator_blocks_blocked", "creator_blocks", ["blocked_user_id"])

    op.create_table(
        "creator_post_likes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("creator_posts.id", ondelete="CASCADE"), nullable=False),
        *_timestamps(),
        sa.UniqueConstraint("user_id", "post_id", name="uq_creator_post_like_user"),
    )
    op.create_index("ix_creator_post_likes_post", "creator_post_likes", ["post_id"])

    op.create_table(
        "creator_comments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("creator_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("body", sa.String(1000), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("moderation_note", sa.String(1000), nullable=False),
        sa.Column("reviewed_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        *_timestamps(),
    )
    op.create_index("ix_creator_comments_post_status", "creator_comments", ["post_id", "status"])

    op.create_table(
        "creator_content_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("reporter_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("creator_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("reason", sa.String(40), nullable=False),
        sa.Column("details", sa.String(1000), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("resolution_note", sa.String(1000), nullable=False),
        sa.Column("resolved_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
        *_timestamps(),
        sa.UniqueConstraint("reporter_user_id", "post_id", name="uq_creator_reporter_post"),
    )
    op.create_index("ix_creator_content_reports_status", "creator_content_reports", ["status", "created_at"])

    op.create_table(
        "creator_moderation_appeals",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("creator_posts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("creator_id", sa.String(36), sa.ForeignKey("creator_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("message", sa.String(2000), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("resolution_note", sa.String(1000), nullable=False),
        sa.Column("resolved_by", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
        *_timestamps(),
    )
    op.create_index("ix_creator_appeals_status", "creator_moderation_appeals", ["status", "created_at"])

    op.create_table(
        "creator_social_connections",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("provider", sa.String(30), nullable=False),
        sa.Column("external_user_id", sa.String(200), nullable=False),
        sa.Column("username", sa.String(100), nullable=False),
        sa.Column("scopes", sa.JSON(), nullable=False),
        sa.Column("token_ciphertext", sa.Text(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("last_error_code", sa.String(80), nullable=False),
        sa.Column("connected_at", sa.DateTime(timezone=True), nullable=False),
        *_timestamps(),
        sa.UniqueConstraint("user_id", "provider", "external_user_id", name="uq_creator_social_account"),
    )
    op.create_index(
        "ix_creator_social_connections_user_status",
        "creator_social_connections",
        ["user_id", "status"],
    )

    op.create_table(
        "creator_oauth_states",
        sa.Column("state_hash", sa.String(64), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_creator_oauth_states_expires", "creator_oauth_states", ["expires_at"])


def downgrade() -> None:
    op.drop_index("ix_creator_oauth_states_expires", table_name="creator_oauth_states")
    op.drop_table("creator_oauth_states")
    op.drop_index("ix_creator_social_connections_user_status", table_name="creator_social_connections")
    op.drop_table("creator_social_connections")
    op.drop_index("ix_creator_appeals_status", table_name="creator_moderation_appeals")
    op.drop_table("creator_moderation_appeals")
    op.drop_index("ix_creator_content_reports_status", table_name="creator_content_reports")
    op.drop_table("creator_content_reports")
    op.drop_index("ix_creator_comments_post_status", table_name="creator_comments")
    op.drop_table("creator_comments")
    op.drop_index("ix_creator_post_likes_post", table_name="creator_post_likes")
    op.drop_table("creator_post_likes")
    op.drop_index("ix_creator_blocks_blocked", table_name="creator_blocks")
    op.drop_table("creator_blocks")
    op.drop_index("ix_creator_follows_creator", table_name="creator_follows")
    op.drop_table("creator_follows")
    op.drop_column("creator_posts", "visibility")
    op.drop_column("creator_posts", "media_size_bytes")
    op.drop_column("creator_posts", "media_content_type")
    op.drop_column("creator_posts", "media_storage_key")
