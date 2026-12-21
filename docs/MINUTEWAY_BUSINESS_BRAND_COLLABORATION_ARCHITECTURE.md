# MinuteWay Business Commerce + Brand Collaboration Architecture

## Current implementation status

The confirmed target is three connected experiences in one MinuteWay ecosystem:
Seller Commerce, Brand Advertising and Creator Social/Collaboration. Seller and Brand
have separate entry points and workspaces, but not duplicate user identities. A
business can hold both capabilities; a verified Brand can exist without a Seller
store. Creator access remains a separate capability on the shared MinuteWay identity.
Products, stores, campaigns, collaborations, enquiries and orders remain canonical
records in MinuteWay.

The current worktree contains Phase 1 foundations, Phase 2 Creator Social local
acceptance complete, and the collaboration MVP: BrandAccount and membership records, a dedicated Brand login/registration entry,
an external-brand verification queue, seller-linked Brand accounts, shared campaigns,
store/product selection, separated budget fields, campaign moderation, creator
discovery and collaboration workflows. Phase 2 now supports creator workspace
registration via the shared customer identity, profiles, profile discoverability,
private creator media uploads and playback, interaction/moderation APIs, responsive
Creator home/portfolio pages and an optional server-side OAuth foundation. Browser
acceptance verified public/follower/owner/non-follower/blocked media access, image and
video upload/playback, interactions, reporting, blocking, appeal/restore, moderation and
mobile Creator/admin views. Backend tests (58), frontend tests (2) and TypeScript/build
pass. OAuth is not connected because Meta credentials, permissions and KMS are absent.
Offers, campaign attribution, product-page creator video integration and AI matching
remain unimplemented. Phase 3 now includes an API/UI deliverable revision request and
resubmission flow with append-only version lineage; its targeted API tests pass, while
browser acceptance and broader Phase 3 scope remain. The `creator001`, `creator002`
and `collab002` migrations are applied only to the isolated development DB. The phased
checklist and detailed acceptance gaps are in
`docs/UNIFIED_COMMERCE_BRAND_CREATOR_GAP_ANALYSIS.md`.
The persistent execution checklist is `docs/MINUTEWAY_IMPLEMENTATION_PROGRESS.md`.

## 1. Corrected product vision

MinuteWay is one platform with three connected experiences:

- **Seller Platform:** existing seller authentication and commerce dashboard, with
  optional seller-side campaign results and product promotion management.
- **Brand Platform:** separate Brand login/registration entry and marketing workspace
  for brand verification, ads, creator discovery, campaigns and analytics.
- **Creator Platform:** separate creator workspace for social publishing/discovery and
  brand collaboration.

These are workspace boundaries, not separate identity or commerce systems. Reuse the
same MinuteWay `User`; associate capabilities through authorized memberships. A
`BrandAccount` can optionally link one existing `Seller`. Linked brands select the
same Seller, Store and Product records; external brands have no Seller link and cannot
invent MinuteWay product ownership. Campaigns and collaborations have one canonical
record, visible in each workspace only to authorized members.

## 2. Current architecture

### MinuteWay

- `backend/`: FastAPI, SQLAlchemy 2, Alembic, SQLite development and PostgreSQL
  production. Versioned routes are registered by `backend/app/api/v1/router.py`.
- `frontend/`: React 18, TypeScript, Vite. `frontend/src/App.tsx` provides customer,
  seller, admin, and developer experiences;   `components/Layout.tsx` owns the separate Seller, Brand and Creator shells.
- `User` in `backend/app/models/entities.py` owns authentication; password hashing is
  Argon2, JWT uses an HttpOnly cookie and unsafe cookie-auth requests use CSRF. Current
  single role values are `customer`, `seller`, `developer`, `admin`. Creator registration
  uses the existing `customer` identity and creates a `CreatorProfile`; it does not add
  a mutually exclusive Creator role. `Seller.user_id` is unique, so current seller
  ownership is one user per business.
- Existing business/commerce entities include `Seller`, `Product`, variants, images,
  `Catalogue`, `CatalogueItem`, `Enquiry`, `Quotation`, `SellerWebsite`, `Order`,
  external-checkout referrals, and event records.
