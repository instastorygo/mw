import math
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import CurrentAdmin
from app.core.errors import NotFound, ValidationError
from app.core.utils import paginate, unique_slug, utcnow
from app.models import (
    App,
    AppInstallation,
    AuditLog,
    BrandAccount,
    BrandCampaign,
    Category,
    CreatorComment,
    CreatorContentReport,
    CreatorModerationAppeal,
    CreatorPost,
    CreatorProfile,
    Enquiry,
    CreatorPost,
    CreatorProfile,
    ExternalCheckoutReferral,
    IntegrationConnection,
    IntegrationLead,
    IntegrationProductMap,
    Order,
    Product,
    Report,
    Seller,
    SellerWebsite,
    TrustRecord,
    User,
    VerificationRequest,
    WarrantyRegistration,
)
from app.schemas.models import (
    AdminStatsOut,
    AppOut,
    AppReviewIn,
    BrandAccountReviewIn,
    CampaignReviewIn,
    CategoryCreateIn,
    CategoryOut,
    CategoryUpdateIn,
    CreatorModerationDecisionIn,
    CreatorPostReviewIn,
    MessageOut,
    Page,
    ProductModerateIn,
    ProductSponsorIn,
    SellerPlanIn,
    ReportOut,
    ReportResolveIn,
    SellerStatusIn,
    TrustRecordOut,
    UserOut,
    VerificationDecisionIn,
    VerificationOut,
)
from app.services import audit
from app.services.notifications import notify
from app.services.trust_engine import record_seller_verification

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/creator-posts")
def creator_posts(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str = Query(default="pending_review", pattern="^(pending_review|approved|rejected)$"),
):
    rows = (
        db.query(CreatorPost, CreatorProfile)
        .join(CreatorProfile, CreatorProfile.id == CreatorPost.creator_id)
        .filter(CreatorPost.status == status)
        .order_by(CreatorPost.created_at.asc())
        .all()
    )
    return [{
        "id": post.id,
        "creator_id": profile.id,
        "creator_name": profile.display_name,
        "content_type": post.content_type,
        "media_url": (
            f"/api/v1/admin/creator-posts/{post.id}/media"
            if post.media_storage_key else post.media_url
        ),
        "caption": post.caption,
        "status": post.status,
        "moderation_note": post.moderation_note,
        "expires_at": post.expires_at,
        "created_at": post.created_at,
    } for post, profile in rows]


