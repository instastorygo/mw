# Unified MinuteWay Commerce, Brand and Creator Ecosystem — Gap Analysis

**Audit scope:** MinuteWay current local worktree:
`/root/minuteway-Main-` (MinuteWay) and `/root/instastorygo` (InstaStoryGo).
The file is maintained as a live implementation checklist. It reflects the dirty
worktree, preserves unrelated/pre-existing changes and does not imply a production
migration, deployment, or complete seven-phase delivery.

**Status meanings:** **Exists** means confirmed in the current repository;
**Partial** means a limited implementation exists but does not meet the stated
acceptance criteria; **Missing** means no implementation was found; **External**
means it depends on credentials, provider approval or another external decision.

## Executive summary

MinuteWay's established strength remains business commerce. Phase 1 now adds an
optional `BrandAccount` capability on the existing `User`, seller-linked accounts,
external Brand registration and admin verification, a dedicated Brand login/register
experience, shared campaign records, existing store/product selection, separated
campaign/creator/affiliate budget fields, and membership-scoped API access. External
Brands do not receive duplicate Seller, Product or Store records.

Phase 1 is **partial**, not complete. Local UI testing confirmed external Brand
registration/admin verification and a separate Brand login into its verified external
workspace, Seller-linked Brand access, canonical product selection, and campaign
creation. The same campaign ID and product ID were returned by the Brand and Seller
workspace campaign views. Team
invitations/role administration, campaign editing, full audience controls, reporting
and production rollout remain open.

Phase 2 has a tested backend and responsive Creator workspace: separate Creator
registration/login backed by the shared identity, profile/discovery settings, private
image/video upload and playback, approved public feed/profile portfolios, likes,
moderated comments, follow/block/report/appeal flows, audience visibility and a
server-side Instagram OAuth/token foundation. The isolated development database is at
`creator002`. The complete backend suite passes (**58 passed**), frontend tests pass
(**2 passed**) and TypeScript/build pass. Browser acceptance covered public, follower,
owner, anonymous, non-follower and blocked access; likes/unlikes and counts; comment
submission/moderation; follow/unfollow; report, block/unblock and appeal/restore; and
mobile Creator/admin views at 390×844. An actual local WebM fixture uploaded through
the mobile UI, passed moderation and played in the Reels feed. Phase 2 local acceptance
is **complete**. Real Instagram OAuth remains unverified and disabled without Meta
credentials, approved permissions and KMS; no connected account or provider metrics
are claimed, and MinuteWay does not scrape Instagram. Production
security/accessibility review remains separate. A Story's 24-hour public period begins
on approval.

Later phases are still in progress/planned:

- Creator Social supports private uploads, moderation, playback and interactions; the
  local UI and API acceptance suite passed. Production security/accessibility review
  and real Meta OAuth verification remain.
- Discover currently combines product/business views and a sponsored strip. It has no
  genuine Offers experience or separate creator/content discovery surfaces.
- Creator content is represented as an approved external URL, not a playable video
  experience. Public promotion data does not expose a MinuteWay creator profile ID,
  creator image, creator verification, verified engagement metrics or collaboration
  detail sufficient for the required product-page identity linkage.
- There is no offer/discount system, advertising-spend ledger, campaign spend events,
  campaign attribution, campaign analytics, or creator-specific AI matching. Budget
  categories are represented separately, but billing/collection is not operational.
- MinuteWay has a configuration-gated Instagram OAuth foundation, but no real
  connected account has been verified. InstaStoryGo provides reference provider/OAuth
  and per-owner token patterns; its separate identity/marketplace data must not be
  copied.

## Repository findings

### MinuteWay: confirmed existing platform

- FastAPI, SQLAlchemy, Alembic and React/TypeScript/Vite, with customer, seller,
  admin and developer routes.
- One `User` authentication system with exclusive `customer`, `seller`, `developer`
  and `admin` roles. `Seller.user_id` is unique. Seller onboarding and verification
  exist; seller users can also own a `CreatorProfile`.
- Existing seller/business profiles, product/catalogue management, product inventory,
  discovery, customer enquiries, requirements/quotations, optional seller websites,
  seller-managed website checkout/orders, fulfilment and order status.
- Existing site-visit analytics and product view counts; these are not campaign
  attribution records.
- Existing admin seller/listing moderation, verification and audit capabilities.
- Existing sponsored flags on sellers/products are distinct from the new campaign
  records and do not provide a complete campaign accounting or attribution system.

### MinuteWay: current collaboration worktree