- `public.py` serves discovery. Seller operations are divided among `seller_core.py`,
  `seller_enquiries.py`, `seller_website.py`, and `seller_commerce.py`. A public seller
  profile and optional published seller site are distinct routes/surfaces.
- App marketplace includes `App`, `AppInstallation`, `OAuthClient`, API keys and
  webhooks. Client registration exists, but an authorization-code token exchange does
  not. Additive collaboration entities are now defined in
  `backend/app/models/entities.py` and migrated in
  `backend/alembic/versions/collab001_brand_creator_collaboration.py`. There is no
  Instagram connection/token entity or creator payout system.

### InstaStoryGo

- `app/main.py` and `app/providers/` provide public Instagram profile/media lookup.
  Providers include Instagram Login, Unified Login, Facebook Login Business Discovery,
  and an opt-in licensed-provider contract.
- `app/accounts.py` and `app/market.py` implement a separate SQLite identity system and
  creator, brand, campaign, application, collaboration, deliverable, payment and
  shortlist tables.
- `app/webapp.py` provides a separate Jinja creator/brand collaboration app.
  `app/social.py` is an additional per-owner Instagram connection store with OAuth
  states, token ciphertext, expiry and revocation. `app/evidence.py` stores
  source-labelled metric snapshots/media.
- `app/tokens.py` is a distinct single-account token store for the public lookup
  providers; it is not the multi-owner social-token store.

## 3. Business Commerce architecture and existing capabilities

MinuteWay already provides business registration/onboarding, seller-owned business
profiles, public discovery, product/variant/image management, catalogues, customer
enquiries, quotations and messages, seller verification/moderation, optional seller
websites, website checkout, inventory, order tracking and a seller order dashboard.
The website's public payload is built from existing `Seller` and `Product` records;
it is not a second product catalogue.

Important payment boundary: MinuteWay records order payment state and supports COD,
manual seller status updates and authenticated external supplier order events. It does
not currently capture customer commerce payments or provide creator payouts. External
supplier referrals/events are not creator payments. The marketplace remains
discovery/enquiry oriented; purchases continue through the existing seller website or
seller checkout handoff.

## 4. Brand Platform architecture

The Brand Platform has `/brand/login`, `/brand/register` and a dedicated workspace.
Existing sellers are connected to one unique linked BrandAccount; brand-only users can
register without a Seller. `BrandMembership` grants access to the existing MinuteWay
User, and owner/admin/campaign-manager/analyst roles are checked on Brand routes.
External accounts require an admin verification decision before campaign creation.
Linked accounts use the existing Seller verification state and select the canonical
SellerWebsite and Product records. `BrandCampaign` and Collaboration rows are shared
with the seller workspace rather than copied. Advertising spend and creator/affiliate
budgets have separate fields; actual collection and payouts are not implemented.

## 5. Creator Platform

The Creator Social foundation provides `/creator/login` and `/creator/register` as
separate workspace entry points backed by the shared MinuteWay User identity (the
same user may be a seller/customer and creator). `CreatorProfile` owns profile data and
discovery consent; `CreatorPost` stores uploaded media metadata/private storage keys or
an external HTTPS link, caption, visibility, moderation status and optional expiry.
JPEG/PNG/WebP/MP4/WebM files are validated and stored privately outside the public
uploads path; authorized media endpoints enforce ownership/visibility and support
byte ranges. Posts, Reels and Stories are hidden until approval. Stories receive a
24-hour public window after approval. Public discovery returns only opted-in profiles,
approved content and visible, non-expired Stories.

The Creator workspace has a community feed, post/Reel/Story upload and playback,
creator portfolio links, follow/like, moderated comments, reporting, blocking/unblocking,
appeals, audience controls, social connection status and collaboration navigation.
Admin moderation includes content, comment, report and appeal decisions. Local UI
acceptance verified registration/profile/portfolio, follower-authorized Story playback,
mobile image and WebM Reel uploads/playback, comment moderation, reports, blocks and
appeal restoration. The backend/full frontend test suites pass. Production
security/accessibility review and real Meta OAuth remain unverified.

