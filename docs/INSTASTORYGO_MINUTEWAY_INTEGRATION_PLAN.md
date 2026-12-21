# InstaStoryGo → MinuteWay Integration Plan (Corrected)

> **Status:** Updated to match the implemented collaboration MVP. The migration is
> additive and has not been applied to production. See
> [`MINUTEWAY_BUSINESS_BRAND_COLLABORATION_ARCHITECTURE.md`](MINUTEWAY_BUSINESS_BRAND_COLLABORATION_ARCHITECTURE.md)
> for the full product architecture, workflow, entity relationships, testing and
> outstanding decisions.

## Product boundary

MinuteWay remains the source of truth for users, seller/business identities, products,
catalogues, stores, enquiries, orders, campaigns and collaborations. The product has
three workspaces: Seller, Brand and Creator. Brand has a separate login/register entry
and may exist without a Seller; linked Brand accounts select the existing Seller,
Store and Product records. The Creator Social Platform is a MinuteWay roadmap phase,
not an InstaStoryGo app to copy. Never create duplicate identities or commerce records.

## Confirmed MinuteWay baseline

MinuteWay uses FastAPI, SQLAlchemy, Alembic and a React/TypeScript frontend. Existing
features include shared user authentication, seller/business profiles, product and
catalogue management, public discovery/business pages, customer enquiries and quotes,
optional seller websites, checkout/order/inventory/tracking, seller order management,
an app marketplace, API keys/webhooks and storefront analytics.

Current `User.role` remains exclusive (`customer`, `seller`, `developer`, `admin`).
`CreatorProfile`, `BrandAccount` and `BrandMembership` attach capabilities to the same
MinuteWay User rather than creating duplicate authentication. A BrandAccount can
optionally link one Seller. Current work includes brand registration/verification,
shared campaigns, applications/invitations, agreements, manual payment status,
deliverables, admin review, approved promotions and initial workspaces. Instagram
OAuth, verified audience metrics, creator payouts, campaign analytics and attribution
are not implemented.
Marketplace app OAuth client registration exists, but no authorization-code exchange.
Order payment status/manual reporting exists; MinuteWay does not currently collect
commerce payments or issue creator payouts.

## Confirmed InstaStoryGo references

Reuse selectively, after security adaptation:

- `app/providers/instagram_login.py`: official Instagram Login authorization-code
  exchange, authorized-account profile/media retrieval and refresh operation.
- `app/providers/unified_login.py`: Unified Login with shared/assigned-account scope.
- `app/providers/graph.py`: Business Discovery for eligible public professional
  accounts under a separate Facebook Login setup.
- `app/providers/base.py`, `normalize.py`, `errors.py`: provider contracts, safe
  normalization, missing-value handling and typed errors.
- `app/social.py` and the Instagram routes in `app/webapp.py`: per-owner account/state/
  token lifecycle, expiry/revocation/disconnect and sync patterns.
- `app/evidence.py`: source-labelled metric provenance pattern.

Instagram Login is limited to the authorizing professional account; Unified Login is
limited to assigned accounts; Business Discovery is limited to eligible public
Business/Creator accounts and supported fields. The providers return no Stories or
Highlights. Do not claim access to all accounts, arbitrary Reels or unsupported
insights. Verify current Meta version, app review, scopes and account eligibility before
implementation.

## Recommendation

Adapt a small server-side provider/service layer into MinuteWay's FastAPI backend.
MinuteWay's frontend must call only MinuteWay APIs. This is safer and simpler than
running InstaStoryGo as a separate user-facing service: its own users/sessions, IDs,
creator/brand/campaign/payment tables, SQLite stores and Jinja UI would introduce a
second identity and authorization boundary. Do not merge the applications.

Preserve one MinuteWay `User`; creator profiles and Brand memberships link to that
user. Do not make `creator` or `brand` another exclusive role. Keep commerce ownership
in the existing `Seller`; BrandAccount may link to it or represent a verified external
business without a Seller. Seller-linked campaigns are the same BrandCampaign and
Collaboration records; enforce BrandMembership roles and Seller/product ownership.

## Security and scope

- Never scrape Instagram. Use only supported official Meta APIs and approved scopes.
- Store tokens server-side, encrypted with a dedicated managed/rotatable key; never
  expose tokens to browser JavaScript, URLs, logs, analytics or API responses.
- InstaStoryGo's social store has useful encrypted, per-owner token patterns but uses a
  key derived from the app secret/development fallback; do not copy this key strategy.
  Its `app/tokens.py` is a global unencrypted single-token store and is unsuitable.
- Bind OAuth state to the signed-in MinuteWay user/profile, consume it once, enforce
  expiration and owner match, and use an HTTPS configured callback allowlist. Do not
  trust request Host or arbitrary return URLs.
- Preserve explicit connected/expired/revoked/error states; stop sync on auth revocation
  and require reconnection. Revalidate token transport because some reference helpers
  place tokens in query parameters.
- Validate submitted external content URLs by scheme/host/platform pattern. Submission
  is not approval; display only active, approved promotions. Do not server-fetch
  arbitrary user URLs, accept arbitrary embed HTML, or expose unapproved content.