The current worktree contains `CreatorProfile`, `BrandCampaign`, `Collaboration`,
`CollaborationDeliverable` and `ApprovedPromotion`, plus an additive Alembic migration.
Routes cover profile editing, creator search, campaign creation/listing/activation/
pause, creator applications, brand invitations and responses, agreement/payment
status, external URL submission, brand deliverable approval/rejection, promotion
attachment/unpublishing, admin campaign review, and public campaign/content reads.
Existing Product and seller-site payloads can include approved promotions.

The associated UI provides a seller Brand Collaboration page, a creator
profile/collaboration page, an admin campaign-review page, sponsored sections on
Discover, promotion links on product cards/details, and promotion links on seller
websites. This is a useful foundation, not a finished production experience.

### InstaStoryGo: confirmed reusable references

- FastAPI/Jinja project with distinct accounts and a separate creator/brand
  marketplace in `app/accounts.py` and `app/market.py`.
- Official provider modules for Instagram Login, Facebook Login Business Discovery,
  Unified Login, normalization and typed provider errors under `app/providers/`.
- `app/instagram.py` contains Instagram OAuth/API request, profile/media and refresh
  helpers. `app/social.py` has owner-bound OAuth state and per-owner encrypted token
  storage/lifecycle patterns. `app/evidence.py` records source-backed evidence.
- It has creator, brand, campaign, collaboration and deliverable patterns, but these
  use InstaStoryGo's own data/identity system. They are not MinuteWay entities.
- `app/tokens.py` is a global single-account token store and is unsuitable for
  multi-tenant MinuteWay use. The per-owner store's encryption-key assumptions also
  require redesign before reuse.
- Provider availability and supported data depend on login type, account eligibility,
  Meta scopes, app review and configured credentials. Presence of provider code is
  not evidence that MinuteWay OAuth is connected or that arbitrary Instagram posts,
  Stories or Insights are accessible.

## Specification coverage matrix