`creator_social_oauth.py` implements an optional Instagram Login foundation: owner-bound
single-use OAuth state, fixed callback configuration, server-side token encryption with
AWS KMS, connection status, refresh and disconnect. It returns unavailable when the
Meta/KMS configuration is absent. Real Meta credentials, app permissions, callback,
token lifecycle and account revocation have not been tested; Instagram is not connected
and no verified account metrics are claimed. Public social URLs and self-reported
audience counts are not proof of authorization or provider metrics. Never scrape or
promise API access outside approved Meta scopes.

## 6. End-to-end workflow

1. A business registers on MinuteWay, creates its business page and maintains existing
   products/catalogues.
2. The seller owner opens Brand Collaboration and searches creator profiles.
3. The business views portfolio, platform links/rates and explicitly labelled
   verified/reported audience information.
4. It creates a campaign or sends an invitation; the creator accepts, rejects or
   negotiates.
5. Both sides confirm deliverables, price, schedule and terms in an agreement record.
6. Creator publishes externally and submits the content URL and supporting evidence.
7. Brand reviews and approves/rejects with reviewer, reason and timestamp.
8. Payment status and external transaction reference are recorded; recording is not
   represented as MinuteWay processing a payment.
9. Brand attaches approved content to its existing business page or product.
10. Customers discover the business/product, view approved promotion and use existing
    MinuteWay enquiry or seller website/order flow.
11. Seller manages customer enquiries and orders in the existing seller workspace.

## 7. Role and permission matrix

| Actor | Existing access | Collaboration access |
|---|---|---|
| Guest | Public seller/product/catalogue/site; guest checkout only if seller permits | No private campaign or creator data |
| Customer | Existing customer account, enquiries, saved items, order history | May additionally own a creator profile using the same login |
| Seller/business owner | Own profile, products, catalogue, enquiries, website and orders | Shared campaigns, invitations, agreements, reviews, payment status and promotions for the linked BrandAccount |
| Brand team member | No Seller is required; access is through BrandMembership | Role-scoped Brand campaigns, creator collaboration and verification state |
| Creator | Existing MinuteWay identity and any customer/business capability | Own profile, rates, invitations, agreements, submissions and payment state |
| Admin | Existing platform moderation and audit | Explicit, audited moderation/appeal privileges only |
| Developer | Existing app-development capabilities | No implied access to creator/business collaboration data |

### Identity recommendation

Do not add `creator` as another mutually exclusive `User.role`: it would conflict with
customer/seller routing. The MVP keeps the existing User role and attaches a unique
`CreatorProfile.user_id`; customer and seller identities can create creator profiles,
and Creator registration currently creates a customer-role user. Creator endpoints
authorize against that profile owner. Seller operations continue to
use `CurrentSeller` and seller ownership checks. Admin and developer accounts cannot
create creator profiles. Additive capability grants remain a future option if the
product later needs multiple non-admin business roles beyond the current role model.
Profile existence must never grant access to another tenant's seller resources.

## 8. Existing and proposed database entities

Retain canonical `User`, `Seller`, `Product`, `Catalogue`, `CatalogueItem`, `Enquiry`,
`Quotation`, `Order`, their items/events, and `SiteVisit`.

Implemented collaboration records and future options:

- `CreatorProfile` (unique user FK) stores platform/rate-card details, public-discovery
  preference and source-labelled
  self-reported audience figures in JSON fields.
- `CreatorPost` (creator FK) stores external HTTPS media links, type, caption,
  moderation state/reviewer and optional Story expiry. It does not store or fetch media.
- `SocialAccountConnection` for owner/provider/account, scopes, encrypted token reference,
- `BrandAccount` (existing User owner, optional unique Seller FK), `BrandMembership`
  (role-scoped team access), `BrandCampaign` (BrandAccount FK, optional Seller/Store/
  Product FKs), `Collaboration` (application or invitation),
  `CollaborationDeliverable`, and `ApprovedPromotion`, linked to an existing seller
  and optional existing product.
- Payment status, amount, reference and notes currently live on `Collaboration`;
  there is no separate payment ledger/provider settlement.
- `UserCapability`, normalized platform/rate/snapshot tables, `BusinessMembership`,
  social connections, and promotion analytics remain future options.