- Enforce tenant and creator ownership across all data and APIs.

## MinuteWay workflow and records

Seller registers and manages its existing business page/products → seller searches
creator profiles and rates → campaign/invitation → creator accepts and agrees terms →
creator publishes and submits external URL/evidence → business reviews and approves or
rejects → payment status/reference is recorded → seller attaches approved content to
its existing business page or product → customers enquire/order through existing
MinuteWay flows.

Keep existing canonical `User`, `Seller`, `Product`, `Catalogue`, `Enquiry`, `Order` and
storefront data. Implemented additive records are CreatorProfile, BrandCampaign,
Collaboration, CollaborationDeliverable and ApprovedPromotion. Collaboration stores
manual agreement/payment fields. Optional social connection, normalized metric
provenance, payment ledger and promotion analytics remain future work. Link campaigns
to existing Seller and promotions to existing Seller/optional Product; do not
duplicate users, products, storefronts, enquiries or orders.

Payments should initially be auditable status/reference records only. InstaStoryGo
collaboration payment rows are manual records, and its Razorpay code covers its own
subscriptions—not MinuteWay creator settlement. Actual collection, escrow, split
payments or payouts require separate provider, compliance, dispute and settlement
decisions.

## Implemented and proposed files

Implemented files include `backend/app/models/entities.py`,
`backend/app/models/__init__.py`, `backend/app/schemas/models.py`,
`backend/alembic/versions/collab001_brand_creator_collaboration.py`,
`backend/app/api/v1/collaboration.py`, `backend/app/api/v1/admin.py`,
`backend/app/api/v1/router.py`, `backend/app/services/serializers.py`,
`backend/app/services/website.py`, and `backend/tests/test_collaboration.py`.
Frontend integration is in `frontend/src/App.tsx`,
`frontend/src/components/Layout.tsx`, `frontend/src/components/WebsiteView.tsx`,
`frontend/src/lib/types.ts`, `frontend/src/pages/customer/Discover.tsx`,
`frontend/src/pages/customer/ProductDetail.tsx`,
`frontend/src/pages/customer/CreatorCollaboration.tsx`,
`frontend/src/pages/seller/BrandCollaboration.tsx`, and
`frontend/src/pages/admin/Campaigns.tsx`.

Future Meta work may add `backend/app/api/v1/instagram.py`, provider/service and
token-vault modules, settings, and dedicated OAuth/security tests. Analytics,
attribution and offers/discounts require separate domain decisions and files.

Do not deploy or transplant InstaStoryGo `app/accounts.py`, `app/market.py`, its
creator/brand/campaign/payment data, Jinja templates, social feed, billing, AI,
notifications, or global token store. InstaStoryGo files are reference material only.

## Phases and tests

1. **Unified Brand/Seller workspaces — in progress:** separate Brand login/register,
   optional Seller link, external Brand verification, shared campaigns and links to
   existing products/stores. Complete team access, campaign preview/edit, full
   audience controls and seller reporting before calling this phase done.
2. **Creator Social Workspace — not implemented:** build feed/posts/Reels/Stories,
   profile/media handling, moderation, reporting, privacy and content-rights flows.
3. **Creator discovery/collaboration — partial foundation:** complete creator detail,
   platform/rate-card support, revisions/resubmissions and eligible provider-backed
   account connections.
4. **Discover and Offers — partial foundation:** add canonical valid offers and
   dedicated customer discovery sections while retaining visible sponsored labels.
5. **Product pages and storefront content — partial foundation:** link approved
   content to the actual MinuteWay creator profile and supported video playback.
6. **Attribution and analytics — not implemented:** connect consent-aware campaign
   events to canonical MinuteWay enquiry/order records, labelling measured vs estimated.
7. **AI matching and advanced advertising — not implemented:** add explainable
   recommendations only with explicit confirmation; design actual billing separately.
8. **Before production:** review access controls, URL validation, sponsorship
   disclosures, moderation/takedown and lifecycle handling; stage and test the additive
   migration and rollback.
9. Implement Meta only after approved use-case/scopes and account eligibility are
   confirmed; use server-side OAuth, owner-bound state, managed encryption, refresh,
   revocation and provenance.

Test capability combinations, tenant isolation, workflow transitions/idempotency,
URL safety, approved-only publication, OAuth replay/expiry/owner mismatch/disconnect/
refresh/revocation, encrypted token handling, provider errors/provenance, payment-state
vs actual settlement, attribution privacy, and regressions in products/catalogues,
enquiries/quotes, checkout, inventory, orders and tracking. Production requires HTTPS,
secure cookies, fixed callback allowlist, managed token-encryption key, Meta-approved
scopes, rate limits, secret-safe logs, audit, retention/deletion and rollback plans.

## Decisions confirmed and still open

Confirmed: both applications and direct invitations; manual payment status only; city
targeting from user-provided location rather than device geolocation; admin review
before campaign activation; existing MinuteWay identity and business/product records;
separate Seller and Brand entry points; external Brand accounts without Seller. Still
open: business staff membership, disclosure and takedown policy, verified
audience requirements, Meta use case/scopes, discount/affiliate requirements,
attribution/privacy policy, and any future payment settlement model.