| Requirement area | Current status | Exact gap |
|---|---|---|
| 1. Seller commerce and shared identity | **Exists / Partial** | Seller authentication/dashboard remain; BrandAccount and BrandMembership use the same User. Seller-linked campaign records are shared. Team membership management and broad multi-user Seller ownership are not implemented. |
| 1. External brand accounts | **Partial** | External Brand registration, private registration reference, membership ownership and admin review exist. Verification is required before campaigns; no Seller/store/product is fabricated. A complete legal-verification/evidence policy and appeals are still required. |
| 2. Brand marketing workspace | **Partial** | Separate Brand login/register and workspace exist; linked products/stores, creator search, campaigns, invite/application lifecycle, review and manual agreement/payment fields are available. Preview exists; campaign editing, richer business profile controls and reporting remain missing. |
| 2. Campaign objectives and configuration | **Partial** | Brand account, optional existing Store/Product, objectives, placements, city/category/interests, dates, creator requirement, separated budget categories, preview, moderation and activation exist. Full audience controls, edit and measured spend remain missing. |
| 3. Creator Social Platform | **Implemented; local acceptance complete** | Separate Creator entry, profile editing, private JPEG/PNG/WebP/MP4/WebM upload/storage, playback, approved feed/portfolio, likes, moderated comments, follows, blocks, reports, appeals, visibility controls, moderation UI and KMS-backed OAuth foundation exist. API and browser verified public/follower/owner/non-follower/blocked media access, moderation and interaction flows, mobile feed/profile/upload/admin surfaces, and actual WebM Reel playback. Story expiry begins after approval. Real Instagram OAuth remains unverified pending Meta/KMS configuration; production security/accessibility review remains. |
| 3. Creator profile and metrics | **Partial** | Profile supports display name, bio, category, location, portfolio, platform links, a follower field and rate rows in JSON. Public discoverability can be disabled. Missing profile image, explicit social verification, per-metric provenance/timestamps, engagement metrics, past collaboration portfolio, a full profile detail page and robust normalized multi-rate management. Self-reported provenance is labelled. |
| 4. InstaStoryGo reuse | **Partial / External** | MinuteWay has an optional Instagram Login OAuth foundation with one-time state, server-side token encryption through AWS KMS, connection status, refresh and disconnect. Browser UI truthfully reported no configured connection (503); real provider flow is untested without credentials/KMS and no connected account or verified metrics are claimed. No InstaStoryGo identities, market tables, UI or token store were imported. |
| 5. Discover | **Partial** | Existing Products and Businesses discovery, city/category filters and sponsored campaign/content strip exist. A separate public creator profile/content discovery page is implemented with opt-in discoverability and approved-only content. Missing first-class Offers, Creator Promotions, richer creator profile details, complete local relevance/permission preferences, and saved location controls. Current location is user-entered; no continuous geolocation was found. |
| 5. Offers | **Missing** | No canonical offer/discount model, eligibility, quantity/claim limits, validity workflow, redemption, offer disclosure, or verified active/expired discovery behavior. A campaign placement named `offers` is not a real offer record. |
| 6. Advertising and promotion accounting | **Partial / Missing** | Campaign budget and creator agreed amount exist. No separately modelled advertising spend, billing transactions, delivery/impression reporting, affiliate commission, refunds/adjustments, or reconciliation. No money collection/payout is operational. |
| 7. Collaboration lifecycle | **Partial; revision lifecycle implemented** | Applications/invitations, responses, agreement confirmation, URL submission and brand approval exist. Brand revision requests require a note; creator resubmissions append a linked deliverable version and supersede the requested version; only pending latest submissions are reviewable and only approved submissions can be promoted. API tests cover repeat revisions, unauthorized creators, stale versions, approval/promotion and rejection. Richer deliverable requirements, browser verification of these new UI actions, content moderation/takedown beyond campaign approval and brand review, and affiliate arrangements remain. |
| 8. Product-page creator video | **Partial — critical gap** | Product detail can show an approved content URL and creator name. It does not render a supplied/verified playable video or show a linked MinuteWay creator profile, creator image, verification state, social links, audience/engagement provenance, full campaign association or offer validity. The current public API does not expose a complete creator profile identity object. No fake creator/media should be added to fill this gap. |
| 9. Seller storefront promotion | **Partial** | Existing seller site payloads include approved promotion links. Missing suitable video playback, creator profile links, campaign/offer details, complete expired/takedown handling and proof that every placement meets the future disclosure policy. |
| 10. Attribution and analytics | **Missing / Partial** | Existing site visits and order records can be reused. No campaign/collaboration IDs on tracking events, impression/click records, attribution IDs, conversion linkage, affiliate conversion, measured/estimated/unavailable metric labelling or campaign analytics. Existing seller analytics are not a substitute. |
| 11. AI creator matching | **Missing in MinuteWay** | No creator-specific AI assistant or explainable candidate recommendations. InstaStoryGo contains matching/AI-related code, but this is not an implemented MinuteWay feature and must not autonomously send invitations or authorize spend. |
| 12. Trust, moderation and privacy | **Partial** | Seller verification, campaign/content moderation, Creator report/block/appeal, discoverability and audience visibility, private media ownership, HTTPS URL validation and tenant checks exist. Local Creator authorization and moderation regressions pass. Production security review, takedown policy, verified social identity, affiliate disclosures and broader consent/location controls remain. |
| 13. Unified responsive UX | **Partial** | Distinct Seller, Brand and Creator entry/workspaces and Creator discovery exist; design system and role layouts are reused. Creator feed/Stories/Reels/profile/upload and admin moderation were browser-tested at 390×844 without horizontal overflow. Broader accessibility and responsive acceptance outside Creator remains. |
| 14. Database and compatibility | **Partial** | Additive `collab001`, `creator001`, `creator002` and `collab002` migrations are applied only to the isolated development database; core commerce ownership stays in existing tables. No production migration. Offers, attribution, spend and affiliate records remain absent. |
| 15. Phased execution plan | **Partial** | Phase 1 shared-record flows are UI-tested earlier. Phase 2 local acceptance is complete, including follower-authorized delivery and interaction/moderation browser flows. Phase 3 is in progress: revision/resubmission lifecycle and tests are complete; browser acceptance of these new controls remains. Phases 4–7 remain targets. |
| 16. Safety and verification | **Partial** | Full backend suite: 58 passed. Frontend: 2 passed; TypeScript/build passed. `collab002` is current on isolated development DB. Public media returned 200; anonymous/non-follower/blocked follower-only media returned 404; pending items stayed private; report/appeal and moderation were browser-tested. `alembic check` reports pre-existing drift in unrelated commerce/external-order schema. No production migration/deployment was performed. |

## Live implementation checklist