Relationships: `User 1—0..1 CreatorProfile`; current `User 1—0..1 Seller`; a User can
hold BrandMembership in one or more BrandAccounts; a BrandAccount optionally links one
Seller. BrandAccount owns campaigns, while linked Seller owns existing products and
storefronts. Campaign owns collaborations; collaborations
represent applications/invitations, agreement/payment state and deliverables. An
approved deliverable can be attached to the same seller page or an associated existing
product. API ownership checks ensure campaign, collaboration, deliverable, promotion
and product are scoped to that seller. Never duplicate identity, product, catalogue,
storefront, enquiry or order records.

## 9. Backend APIs

All browser requests go to MinuteWay. Implemented MVP routes include:

- Creator profile: `GET/PUT /api/v1/creator/profile`; social content:
  `GET/POST /api/v1/creator/posts`, `DELETE /api/v1/creator/posts/{id}`; public
  creator discovery/feed: `GET /api/v1/public/creator-profiles`,
  `GET /api/v1/public/creator-posts`.
- Creator profile: `GET/PUT /api/v1/creator/profile`; creator business discovery:
  `GET /api/v1/brand/creators`; open campaign listing and applications:
  `GET /api/v1/creator/campaigns`, `POST /api/v1/creator/campaigns/{id}/apply`.
- Brand profiles and shared commerce references: `GET/POST /api/v1/brand/accounts`,
  `POST /api/v1/brand/accounts/link-seller`, `GET /api/v1/brand/products`,
  `GET /api/v1/brand/stores`; external profile registration does not create a Seller.
- Brand campaigns: `POST/GET /api/v1/brand/campaigns`,
  `POST /api/v1/brand/campaigns/{id}/activate|pause`; direct invites and
  application/invitation responses under `/api/v1/brand/...` and
  `/api/v1/creator/...`.
- Agreement and manual payment data:
  `PATCH /api/v1/brand/collaborations/{id}/agreement`.
- Creator submissions and seller review:
  `/api/v1/creator/collaborations/{id}/deliverables`,
  `/api/v1/brand/deliverables/{id}/review|promote`,
  `/api/v1/brand/promotions`.
- Creator Social: `GET/PUT /api/v1/creator/profile`,
  `GET/POST /api/v1/creator/posts`, `DELETE /api/v1/creator/posts/{id}`,
  `POST /api/v1/creator/posts/upload`,
  creator post media/comments/like/report/appeal endpoints,
  creator profile follow/block endpoints and `GET/DELETE /api/v1/creator/blocks`,
  Instagram connection status/start/callback/refresh/disconnect endpoints,
  `GET /api/v1/public/creator-profiles`,
  `GET /api/v1/public/creator-profiles/{id}`,
  `GET /api/v1/public/creator-posts` and public approved media.
- Admin Creator content moderation:
  `GET /api/v1/admin/creator-posts`,
  `POST /api/v1/admin/creator-posts/{id}/review`, plus Creator comment/report/appeal
  moderation queues and decisions.
- Admin campaign moderation:
  `GET /api/v1/admin/campaigns`,
  `POST /api/v1/admin/campaigns/{id}/review`.
- Admin external Brand verification: `GET /api/v1/admin/brands`,
  `POST /api/v1/admin/brands/{id}/review`.
- Public sponsored campaign/content reads:
  `GET /api/v1/public/promotions`,
  `GET /api/v1/public/creator-promotions`.
- Existing product and business-site APIs return only attached approved promotions
  whose campaign is active and within its schedule.

Not implemented or externally unverified: a production Instagram OAuth connection,
analytics/attribution, standalone payment event ledger, automated provider settlement,
and campaign edit/delete APIs. Creator uploads are private until approved; OAuth does
not claim a connection without real Meta configuration and a successful callback.

Use explicit capability and ownership checks, cookie CSRF protection, audit records,
input validation, rate limiting, and idempotency for retryable mutations. Do not expose
tokens or customer PII to creators.

## 10. Frontend navigation

The Seller layout retains its Seller login/dashboard and Brand Collaboration surface.
Brand users can enter through `/brand/login` or `/brand/register` and use the distinct
Brand workspace; linked Seller owners can switch back to Seller Commerce. Admin has
separate campaign-review and Brand-verification pages. Creator Social has a dedicated
home feed, profile/portfolio, Explore link, Reels/Stories filters, upload/playback,
social connection controls and a separate collaboration page. Discover sponsored cards,
Product promotion links and seller-site promotion links remain. Creator mobile views
and follower-authorized rendering/interactions passed local browser acceptance; campaign
analytics and attribution are not implemented.

