"""brand campaigns, creator collaboration and approved promotions

Revision ID: collab001
Revises: merge001
Create Date: 2026-12-20
"""
from typing import Sequence, Union
from datetime import datetime, timezone
from uuid import uuid4

from alembic import op
import sqlalchemy as sa

revision: str = "collab001"
down_revision: Union[str, None] = "merge001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "brand_accounts",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("owner_user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("seller_id", sa.String(length=36), sa.ForeignKey("sellers.id", ondelete="SET NULL"), unique=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("business_type", sa.String(length=40), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("website_url", sa.String(length=500), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("registration_reference", sa.String(length=120), nullable=False),
        sa.Column("verification_status", sa.String(length=20), nullable=False),
        sa.Column("verification_note", sa.Text(), nullable=False),
        sa.Column("verified_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_brand_accounts_slug", "brand_accounts", ["slug"], unique=True)
    op.create_index("ix_brand_accounts_owner_status", "brand_accounts", ["owner_user_id", "status"])
    op.create_index("ix_brand_accounts_verification", "brand_accounts", ["verification_status", "created_at"])

    op.create_table(
        "brand_memberships",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("brand_account_id", sa.String(length=36), sa.ForeignKey("brand_accounts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("brand_account_id", "user_id", name="uq_brand_membership_account_user"),
    )
    op.create_index("ix_brand_memberships_user_status", "brand_memberships", ["user_id", "status"])

    connection = op.get_bind()
    now = datetime.now(timezone.utc)
    sellers = connection.execute(sa.text(
        "SELECT id, user_id, slug, business_name, description, website_url, city, verification_status "
        "FROM sellers"
    )).mappings()
    for seller in sellers:
        brand_id = str(uuid4())
        connection.execute(sa.text(
            "INSERT INTO brand_accounts "
            "(id, owner_user_id, seller_id, name, slug, business_type, description, website_url, city, registration_reference, "
            "verification_status, verification_note, verified_by, verified_at, status, created_at, updated_at) "
            "VALUES (:id, :owner_user_id, :seller_id, :name, :slug, :business_type, :description, :website_url, "
            ":city, '', :verification_status, '', NULL, NULL, 'active', :created_at, :updated_at)"
        ), {
            "id": brand_id, "owner_user_id": seller["user_id"], "seller_id": seller["id"],
            "name": seller["business_name"], "slug": seller["slug"], "business_type": "seller_linked",
            "description": seller["description"], "website_url": seller["website_url"],
            "city": seller["city"], "verification_status": seller["verification_status"],
            "created_at": now, "updated_at": now,
        })
        connection.execute(sa.text(
            "INSERT INTO brand_memberships "
            "(id, brand_account_id, user_id, role, status, created_at, updated_at) "
            "VALUES (:id, :brand_account_id, :user_id, 'owner', 'active', :created_at, :updated_at)"
        ), {
            "id": str(uuid4()), "brand_account_id": brand_id, "user_id": seller["user_id"],
            "created_at": now, "updated_at": now,
        })

    op.create_table(
        "creator_profiles",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("bio", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=120), nullable=False),
        sa.Column("location", sa.String(length=100), nullable=False),
        sa.Column("portfolio_url", sa.String(length=500), nullable=False),
        sa.Column("platforms", sa.JSON(), nullable=False),
        sa.Column("audience_data", sa.JSON(), nullable=False),
        sa.Column("audience_source", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_creator_profiles_user_id", "creator_profiles", ["user_id"], unique=True)
    op.create_index("ix_creator_profiles_category_location", "creator_profiles", ["category", "location"])

    op.create_table(
        "brand_campaigns",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("brand_account_id", sa.String(length=36), sa.ForeignKey("brand_accounts.id", ondelete="SET NULL")),
        sa.Column("seller_id", sa.String(length=36), sa.ForeignKey("sellers.id", ondelete="CASCADE")),
        sa.Column("website_id", sa.String(length=36), sa.ForeignKey("seller_websites.id", ondelete="SET NULL")),
        sa.Column("product_id", sa.String(length=36), sa.ForeignKey("products.id", ondelete="SET NULL")),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("brief", sa.Text(), nullable=False),
        sa.Column("objective", sa.String(length=30), nullable=False),
        sa.Column("placements", sa.JSON(), nullable=False),
        sa.Column("target_city", sa.String(length=100), nullable=False),
        sa.Column("target_category", sa.String(length=120), nullable=False),
        sa.Column("target_interests", sa.JSON(), nullable=False),
        sa.Column("creator_required", sa.Boolean(), nullable=False),
        sa.Column("budget_paise", sa.Integer(), nullable=False),
        sa.Column("creator_budget_paise", sa.Integer(), nullable=False),
        sa.Column("affiliate_budget_paise", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True)),
        sa.Column("ends_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("review_note", sa.Text(), nullable=False),
        sa.Column("reviewed_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_brand_campaigns_status_dates", "brand_campaigns", ["status", "starts_at", "ends_at"])
    op.create_index("ix_brand_campaigns_seller", "brand_campaigns", ["seller_id", "created_at"])
    op.create_index("ix_brand_campaigns_brand_account_id", "brand_campaigns", ["brand_account_id"])

    op.create_table(
        "collaborations",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("campaign_id", sa.String(length=36), sa.ForeignKey("brand_campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("creator_id", sa.String(length=36), sa.ForeignKey("creator_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("request_type", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("proposed_amount_paise", sa.Integer()),
        sa.Column("agreed_amount_paise", sa.Integer()),
        sa.Column("payment_status", sa.String(length=20), nullable=False),
        sa.Column("payment_reference", sa.String(length=160), nullable=False),
        sa.Column("payment_note", sa.String(length=500), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("campaign_id", "creator_id", name="uq_collaboration_campaign_creator"),
    )
    op.create_index("ix_collaborations_creator_status", "collaborations", ["creator_id", "status"])

    op.create_table(
        "collaboration_deliverables",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("collaboration_id", sa.String(length=36), sa.ForeignKey("collaborations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("platform", sa.String(length=30), nullable=False),
        sa.Column("content_url", sa.String(length=600), nullable=False),
        sa.Column("evidence_note", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("review_note", sa.Text(), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("reviewed_by", sa.String(length=36), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_deliverables_collaboration", "collaboration_deliverables", ["collaboration_id", "created_at"])

    op.create_table(
        "approved_promotions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("brand_account_id", sa.String(length=36), sa.ForeignKey("brand_accounts.id", ondelete="SET NULL")),
        sa.Column("seller_id", sa.String(length=36), sa.ForeignKey("sellers.id", ondelete="CASCADE")),
        sa.Column("product_id", sa.String(length=36), sa.ForeignKey("products.id", ondelete="SET NULL")),
        sa.Column("deliverable_id", sa.String(length=36), sa.ForeignKey("collaboration_deliverables.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_approved_promotions_seller_status", "approved_promotions", ["seller_id", "status"])
    op.create_index("ix_approved_promotions_brand_account_id", "approved_promotions", ["brand_account_id"])


def downgrade() -> None:
    op.drop_index("ix_approved_promotions_brand_account_id", table_name="approved_promotions")
    op.drop_index("ix_approved_promotions_seller_status", table_name="approved_promotions")
    op.drop_table("approved_promotions")
    op.drop_index("ix_deliverables_collaboration", table_name="collaboration_deliverables")
    op.drop_table("collaboration_deliverables")
    op.drop_index("ix_collaborations_creator_status", table_name="collaborations")
    op.drop_table("collaborations")
    op.drop_index("ix_brand_campaigns_seller", table_name="brand_campaigns")
    op.drop_index("ix_brand_campaigns_status_dates", table_name="brand_campaigns")
    op.drop_table("brand_campaigns")
    op.drop_index("ix_creator_profiles_category_location", table_name="creator_profiles")
    op.drop_index("ix_creator_profiles_user_id", table_name="creator_profiles")
    op.drop_table("creator_profiles")
    op.drop_index("ix_brand_memberships_user_status", table_name="brand_memberships")
    op.drop_table("brand_memberships")
    op.drop_index("ix_brand_accounts_verification", table_name="brand_accounts")
    op.drop_index("ix_brand_accounts_owner_status", table_name="brand_accounts")
    op.drop_index("ix_brand_accounts_slug", table_name="brand_accounts")
    op.drop_table("brand_accounts")