@router.post("/creator-posts/{post_id}/review")
def review_creator_post(
    post_id: str,
    payload: CreatorPostReviewIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    post = db.get(CreatorPost, post_id)
    if not post:
        raise NotFound("Creator post not found")
    if post.status != "pending_review":
        raise ValidationError("This creator post has already been reviewed")
    post.status = "approved" if payload.action == "approve" else "rejected"
    if post.status == "approved" and post.content_type == "story":
        post.expires_at = utcnow() + timedelta(hours=24)
    post.moderation_note = payload.note.strip()
    post.reviewed_by = admin.id
    post.reviewed_at = utcnow()
    audit.record(
        db, admin, "admin.creator_post_reviewed", "creator_post", post.id,
        {"action": payload.action},
    )
    db.commit()
    return {"id": post.id, "status": post.status, "moderation_note": post.moderation_note}


@router.get("/creator-comments")
def creator_comments(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str = Query(default="pending_review", pattern="^(pending_review|approved|rejected)$"),
):
    rows = (
        db.query(CreatorComment, CreatorPost, CreatorProfile)
        .join(CreatorPost, CreatorPost.id == CreatorComment.post_id)
        .join(CreatorProfile, CreatorProfile.id == CreatorPost.creator_id)
        .filter(CreatorComment.status == status)
        .order_by(CreatorComment.created_at.asc())
        .limit(200)
        .all()
    )
    return [{
        "id": comment.id,
        "post_id": post.id,
        "creator_name": profile.display_name,
        "media_url": (
            f"/api/v1/admin/creator-posts/{post.id}/media"
            if post.media_storage_key else post.media_url
        ),
        "body": comment.body,
        "status": comment.status,
        "created_at": comment.created_at,
    } for comment, post, profile in rows]


@router.post("/creator-comments/{comment_id}/review")
def review_creator_comment(
    comment_id: str,
    payload: CreatorPostReviewIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    comment = db.get(CreatorComment, comment_id)
    if not comment:
        raise NotFound("Creator comment not found")
    if comment.status != "pending_review":
        raise ValidationError("This creator comment has already been reviewed")
    comment.status = "approved" if payload.action == "approve" else "rejected"
    comment.moderation_note = payload.note.strip()
    comment.reviewed_by = admin.id
    comment.reviewed_at = utcnow()
    audit.record(db, admin, "admin.creator_comment_reviewed", "creator_comment", comment.id, {
        "action": payload.action,
    })
    db.commit()
    return {"id": comment.id, "status": comment.status}


@router.get("/creator-reports")
def creator_reports(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str = Query(default="open", pattern="^(open|resolved|dismissed)$"),
):
    rows = (
        db.query(CreatorContentReport, CreatorPost, CreatorProfile)
        .join(CreatorPost, CreatorPost.id == CreatorContentReport.post_id)
        .join(CreatorProfile, CreatorProfile.id == CreatorPost.creator_id)
        .filter(CreatorContentReport.status == status)
        .order_by(CreatorContentReport.created_at.asc())
        .limit(200)
        .all()
    )
    return [{
        "id": report.id,
        "post_id": post.id,
        "creator_name": profile.display_name,
        "media_url": (
            f"/api/v1/admin/creator-posts/{post.id}/media"
            if post.media_storage_key else post.media_url
        ),
        "reason": report.reason,
        "details": report.details,
        "status": report.status,
        "created_at": report.created_at,
    } for report, post, profile in rows]


@router.post("/creator-reports/{report_id}/review")
def review_creator_report(
    report_id: str,
    payload: CreatorModerationDecisionIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    report = db.get(CreatorContentReport, report_id)
    if not report:
        raise NotFound("Creator content report not found")
    if report.status != "open":
        raise ValidationError("This report has already been reviewed")
    if payload.action == "restore":
        raise ValidationError("Reports can only be upheld or dismissed")
    report.status = "resolved" if payload.action == "uphold" else "dismissed"
    report.resolution_note = payload.note.strip()
    report.resolved_by = admin.id
    report.resolved_at = utcnow()
    if payload.action == "uphold":
        post = db.get(CreatorPost, report.post_id)
        if post and post.status == "approved":
            post.status = "rejected"
            post.moderation_note = payload.note.strip()
            post.reviewed_by = admin.id
            post.reviewed_at = utcnow()
    audit.record(db, admin, "admin.creator_report_reviewed", "creator_content_report", report.id, {
        "action": payload.action,
    })
    db.commit()
    return {"id": report.id, "status": report.status}


@router.get("/creator-appeals")
def creator_appeals(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str = Query(default="pending", pattern="^(pending|upheld|restored)$"),
):
    rows = (
        db.query(CreatorModerationAppeal, CreatorPost, CreatorProfile)
        .join(CreatorPost, CreatorPost.id == CreatorModerationAppeal.post_id)
        .join(CreatorProfile, CreatorProfile.id == CreatorModerationAppeal.creator_id)
        .filter(CreatorModerationAppeal.status == status)
        .order_by(CreatorModerationAppeal.created_at.asc())
        .limit(200)
        .all()
    )
    return [{
        "id": appeal.id,
        "post_id": post.id,
        "creator_name": profile.display_name,
        "media_url": (
            f"/api/v1/admin/creator-posts/{post.id}/media"
            if post.media_storage_key else post.media_url
        ),
        "message": appeal.message,
        "status": appeal.status,
        "created_at": appeal.created_at,
    } for appeal, post, profile in rows]


@router.post("/creator-appeals/{appeal_id}/review")
def review_creator_appeal(
    appeal_id: str,
    payload: CreatorModerationDecisionIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    appeal = db.get(CreatorModerationAppeal, appeal_id)
    if not appeal:
        raise NotFound("Creator appeal not found")
    if appeal.status != "pending":
        raise ValidationError("This appeal has already been reviewed")
    if payload.action == "dismiss":
        raise ValidationError("Appeals can only be upheld or restored")
    appeal.status = "restored" if payload.action == "restore" else "upheld"
    appeal.resolution_note = payload.note.strip()
    appeal.resolved_by = admin.id
    appeal.resolved_at = utcnow()
    if payload.action == "restore":
        post = db.get(CreatorPost, appeal.post_id)
        if post and post.status == "rejected":
            post.status = "approved"
            if post.content_type == "story":
                post.expires_at = utcnow() + timedelta(hours=24)
            post.moderation_note = payload.note.strip()
            post.reviewed_by = admin.id
            post.reviewed_at = utcnow()
    audit.record(db, admin, "admin.creator_appeal_reviewed", "creator_moderation_appeal", appeal.id, {
        "action": payload.action,
    })
    db.commit()
    return {"id": appeal.id, "status": appeal.status}


@router.get("/campaigns", response_model=Page[dict])
def campaigns(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str | None = Query(default=None, max_length=30),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(BrandCampaign)
    if status:
        query = query.filter(BrandCampaign.status == status)
    query = query.order_by(BrandCampaign.created_at.desc())
    rows, total = paginate(query, page, page_size)
    items = []
    for campaign in rows:
        seller = db.get(Seller, campaign.seller_id)
        brand = db.get(BrandAccount, campaign.brand_account_id) if campaign.brand_account_id else None
        product = db.get(Product, campaign.product_id) if campaign.product_id else None
        items.append({
            "id": campaign.id,
            "brand_account_id": campaign.brand_account_id,
            "seller_id": campaign.seller_id,
            "business_name": seller.business_name if seller else (brand.name if brand else ""),
            "product_name": product.name if product else "",
            "title": campaign.title,
            "brief": campaign.brief,
            "objective": campaign.objective,
            "placements": campaign.placements or [],
            "target_city": campaign.target_city,
            "target_category": campaign.target_category,
            "budget_paise": campaign.budget_paise,
            "starts_at": campaign.starts_at,
            "ends_at": campaign.ends_at,
            "status": campaign.status,
            "review_note": campaign.review_note,
            "created_at": campaign.created_at,
        })
    return Page[dict](
        items=items, total=total, page=page, page_size=page_size,
        pages=max(1, math.ceil(total / page_size)),
    )


@router.get("/brands", response_model=Page[dict])
def brands(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    verification_status: str | None = Query(default=None, max_length=20),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(BrandAccount)
    if verification_status:
        query = query.filter(BrandAccount.verification_status == verification_status)
    query = query.order_by(BrandAccount.created_at.desc())
    rows, total = paginate(query, page, page_size)
    items = []
    for brand in rows:
        owner = db.get(User, brand.owner_user_id)
        items.append({
            "id": brand.id,
            "name": brand.name,
            "business_type": brand.business_type,
            "website_url": brand.website_url,
            "city": brand.city,
            "registration_reference": brand.registration_reference,
            "seller_id": brand.seller_id,
            "owner_email": owner.email if owner else "",
            "verification_status": brand.verification_status,
            "verification_note": brand.verification_note,
            "created_at": brand.created_at,
        })
    return Page[dict](
        items=items, total=total, page=page, page_size=page_size,
        pages=max(1, math.ceil(total / page_size)),
    )


@router.post("/brands/{brand_account_id}/review", response_model=MessageOut)
def review_brand(
    brand_account_id: str,
    payload: BrandAccountReviewIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    brand = db.get(BrandAccount, brand_account_id)
    if not brand:
        raise NotFound("Brand account not found")
    if brand.verification_status not in ("pending", "rejected"):
        raise ValidationError("Only pending or rejected brand accounts can be reviewed")
    if payload.action == "reject" and not payload.note.strip():
        raise ValidationError("A rejection reason is required")
    if payload.action == "verify":
        if brand.seller_id:
            seller = db.get(Seller, brand.seller_id)
            if not seller or seller.verification_status != "verified":
                raise ValidationError("Complete Seller verification before enabling Brand advertising")
        elif not brand.registration_reference.strip():
            raise ValidationError("A business registration reference is required before verification")
    brand.verification_status = "verified" if payload.action == "verify" else "rejected"
    brand.verification_note = payload.note.strip()
    brand.verified_by = admin.id if payload.action == "verify" else None
    brand.verified_at = utcnow() if payload.action == "verify" else None
    audit.record(db, admin, f"brand.{brand.verification_status}", "brand_account", brand.id, {
        "note": payload.note.strip(),
    })
    db.commit()
    return MessageOut(message=f"Brand {brand.verification_status}")


@router.post("/campaigns/{campaign_id}/review", response_model=MessageOut)
def review_campaign(
    campaign_id: str,
    payload: CampaignReviewIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    campaign = db.get(BrandCampaign, campaign_id)
    if not campaign:
        raise NotFound("Campaign not found")
    if campaign.status != "pending_review":
        raise ValidationError("Only campaigns pending review can be decided")
    if payload.action == "reject" and not payload.note.strip():
        raise ValidationError("A rejection reason is required")
    campaign.status = "approved" if payload.action == "approve" else "rejected"
    campaign.review_note = payload.note.strip()
    campaign.reviewed_by = admin.id
    campaign.reviewed_at = utcnow()
    audit.record(db, admin, f"campaign.{campaign.status}", "brand_campaign", campaign.id, {
        "note": payload.note.strip(),
    })
    db.commit()
    return MessageOut(message=f"Campaign {campaign.status}")


@router.get("/stats", response_model=AdminStatsOut)
def stats(_admin: CurrentAdmin, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    last_week = now - timedelta(days=7)
    confirmed_statuses = ("confirmed", "shipped", "delivered")
    website_orders = db.query(Order).filter(Order.source == "website")
    external_referrals = db.query(ExternalCheckoutReferral)
    return AdminStatsOut(
        users=db.query(User).count(),
        sellers=db.query(Seller).count(),
        verified_sellers=db.query(Seller).filter(Seller.verification_status == "verified").count(),
        products=db.query(Product).count(),
        active_products=db.query(Product).filter(Product.status == "active").count(),
        checkout_products=db.query(Product)
        .filter(
            Product.seller_id.in_(
                db.query(SellerWebsite.seller_id).filter(
                    SellerWebsite.status == "published",
                    SellerWebsite.accept_orders.is_(True),
                )
            )
        )
        .count(),
        enquiries=db.query(Enquiry).count(),
        enquiries_last_7_days=db.query(Enquiry).filter(Enquiry.created_at >= last_week).count(),
        website_orders=website_orders.count(),
        website_orders_last_7_days=website_orders.filter(Order.placed_at >= last_week).count(),
        website_gmv_paise=int(
            website_orders.filter(Order.status != "cancelled")
            .with_entities(func.coalesce(func.sum(Order.total_paise), 0))
            .scalar()
        ),
        external_referrals=external_referrals.count(),
        external_referrals_last_7_days=external_referrals.filter(
            ExternalCheckoutReferral.created_at >= last_week
        ).count(),
        external_confirmed=external_referrals.filter(
            ExternalCheckoutReferral.status.in_(confirmed_statuses)
        ).count(),
        external_gmv_paise=int(
            external_referrals.filter(ExternalCheckoutReferral.status.in_(confirmed_statuses))
            .with_entities(func.coalesce(func.sum(ExternalCheckoutReferral.total_paise), 0))
            .scalar()
        ),
        external_failed=external_referrals.filter(
            ExternalCheckoutReferral.status.in_(("failed", "cancelled", "expired"))
        ).count(),
        open_reports=db.query(Report).filter(Report.status == "open").count(),
        pending_verifications=db.query(VerificationRequest).filter(VerificationRequest.status == "pending").count(),
        under_review_products=db.query(Product).filter(Product.status == "under_review").count(),
        apps=db.query(App).count(),
        pending_apps=db.query(App).filter(App.status == "pending").count(),
    )


@router.get("/categories", response_model=list[CategoryOut])
def categories(_admin: CurrentAdmin, db: Session = Depends(get_db)):
    rows = db.query(Category).order_by(Category.sort_order, Category.name).all()
    return [CategoryOut.model_validate(c) for c in rows]


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(payload: CategoryCreateIn, admin: CurrentAdmin, db: Session = Depends(get_db)):
    category = Category(
        name=payload.name.strip(),
        slug=unique_slug(db, Category, payload.name),
        description=payload.description.strip(),
        icon=payload.icon.strip(),
        parent_id=payload.parent_id,
        sort_order=payload.sort_order,
    )
    db.add(category)
    audit.record(db, admin, "admin.category_created", "category", category.id, {"name": category.name})
    db.commit()
    db.refresh(category)
    return CategoryOut.model_validate(category)


@router.patch("/categories/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: str, payload: CategoryUpdateIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    category = db.get(Category, category_id)
    if not category:
        raise NotFound("Category not found")
    data = payload.model_dump(exclude_unset=True)
    if "name" in data and data["name"]:
        name = data["name"].strip()
        if name != category.name:
            category.name = name
            category.slug = unique_slug(db, Category, name, exclude_id=category.id)
    for field in ("description", "icon", "parent_id", "sort_order", "is_active"):
        if field in data:
            setattr(category, field, data[field])
    audit.record(db, admin, "admin.category_updated", "category", category.id, {"fields": sorted(data)})
    db.commit()
    db.refresh(category)
    return CategoryOut.model_validate(category)


@router.delete("/categories/{category_id}", response_model=MessageOut)
def deactivate_category(category_id: str, admin: CurrentAdmin, db: Session = Depends(get_db)):
    category = db.get(Category, category_id)
    if not category:
        raise NotFound("Category not found")
    category.is_active = False
    audit.record(db, admin, "admin.category_deactivated", "category", category.id)
    db.commit()
    return MessageOut(message="Category deactivated")


@router.get("/users", response_model=Page[dict])
def users(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    q: str | None = Query(default=None, max_length=120),
    role: str | None = Query(default=None, max_length=20),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(User)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(or_(User.email.ilike(like), User.name.ilike(like), User.phone.ilike(like)))
    if role:
        query = query.filter(User.role == role)
    query = query.order_by(User.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for user in rows:
        seller = db.query(Seller).filter(Seller.user_id == user.id).first()
        items.append(
            {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "phone": user.phone,
                "role": user.role,
                "is_active": user.is_active,
                "created_at": user.created_at,
                "business_name": seller.business_name if seller else "",
                "seller_status": seller.status if seller else "",
            }
        )
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.get("/sellers", response_model=Page[dict])
def sellers(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    q: str | None = Query(default=None, max_length=120),
    status: str | None = Query(default=None, max_length=20),
    verification_status: str | None = Query(default=None, max_length=20),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(Seller)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(
            or_(Seller.business_name.ilike(like), Seller.city.ilike(like), Seller.slug.ilike(like))
        )
    if status:
        query = query.filter(Seller.status == status)
    if verification_status:
        query = query.filter(Seller.verification_status == verification_status)
    query = query.order_by(Seller.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for seller in rows:
        website = db.query(SellerWebsite).filter(SellerWebsite.seller_id == seller.id).first()
        items.append(
            {
                "id": seller.id,
                "slug": seller.slug,
                "business_name": seller.business_name,
                "owner_name": seller.owner_name,
                "seller_type": seller.seller_type,
                "city": seller.city,
                "verification_status": seller.verification_status,
                "status": seller.status,
                "total_enquiries": seller.total_enquiries,
                "response_rate": seller.response_rate,
                "plan": seller.plan,
                "is_sponsored": seller.is_sponsored,
                "created_at": seller.created_at,
                "website_slug": website.slug if website else "",
                "website_url": seller.website_url,
                "website_status": website.status if website else "",
                "website_mode": website.mode if website else "",
                "website_checkout_label": website.checkout_label if website else "",
                "product_count": db.query(Product).filter(Product.seller_id == seller.id).count(),
                "open_reports": db.query(Report)
                .filter(Report.target_type == "seller", Report.target_id == seller.id, Report.status == "open")
                .count(),
            }
        )
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.post("/sellers/{seller_id}/status", response_model=MessageOut)
def set_seller_status(
    seller_id: str, payload: SellerStatusIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    seller = db.get(Seller, seller_id)
    if not seller:
        raise NotFound("Seller not found")
    seller.status = payload.status
    notify(
        db,
        seller.user_id,
        "seller.status_changed",
        "Your shop status changed",
        f"MinuteWay set your shop to {payload.status}. {payload.reason}".strip(),
        "/seller/profile",
    )
    audit.record(db, admin, "admin.seller_status", "seller", seller.id, {"status": payload.status, "reason": payload.reason})
    db.commit()
    return MessageOut(message=f"Seller set to {payload.status}")


@router.post("/sellers/{seller_id}/plan", response_model=MessageOut)
def set_seller_plan(
    seller_id: str, payload: SellerPlanIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    seller = db.get(Seller, seller_id)
    if not seller:
        raise NotFound("Seller not found")
    seller.plan = payload.plan
    seller.is_sponsored = payload.is_sponsored
    seller.sponsored_until = payload.sponsored_until
    audit.record(
        db, admin, "admin.seller_plan_changed", "seller", seller.id,
        {"plan": payload.plan, "is_sponsored": payload.is_sponsored},
    )
    db.commit()
    return MessageOut(message="Seller plan and sponsorship updated")


@router.post("/products/{product_id}/sponsor", response_model=MessageOut)
def sponsor_product(
    product_id: str, payload: ProductSponsorIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    if not product:
        raise NotFound("Product not found")
    product.is_sponsored = payload.is_sponsored
    product.sponsored_until = payload.sponsored_until
    audit.record(
        db, admin, "admin.product_sponsorship_changed", "product", product.id,
        {"is_sponsored": payload.is_sponsored},
    )
    db.commit()
    return MessageOut(message="Product sponsorship updated")


@router.get("/verifications", response_model=Page[dict])
def verifications(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str | None = Query(default=None, max_length=20),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(VerificationRequest, Seller).join(Seller, Seller.id == VerificationRequest.seller_id)
    if status:
        query = query.filter(VerificationRequest.status == status)
    query = query.order_by(VerificationRequest.submitted_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for request, seller in rows:
        data = VerificationOut.model_validate(request).model_dump()
        data["business_name"] = seller.business_name
        data["seller_slug"] = seller.slug
        data["seller_verification_status"] = seller.verification_status
        items.append(data)
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.post("/verifications/{request_id}/decision", response_model=VerificationOut)
def verification_decision(
    request_id: str,
    payload: VerificationDecisionIn,
    admin: CurrentAdmin,
    db: Session = Depends(get_db),
):
    request = db.get(VerificationRequest, request_id)
    if not request:
        raise NotFound("Verification request not found")
    if request.status != "pending":
        raise ValidationError("This request has already been reviewed")
    seller = db.get(Seller, request.seller_id)
    if not seller:
        raise NotFound("Seller not found")
    request.status = "approved" if payload.action == "approve" else "rejected"
    request.reviewer_id = admin.id
    request.reviewed_at = utcnow()
    if payload.action == "approve":
        seller.verification_status = "verified"
        request.rejection_reason = ""
        body = "Your business verification was approved."
    else:
        seller.verification_status = "rejected"
        request.rejection_reason = payload.reason.strip() or "Documents did not meet our requirements."
        body = f"Your verification was rejected: {request.rejection_reason}"
    record_seller_verification(db, seller, request.id, request.status, admin.id)
    notify(db, seller.user_id, "verification.reviewed", "Verification decision", body, "/seller/verification")
    audit.record(
        db, admin, "admin.verification_decision", "verification", request.id,
        {"action": payload.action, "reason": payload.reason},
    )
    db.commit()
    return VerificationOut.model_validate(request)


@router.get("/reports", response_model=Page[ReportOut])
def reports(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str | None = Query(default=None, max_length=20),
    target_type: str | None = Query(default=None, max_length=20),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(Report)
    if status:
        query = query.filter(Report.status == status)
    if target_type:
        query = query.filter(Report.target_type == target_type)
    query = query.order_by(Report.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    return Page[ReportOut](
        items=[ReportOut.model_validate(r) for r in rows],
        total=total, page=page, page_size=page_size, pages=pages,
    )


@router.post("/reports/{report_id}/resolve", response_model=ReportOut)
def resolve_report(
    report_id: str, payload: ReportResolveIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    report = db.get(Report, report_id)
    if not report:
        raise NotFound("Report not found")
    report.status = "resolved" if payload.action == "resolve" else "dismissed"
    report.resolution_note = payload.note.strip()
    report.resolved_by = admin.id
    report.resolved_at = utcnow()
    if report.reporter_user_id and payload.action == "resolve":
        notify(
            db, report.reporter_user_id, "report.resolved", "Your report was reviewed",
            "Thank you. Our moderation team has taken action.", "/",
        )
    audit.record(db, admin, "admin.report_resolved", "report", report.id, {"action": payload.action})
    db.commit()
    return ReportOut.model_validate(report)


@router.get("/products", response_model=Page[dict])
def moderation_products(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str | None = Query(default=None, max_length=20),
    q: str | None = Query(default=None, max_length=120),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(Product, Seller).join(Seller, Seller.id == Product.seller_id)
    if status:
        query = query.filter(Product.status == status)
    if q:
        query = query.filter(Product.name.ilike(f"%{q.strip()}%"))
    query = query.order_by(Product.updated_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for product, seller in rows:
        items.append(
            {
                "id": product.id,
                "name": product.name,
                "status": product.status,
                "price_paise": product.price_paise,
                "seller_id": seller.id,
                "business_name": seller.business_name,
                "city": product.city,
                "is_sponsored": product.is_sponsored,
                "created_at": product.created_at,
                "open_reports": db.query(Report)
                .filter(Report.target_type == "product", Report.target_id == product.id, Report.status == "open")
                .count(),
            }
        )
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.post("/products/{product_id}/moderate", response_model=MessageOut)
def moderate_product(
    product_id: str, payload: ProductModerateIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    if not product:
        raise NotFound("Product not found")
    if payload.action == "approve":
        product.status = "active"
        body = f"Your listing '{product.name}' is now live."
    else:
        product.status = "archived"
        body = f"Your listing '{product.name}' was removed: {payload.reason or 'policy review'}."
    seller = db.get(Seller, product.seller_id)
    if seller:
        notify(db, seller.user_id, "product.moderated", "Listing moderation", body, "/seller/products")
    audit.record(
        db, admin, "admin.product_moderated", "product", product.id,
        {"action": payload.action, "reason": payload.reason},
    )
    db.commit()
    return MessageOut(message=f"Product {product.status}")


@router.get("/apps", response_model=Page[AppOut])
def apps(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str | None = Query(default=None, max_length=20),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(App)
    if status:
        query = query.filter(App.status == status)
    query = query.order_by(App.updated_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    return Page[AppOut](
        items=[AppOut.model_validate(a) for a in rows],
        total=total, page=page, page_size=page_size, pages=pages,
    )


@router.post("/apps/{app_id}/review", response_model=AppOut)
def review_app(
    app_id: str, payload: AppReviewIn, admin: CurrentAdmin, db: Session = Depends(get_db)
):
    app = db.get(App, app_id)
    if not app:
        raise NotFound("App not found")
    if payload.action == "approve":
        app.status = "approved"
        app.rejection_reason = ""
        body = f"Your app '{app.name}' was approved and is now in the marketplace."
    elif payload.action == "reject":
        app.status = "rejected"
        app.rejection_reason = payload.reason.strip() or "Did not meet marketplace requirements."
        body = f"Your app '{app.name}' was rejected: {app.rejection_reason}"
    else:
        app.status = "suspended"
        app.rejection_reason = payload.reason.strip()
        body = f"Your app '{app.name}' was suspended: {app.rejection_reason}"
    app.reviewed_by = admin.id
    app.reviewed_at = utcnow()
    notify(db, app.developer_user_id, "app.reviewed", "App review decision", body, "/developer/apps")
    audit.record(
        db, admin, "admin.app_reviewed", "app", app.id,
        {"action": payload.action, "reason": payload.reason},
    )
    db.commit()
    return AppOut.model_validate(app)


@router.get("/trust", response_model=Page[TrustRecordOut])
def trust_records(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    subject_type: str | None = Query(default=None, max_length=30),
    status: str | None = Query(default=None, max_length=20),
    seller_id: str | None = Query(default=None, max_length=36),
    q: str | None = Query(default=None, max_length=120),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(TrustRecord)
    if subject_type:
        query = query.filter(TrustRecord.subject_type == subject_type)
    if status:
        query = query.filter(TrustRecord.status == status)
    if seller_id:
        query = query.filter(TrustRecord.seller_id == seller_id)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(
            or_(
                TrustRecord.title.ilike(like),
                TrustRecord.summary.ilike(like),
                TrustRecord.public_id.ilike(like),
                TrustRecord.subject_id.ilike(like),
            )
        )
    query = query.order_by(TrustRecord.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    return Page[TrustRecordOut](
        items=[TrustRecordOut.model_validate(row) for row in rows],
        total=total, page=page, page_size=page_size, pages=pages,
    )


@router.get("/trust/summary")
def trust_summary(_admin: CurrentAdmin, db: Session = Depends(get_db)):
    by_status = dict(
        db.query(TrustRecord.status, func.count(TrustRecord.id))
        .group_by(TrustRecord.status)
        .all()
    )
    by_type = dict(
        db.query(TrustRecord.subject_type, func.count(TrustRecord.id))
        .group_by(TrustRecord.subject_type)
        .all()
    )
    return {
        "records": sum(by_status.values()),
        "by_status": by_status,
        "by_subject_type": by_type,
        "warranties": db.query(WarrantyRegistration).count(),
        "verified_sellers": db.query(Seller).filter(Seller.verification_status == "verified").count(),
    }


@router.get("/apps/{app_id}/installations")
def app_installations(app_id: str, _admin: CurrentAdmin, db: Session = Depends(get_db)):
    app = db.get(App, app_id)
    if not app:
        raise NotFound("App not found")
    rows = (
        db.query(AppInstallation)
        .filter(AppInstallation.app_id == app_id)
        .order_by(AppInstallation.installed_at.desc())
        .all()
    )
    return {
        "app_id": app.id,
        "app_name": app.name,
        "installations": [
            {
                "id": row.id,
                "seller_id": row.seller_id,
                "status": row.status,
                "enabled": row.enabled,
                "version": row.installed_version,
                "last_error": row.last_error,
                "installed_at": row.installed_at,
            }
            for row in rows
        ],
    }


@router.get("/enquiries", response_model=Page[dict])
def enquiries(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    status: str | None = Query(default=None, max_length=30),
    enquiry_type: str | None = Query(default=None, max_length=30),
    q: str | None = Query(default=None, max_length=120),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(Enquiry, Seller, User).join(Seller, Seller.id == Enquiry.seller_id).join(User, User.id == Enquiry.customer_id)
    if status:
        query = query.filter(Enquiry.status == status)
    if enquiry_type:
        query = query.filter(Enquiry.enquiry_type == enquiry_type)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(or_(Enquiry.number.ilike(like), Enquiry.contact_name.ilike(like), Seller.business_name.ilike(like)))
    query = query.order_by(Enquiry.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for enquiry, seller, customer in rows:
        items.append({
            "id": enquiry.id,
            "number": enquiry.number,
            "status": enquiry.status,
            "enquiry_type": enquiry.enquiry_type,
            "buyer_type": enquiry.buyer_type,
            "contact_name": enquiry.contact_name,
            "contact_email": enquiry.contact_email,
            "company_name": enquiry.company_name,
            "seller_id": seller.id,
            "business_name": seller.business_name,
            "customer_id": customer.id,
            "customer_email": customer.email,
            "estimated_total_paise": enquiry.estimated_total_paise,
            "created_at": enquiry.created_at,
        })
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.get("/integrations", response_model=Page[dict])
def integrations(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    provider: str | None = Query(default=None, max_length=30),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
):
    query = db.query(IntegrationConnection, Seller).join(Seller, Seller.id == IntegrationConnection.seller_id)
    if provider:
        query = query.filter(IntegrationConnection.provider == provider)
    query = query.order_by(IntegrationConnection.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for connection, seller in rows:
        items.append({
            "id": connection.id,
            "provider": connection.provider,
            "name": connection.name,
            "base_url": connection.base_url,
            "status": connection.status,
            "sync_status": connection.sync_status,
            "last_synced_at": connection.last_synced_at,
            "last_error": connection.last_error,
            "seller_id": seller.id,
            "business_name": seller.business_name,
            "mapped_products": db.query(IntegrationProductMap).filter(IntegrationProductMap.integration_id == connection.id).count(),
            "leads": db.query(IntegrationLead).filter(IntegrationLead.integration_id == connection.id).count(),
            "created_at": connection.created_at,
        })
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.get("/audit-logs", response_model=Page[dict])
def audit_logs(
    _admin: CurrentAdmin,
    db: Session = Depends(get_db),
    action: str | None = Query(default=None, max_length=80),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))
    query = query.order_by(AuditLog.created_at.desc())
    rows, total = paginate(query, page, page_size)
    pages = max(1, math.ceil(total / page_size))
    items = []
    for row in rows:
        actor = db.get(User, row.actor_user_id) if row.actor_user_id else None
        items.append(
            {
                "id": row.id,
                "action": row.action,
                "target_type": row.target_type,
                "target_id": row.target_id,
                "meta": row.meta,
                "ip": row.ip,
                "created_at": row.created_at,
                "actor_email": actor.email if actor else "system",
            }
        )
    return Page[dict](items=items, total=total, page=page, page_size=page_size, pages=pages)