## 11. Instagram integration architecture

### Recommendation

Adapt a small server-side provider/service layer into MinuteWay's FastAPI backend.
Keep MinuteWay as the sole frontend API and data system. Do not deploy InstaStoryGo as a
second user-facing service: it contains its own identity, IDs, marketplace tables, app
UI and SQLite persistence. A service boundary adds authorization, availability and
data-ownership risks without a demonstrated benefit.

### Source-confirmed reusable references

- `app/providers/base.py`: profile/media/provider contracts.
- `app/providers/normalize.py`: safe coercion, URL validation and media normalization.
- `app/providers/errors.py`: typed not-found/auth/rate-limit/unsupported/upstream errors.
- `app/providers/instagram_login.py`: official Instagram Login, authorized account
  profile/media retrieval and refresh operation.
- `app/providers/unified_login.py`: supported assigned-account-only access.
- `app/providers/graph.py`: Business Discovery for eligible public professional
  accounts under its separate Facebook Login setup.
- `app/social.py` and Instagram paths in `app/webapp.py`: owner-bound one-time OAuth
  state, token lifecycle, encryption/revocation/disconnect patterns.
- `app/evidence.py`: source-labelled metric provenance pattern.

Limitations: Instagram Login reads the authorizing professional account, not arbitrary
accounts. Unified Login reads only shared/assigned accounts. Business Discovery applies
only to eligible public Business/Creator accounts and supported fields. The provider
implementations return no Stories or Highlights. Do not claim access to every account,
arbitrary Reels or unsupported metrics. Confirm current Meta API version, approved
scopes, app review and account eligibility before productizing any field.

### Security adaptations

`app/social.py` encrypts tokens with Fernet but can derive its encryption key from the
Meta app secret and has a development fallback. MinuteWay must instead use a separately
managed, rotatable key/KMS-backed envelope encryption and refuse insecure production
configuration. `app/tokens.py` is a single token row with file permissions but no
encryption; it is not suitable for multi-tenant use.

Bind OAuth state to the signed-in MinuteWay user/creator profile, expire it, consume it
once, and verify same-owner callback. Use configured HTTPS redirect URI allowlisting,
not incoming request host or arbitrary return URL. Revalidate request token transport
because InstaStoryGo helpers sometimes use query parameters; scrub secrets from all
logs and errors. On auth revocation, stop sync and require reconnection without
revealing the token. Preserve typed errors and explicit connection status.

### Required environment variables (proposed)

MinuteWay currently has no Meta-specific settings. If Instagram connection is approved,
add server-only settings such as:

- `META_APP_ID` and `META_APP_SECRET` for the reviewed Meta application.
- `META_OAUTH_REDIRECT_URI` for the one registered HTTPS MinuteWay callback, validated
  against deployment configuration and never supplied by a request.
- `META_GRAPH_API_VERSION` pinned to a version validated by the implementation.
- `TOKEN_ENCRYPTION_KEY` or a managed KMS/key reference for envelope encryption. Fail
  closed in production when unavailable and support key rotation/versioning.
- A fixed, code/deployment-managed set of Meta scopes and allowed external content
  hosts, rather than broad user-configurable values.

The Meta app secret and encryption key must never be placed in frontend environment
variables. Existing MinuteWay settings (`SECRET_KEY`, `DATABASE_URL`, `CORS_ORIGINS`,
`COOKIE_SECURE`, `PUBLIC_BASE_URL`, `REDIS_URL`, and `S3_*`) remain as currently
documented. Do not change production configuration until implementation is approved.

## 12. Payment workflow and security

MinuteWay has order payment status but no creator payment ledger or payout system.
InstaStoryGo's market records manual collaboration payment statuses; its Razorpay code
is for InstaStoryGo subscriptions, not MinuteWay creator settlement.

Initially record agreement amount/currency, milestone/due date, pending/paid/partial/
refunded/cancelled status, actor/time, method and external transaction reference.
Do not store card/bank/UPI credentials or claim MinuteWay processed money. Keep
collaboration payments separate from customer orders.