| Phase | Current state | Remaining acceptance work |
|---|---|---|
| 1. Unified Brand/Seller workspaces | **In progress** | Local UI verified external Brand registration/verification and independent Brand login, Seller-linked Brand access, canonical Seller product selection and the same campaign/product IDs in both workspace views. Add team membership management, campaign editing, deeper audience controls, seller-side results summary, business verification evidence policy and broader UI authorization tests. |
| 2. Creator Social Workspace | **Local acceptance complete** | Shared-identity registration/login, profile editing, private image/video upload/storage/playback, approved feed/portfolio, reactions/comments/follows, report/block/appeal, privacy controls, moderation surfaces and OAuth foundation are implemented. API tests and browser acceptance passed, including follower authorization, mobile Story/Reel playback, interactions, moderation and appeal restoration. Real Meta OAuth, production security and broader accessibility remain unverified; no provider metrics are claimed. |
| 3. Creator discovery/collaboration | **In progress** | Existing creator search, applications/invitations and manual agreement remain. Deliverable revision requests and resubmission lineage are implemented in the API and Brand/Creator UIs, with targeted backend lifecycle tests; `collab002` is applied only to the isolated development DB. The full backend suite, frontend tests and build pass; browser verification remains, as do richer profile/rate management and real provider integration. |
| 4. Discover, Offers and Promotions | **Partial foundation** | Sponsored campaigns/content display exists; implement canonical offers, validity/redemption and distinct Discover sections. |
| 5. Product pages and storefront creator media | **Partial foundation** | Approved promotion references exist; implement actual creator profile linkage and supported playback/embeds with campaign/offer details and no fabricated metrics/media. |
| 6. Attribution and analytics | **Not started** | Add event schema, consent/deduplication, campaign/collaboration attribution, measured/estimated/unavailable reporting, and links to canonical enquiries/orders. |
| 7. AI matching and advanced advertising | **Not started** | Add explainable opt-in matching only after relevant data controls; require explicit user confirmation for invites, agreements and spend. Billing and payouts remain external until implemented. |

## End-to-end acceptance gaps

| Target flow segment | Status |
|---|---|
| Business registration → existing business identity → Seller Commerce | **Exists** |
| Same business identity → Brand workspace | **Partial**: dedicated Brand entry, Seller linking and external Brand accounts exist; team permissions/administration are incomplete |
| Existing product/store selection → campaign | **Partial**: linked Brand can reference existing product/store records; campaign preview/edit and full audience controls remain open |
| Creator discovery → invitations/applications → agreement | **Partial / in progress**: basic profile search and collaboration lifecycle; revision request/resubmission is implemented and API-tested, with browser and broader profile/rate acceptance remaining |
| Creator social content creation/feed → moderation | **Local acceptance complete**: private upload, admin preview/approval/comment moderation, public and followers-only media authorization, Reel playback, interactions, reports, blocks and appeals were API/browser verified. |
| Approved content → Discover sponsored promotion | **Partial**: external URL cards; no complete ad inventory or content experience |
| Approved playable creator video → actual creator profile on product detail | **Missing / Critical** |
| Existing product/business page → enquiry/order | **Exists**; preserve existing order ownership and checkout |
| Campaign/collaboration → impressions, clicks, enquiries, orders and attribution | **Missing** |
| Measured results → campaign analytics | **Missing** |

## External prerequisites and constraints

1. **Meta/Instagram:** MinuteWay Meta app ownership, app mode/review, redirect URIs,
   selected login path, approved scopes, account eligibility and production secrets.
   No API-verified value may be displayed before this works and is tested.
2. **External brands:** product policy for legal business identity, verification
   evidence, who can buy placements, what external URLs/assets are eligible, and
   moderation/appeal ownership.
3. **Advertising money:** billing provider, merchant of record, tax/compliance,
   refunds/disputes, budgets versus actual spend, and webhook settlement are decisions
   separate from the existing manual collaboration-payment status.
4. **Location:** initial user-selected city is supported; device location requires
   explicit consent, controls, retention limits and a privacy review. No continuous
   tracking is assumed.
5. **Creator Social Platform:** define user-generated-content policies, age and safety
   policy, reporting/blocking, moderation queues, upload rights/storage, retention and
   content rights before enabling feed/media uploads.
6. **Video display:** choose allowed playback/link behavior and ensure the submitted
   URL, media rights and platform embed support are verified. Do not scrape or
   download arbitrary URLs.

## Recommended implementation sequence

This sequence retains every requested phase. It is intentionally staged so later
accounting, feed and media work cannot undermine current commerce ownership.

1. **Phase 1 — Unified Business and Brand Workspace**
   - Add a brand capability/profile associated with existing `User`; allow an existing
     Seller to enable it without creating a second business. Design external Brand
     ownership/verification without requiring Seller or duplicate store/product data.
   - Expand campaign form and lifecycle: business/store selection, optional existing
     product, objective/audience/placements/creator requirements/budget/dates, preview,
     admin review and activation.
   - Model advertising budget/spend separately from creator compensation and affiliate
     commission; do not enable collection until billing decisions and provider exist.
