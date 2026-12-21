# mworigin.com Website, AdSense, and Render Readiness

## What the public website represents

MinuteWay is a local-business and product discovery platform. Its public website helps buyers find
shops, wholesalers, manufacturers and artisans, review catalogues, and send structured enquiries.
Seller commerce, brand marketing and creator collaboration are separate workspaces connected to
authorized canonical business records.

The public information layer adds About, How it works, Contact, Privacy, Terms, Advertising and
Resources pages. Resources currently includes original guides for comparing supplier quotations,
preparing a product catalogue and writing creator campaign briefs. The marketplace homepage and
existing seller, brand, creator, storefront and account routes remain in place.

## SEO and content

- The document includes a brand description, canonical homepage, Open Graph basics and an original
  MinuteWay SVG favicon.
- Public content pages set page titles, descriptions, canonical URLs, robots metadata and
  Organization structured data client-side.
- `frontend/public/robots.txt` excludes account and workspace paths from crawlers. It is not an
  access-control mechanism.
- `frontend/public/sitemap.xml` lists stable public information and editorial guide routes. It does
  not invent product, seller or creator URLs.
- Public resource pages are responsive and link to relevant MinuteWay tasks.
- The privacy policy and terms are launch drafts and require review for the actual operating
  company, data practices and applicable jurisdictions.

Because the frontend is a Vite single-page application, route-specific metadata is applied after
the app renders. If search engines or social crawlers require HTML metadata before JavaScript runs,
add a verified prerendering or server-rendering strategy before launch.

## AdSense status and placement

No publisher ID, ad-slot IDs, AdSense approval, consent-management platform or `ads.txt` record is
available in the repository. Publisher ads therefore remain **disabled** by default. No ID or
approval status is fabricated.

When approved and consent-ready, the code permits slots only on these editorial guides:

- `/resources/compare-supplier-quotes`
- `/resources/catalogue-checklist`
- `/resources/creator-campaign-brief`

Ads are not rendered on authentication, account, checkout, seller storefront, or private Seller,
Brand, Creator, Admin and Developer workspace routes. The two guide slots require valid publisher
and slot IDs, `VITE_ADSENSE_ENABLED=true`, and `VITE_ADSENSE_CONSENT_READY=true`. They also require
a runtime `mw:advertising-consent` event whose `detail.granted` value is `true`. A certified CMP
integration must be responsible for that event; do not dispatch it from an unverified, static
consent setting.

Before enabling:

1. Apply for and verify the actual AdSense publisher account and site approval.
2. Select an appropriate Google-certified CMP and implement/verify its consent integration.
3. Configure the actual `ca-pub-...` ID and slot IDs in the frontend build environment.
4. Publish the exact `ads.txt` record supplied by AdSense at the site root.
5. Test consent grant and denial, no-consent behavior, ad labeling, responsive display and all
   excluded paths in a production-like deployment.

## Current deployment and domain findings

The repository currently describes a Docker Compose deployment with PostgreSQL, a FastAPI backend,
an Nginx frontend and Caddy TLS. The frontend Nginx configuration proxies `/api/` and `/uploads/`
to a Compose service named `backend`. There is no Render Blueprint, Render service configuration
or Render-specific deployment file. This Docker networking assumption cannot be copied unchanged
to a separately hosted Render Static Site.

GoDaddy DNS records and Render account settings could not be queried from this session because
external DNS/network resolution was unavailable. No DNS records, domain settings or Render services
were changed. Do not copy generic IPs or overwrite existing mail-related MX/TXT records.

Recommended Render layout to configure in the authorized Render account:

- A managed PostgreSQL database for the backend.
- A backend web service using `backend/Dockerfile`, with production secrets, allowed origins,
  secure cookies, a verified public base URL and a persistent upload disk or configured object
  storage. Do not use ephemeral local storage for user media.
- A frontend deployment configured to send API requests to the backend. Either provide a controlled
  same-origin reverse proxy, or use an API subdomain such as `api.mworigin.com`, set
  `VITE_API_URL=https://api.mworigin.com/api/v1`, and allow the website origin in backend CORS.
  Cross-origin requests must retain credential and CSRF behavior.
- Custom domains added in Render first; then use the exact DNS records Render provides in GoDaddy.
  Choose one canonical website hostname and configure its redirect. Preserve existing MX and
  verification TXT records. Verify TLS, DNS propagation, cookies, uploads, API health and SPA
  route fallback before launch.

This deployment recommendation is preparation, not a claim that the domain or Render service is
configured. A Render Blueprint should be added only after the actual service topology, persistent
storage, migration/startup policy, environment secrets and domain targets are confirmed.

## Contact and launch checks

The public contact page uses `VITE_PUBLIC_CONTACT_EMAIL`, defaulting to `support@mworigin.com`.
Create and monitor that mailbox (or set a verified alternative) before publication. Review the
privacy policy and terms with the actual business operator. Ensure content authors have rights to
all published images and text.

### Verification still required outside this repository

- Confirm GoDaddy nameservers and current DNS records.
- Confirm Render service, database, storage, environment and custom-domain configuration.
- Confirm mailbox ownership and delivery.
- Complete legal review.
- Obtain AdSense approval, implement certified consent and publish publisher-supplied `ads.txt`.
- Verify production HTTPS, DNS, API, uploads, responsive pages, route metadata and consent behavior.