Before collection, escrow, split payment or payout, decide merchant of record,
provider, settlement ownership, refunds/disputes, chargebacks, tax/KYC, jurisdiction,
fees and signed-webhook/idempotency requirements. A future integration must distinguish
user-recorded status from provider-verified settlement.

## 13. Business page and catalogue promotion integration

Add an approved promotion association to the existing Seller and optional existing
Product. Extend `backend/app/services/website.py`, public seller/site/product response
schemas and existing page components to show only approved, active and correctly
scoped content. Display creator attribution and required disclosure. Promotion
publication requires explicit business attachment after deliverable approval.

Validate canonical HTTPS links against supported platform hosts/content URL patterns;
reject deceptive domains and unsafe schemes. Do not accept arbitrary embed HTML or
server-fetch user URLs (SSRF). Use official APIs and strict host/network controls if
metadata is fetched. Support expiry, takedown, creator removal requests and moderation.
Existing CTAs continue to MinuteWay product/enquiry or seller website checkout.

## 14. Analytics and attribution

Extend `SiteVisit` or create promotion events with promotion/campaign, impression/click,
destination product/site, timestamp and privacy-preserving visitor key. Link conversions
to existing enquiry/order IDs only when allowed; do not duplicate commerce records or
claim causality from a view. Seller analytics may show aggregate campaign status,
approved deliverables, promotion traffic and associated enquiries/orders. Do not expose
buyer PII to creators. Keep creator-reported follower growth separate from observed
MinuteWay traffic. Decide attribution window, cross-device policy, consent and retention.

## 15. Migration and implementation phases

The additive `collab001`, `creator001`, `creator002` and `collab002` migrations are
applied to the isolated local development database only; none has been applied to a
production database. Tests create their own isolated schema.

1. **Phase 1 — Brand/Seller workspaces:** implemented foundations for shared identities,
   optional Seller links, external Brand verification, shared campaigns, product/store
   selection, a pre-submission preview and separate budget fields. Team management, campaign editing,
   complete audience controls and reporting remain open.
2. **Phase 2 — Creator Social:** backend/media/storage/interactions/moderation and the
   responsive Creator UI are implemented. The full backend suite (58 tests), frontend
   tests (2) and TypeScript/build pass. Browser acceptance covered public/follower/
   owner/non-follower/blocked playback, mobile WebM Reel upload and playback, likes,
   comments/moderation, follow/unfollow, reports, block/unblock and appeal/restore.
   Phase 2 local acceptance is complete. OAuth remains configuration-gated and
   unverified with Meta; production security/accessibility review remains.
3. **Phase 3 — Discovery/collaboration:** deliverable revision requests and creator
   resubmissions now preserve linked versions. Targeted backend tests pass, and the
   full backend/frontend suites and build pass. Brand/Creator UI actions are implemented;
   browser verification remains, along with richer profile/rates, creator-detail work
   and supported social connections.
4. **Phase 4 — Offers/Discover:** create real offer records and distinct customer
   discovery surfaces with organic/sponsored labels and validity rules.
5. **Phase 5 — Product/storefront content:** link approved content to actual creator
   profiles and eligible playback without fabricated metrics/media.
6. **Phase 6 — Attribution/analytics:** link privacy-reviewed campaign events to
   canonical MinuteWay enquiries and orders.
7. **Phase 7 — AI/advanced advertising:** provide explainable suggestions, require
   confirmation for invitations and spend, and separately define billing.
8. **Before production:** run the migration in staging, add migration rollback
   coverage, review URL/platform constraints and authorization, add moderation/
   takedown workflows and required ad disclosures, and complete security,
   accessibility and operational review.
9. **Meta integration:** only after account, use-case and scope approval, implement a
   MinuteWay server-side OAuth/provider connection, encrypted token storage, owner
   binding, refresh/revocation and provenance. Do not copy InstaStoryGo identity or
   marketplace data; do not claim unsupported account/media access.
10. **Measurement:** add privacy-reviewed impression/click and attribution events
   against existing enquiry/order IDs; separately design offers/discounts and any
   creator affiliate tracking.

## 16. Testing and production readiness

- Capability/role matrix for customer+creator and seller+creator, admin/developer
  boundaries, owner checks and cross-tenant denial.
- Profile, rates, campaign, invitation, immutable agreement, lifecycle, idempotency,
  deliverable review reason and audit tests.