2. **Phase 2 — Creator Social Workspace**
   - Decide and build the requested creator home/feed/posts/stories/reels, profiles,
     reporting/moderation and privacy controls. Reuse MinuteWay identity. Link optional
     supported social accounts through an explicit authorization and provenance
     model; show verified vs self-reported vs unverified/connected distinctly.
3. **Phase 3 — Creator Discovery and Collaboration**
   - Normalize platform profiles and multiple rate cards, add actual creator detail
     and past collaboration portfolio, complete invitations/applications/negotiation,
     agreement revisions, resubmission and lifecycle tests.
   - Adapt only suitable InstaStoryGo provider/token patterns after security and API
     eligibility review; do not port its user/market schema.
4. **Phase 4 — Discover Products, Offers and Sponsored Promotions**
   - Add canonical Offer data and validity/redemption/visibility rules; add distinct
     Discover sections and sponsored/organic presentation with user-selected location
     and consent controls.
5. **Phase 5 — Product Pages and Storefronts**
   - Expose actual creator-profile identity and approved collaboration data in public
     APIs. Render approved videos/content using permitted embeds, or clearly labelled
     outbound links where embedding is unsupported. Add creator attribution and offer
     disclosures. Keep existing product, enquiry, checkout and order flows intact.
6. **Phase 6 — Campaign Attribution and Analytics**
   - Instrument campaign/collaboration-aware impressions/clicks and connect valid
     enquiry/order events to existing canonical records. Label measured, estimated and
     unavailable values; implement deduplication, privacy retention and seller-scoped
     reporting. Build affiliate attribution only with explicit rules.
7. **Phase 7 — AI Creator Matching and Advanced Advertising**
   - Add transparent recommendations from available verified/provenance-labelled
     attributes, brief assistance and performance summaries. Require user confirmation
     for invitations, agreement, budget or spend. Do not represent a non-functional
     model as shipped.

## Files and systems implicated by future work

Keep using and extending the existing MinuteWay identity, Seller, Product,
Catalogue, SellerWebsite, Enquiry, Order, SiteVisit and analytics surfaces where
semantically appropriate. Existing collaboration implementation is in:

- Backend: `backend/app/models/entities.py`, `backend/app/schemas/models.py`,
  `backend/app/api/v1/collaboration.py`, `backend/app/api/v1/admin.py`,
  `backend/app/services/serializers.py`, `backend/app/services/website.py`, and
  `backend/alembic/versions/collab001_brand_creator_collaboration.py`.
- Frontend: `frontend/src/pages/seller/BrandCollaboration.tsx`,
  `frontend/src/pages/customer/CreatorCollaboration.tsx`,
  `frontend/src/pages/customer/Discover.tsx`,
  `frontend/src/pages/customer/ProductDetail.tsx`,
  `frontend/src/components/WebsiteView.tsx`, `frontend/src/App.tsx`, and
  `frontend/src/components/Layout.tsx`.
- InstaStoryGo references only: `app/providers/`, `app/instagram.py`, `app/social.py`,
  `app/evidence.py`, and selected `app/market.py` workflow concepts. Do not port
  `app/accounts.py`, separate identity/business/campaign/payment tables, or its Jinja
  application.

This file is an audit/gap baseline, not a claim that the missing phases are implemented.

## Public website, SEO and AdSense readiness

| Requirement | Status | Evidence / remaining work |
|---|---|---|
| Public About, How it works, Contact, Privacy and Terms | Implemented locally | Routes are part of the existing public layout; Privacy and Terms are launch drafts requiring legal review. |
| Original editorial content | Implemented locally | Buyer quote comparison, seller catalogue checklist and creator campaign brief are linked from homepage and Resources. |
| Route metadata and crawl assets | Implemented locally | SEO component, canonical URLs, Organization JSON-LD, `robots.txt`, static sitemap and favicon added. Pre-rendered route metadata remains a potential SEO enhancement. |
| Responsive public navigation/content | Implemented locally | Public links and responsive page styles added without changing workspace routes; browser validation pending. |
| Publisher ads | Prepared, disabled by default | Slots are restricted to editorial guides and require valid IDs, operator readiness and a runtime consent grant. AdSense approval, certified CMP integration, publisher IDs and `ads.txt` are external prerequisites. |
| GoDaddy and Render | Not externally configured | Existing Compose topology is documented. DNS and Render settings could not be inspected/changed from this session; see `docs/WEBSITE_ADSENSE_RENDER.md`. |

No claim is made that mworigin.com DNS resolves, the site is deployed on Render, the contact mailbox is verified, or AdSense has approved the site.