- URL host/scheme validation, deceptive domains and no arbitrary server fetch tests.
- Ensure pending/rejected/expired/unattached promotions never render and seller/product
  ownership matches.
- Regression tests for products/catalogues, seller pages, enquiries/quotes, checkout,
  stock, orders, tracking and seller dashboard.
- OAuth state mismatch, expiry, replay, owner mismatch, fixed callback, disconnect,
  refresh, revocation, token errors and rate-limit fixtures.
- Encrypted-at-rest and no-secret-in-response/browser/redirect/log/audit assertions;
  key rotation and missing-key behavior.
- Meta fixtures for supported fields/scopes/provenance and explicit absence of Stories/
  Highlights guarantees.
- Payment state vs provider-settled distinction, caps and signed/idempotent webhook
  tests if provider integration is later approved.
- Analytics deduplication, attribution, privacy and cross-tenant tests.
- Production gates: HTTPS, secure cookies, allowlisted Meta callback, approved scopes,
  managed encryption key, secret handling, rate limits, retention/deletion, audit,
  monitoring, backups and migration rollback.

## Existing, implemented, reusable, excluded

**Already exists:** MinuteWay auth, seller/business profiles, products/catalogues,
public business/site pages, enquiries/quotes, website orders/inventory/tracking, seller
order dashboard, APIs/webhooks/app marketplace and storefront analytics.

**Implemented:** additive creator collaboration profile, search, campaigns,
invitations/applications, agreements, manual payment-status fields, admin review,
deliverable approval, promotions, and first-pass UI.

**Still new development:** Meta connection and verified audience provenance, separate
offer/discount inventory, public creator details, analytics/affiliate attribution,
moderation/takedown tooling and production hardening.

**Reusable from InstaStoryGo:** selected official provider and normalization patterns,
typed errors, supported OAuth/profile/media/refresh logic, owner-bound state and
token-lifecycle concepts, and provenance-labelled metric patterns—after security
adaptation.

**Do not reuse:** InstaStoryGo users/sessions/IDs, SQLite marketplace/campaign/
collaboration/payment tables, Jinja templates/frontend, social feed, billing/AI/
notifications, or its global single-token store. Do not transplant its routes or data.

## Exact files changed and remaining work

Implemented MinuteWay files:

- `backend/app/models/entities.py`, `backend/app/models/__init__.py`,
  `backend/app/schemas/models.py`,
  `backend/alembic/versions/collab001_brand_creator_collaboration.py`,
  `backend/app/api/v1/collaboration.py`, `backend/app/api/v1/admin.py`,
  `backend/app/api/v1/router.py`, `backend/app/services/serializers.py`,
  `backend/app/services/website.py`, and `backend/tests/test_collaboration.py`.
- `frontend/src/App.tsx`, `frontend/src/components/Layout.tsx`,
  `frontend/src/components/WebsiteView.tsx`, `frontend/src/lib/types.ts`,
  `frontend/src/pages/customer/Discover.tsx`,
  `frontend/src/pages/customer/ProductDetail.tsx`,
  `frontend/src/pages/customer/CreatorCollaboration.tsx`,
  `frontend/src/pages/seller/BrandCollaboration.tsx`, and
  `frontend/src/pages/admin/Campaigns.tsx`.

Remaining likely files for future work:

- `backend/app/api/v1/instagram.py`, provider/service modules, configuration and
  dedicated token-vault tests if Meta integration is approved.
- Analytics/attribution and offers domain models/routes plus frontend pages if those
  requirements are confirmed.
- Additional integration/security and storefront regression tests.

No InstaStoryGo file is planned for deployment in MinuteWay.

## Decisions already confirmed and remaining

Confirmed for the MVP: support both creator applications and direct invitations;
record payment status/reference manually without collecting or paying funds; use
user-entered city targeting rather than device geolocation; require admin review before
campaign activation; reuse one MinuteWay User identity; retain existing seller/product
records.

Still to decide before related expansion: Seller staff access; exact sponsorship and
creator disclosure wording; creator verification and audience provenance requirements;
Meta app use case/scopes and account eligibility; moderation/takedown and appeal policy;
whether to introduce discounts/offers and affiliate commissions; attribution window,
consent and retention; and payment collection/settlement ownership if ever considered.
