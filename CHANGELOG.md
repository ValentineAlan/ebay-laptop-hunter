# Changelog

Notable changes to Laptop Lander are recorded here.

## 0.10.69

- Add a CPU text filter and highest-discount-first sorting across Buy It Now and auction deal tables; show each deal's saved percentage alongside the cash saving.
- Match the container image version label to the application release.
- Validation: not run in this change.

## 0.10.68

- Add a practical, crawlable eBay UK used-laptop buying guide and link it from the buying-guide hub.
- Include the guide in the XML sitemap and avoid loading sold-price evidence when rendering it.
- Validation: the SEO regression tests and changelog contract pass.

## Unreleased

- Add deployed-version changelog reporting support for TrueNAS update emails.
- Require versioned changelog entries for future runtime changes through repository instructions and an automated check.
- Distinguish Hunter releases, Chromium image changes and successful redeployments without code changes.

## 0.10.67

- Reduce buying-guide, model-guide and sitemap query work by excluding missing sold conditions in SQLite and selecting only the fields used by the guides.
- Skip already accepted duplicate sold-item observations and reuse identical title/condition assessments within each request; subsequent requests still use current classifier decisions.
- Preserve evidence freshness, currency, condition and five-distinct-listing requirements. An excluded newer observation does not hide an older qualifying observation for the same item.
- Validation: all 127 regression tests pass. On a read-only production database backup, evidence grouping returned identical results and fell from 0.87 seconds to 0.12 seconds in an isolated benchmark; this is not an HTTP response-time measurement.

## 0.10.66

- Add visible guide breadcrumbs and matching WebSite, CollectionPage and BreadcrumbList structured data, including the buying-guide hub in each child page's hierarchy.
- Link related buying categories from guide pages and add a practical used-laptop buying checklist to the hub.
- Add permanent redirects for the former `/laptops-under-200` URL, `/index.html`, and trailing-slash variants of the static guide routes.
- Add explicit noindex metadata to unavailable model guides while retaining HTTP 404, and consistent social metadata and deal-finder positioning on guide pages.
- Include the Hunter release version and build-supplied source revision in container labels for deployment reporting.
- Validation: all 124 regression tests pass; SEO coverage includes canonical redirects, structured-data escaping, breadcrumb hierarchy, internal links and unavailable-guide indexing.

## 0.10.65

- Add a lightweight `/healthz` endpoint that returns the installed application version for monitoring and deployment checks.
- Health requests bypass database access, eBay requests and page rendering, and return uncached JSON.
- This is an HTTP liveness check, not a guarantee that eBay authentication or background research is healthy.
- Validation: HTTP endpoint tests cover response content, no-cache headers and independence from database/page rendering; all 122 regression tests passed before deployment.

## 0.10.64

- Add crawlable buying categories, evidence-backed model price guides, a sitemap,
  robots endpoint and a homepage link to the guide hub.
- Publish model guides only with sufficient recent, deduplicated GBP sold evidence.

## 0.10.33

### Brand and laptop-family search pages
- Added dynamic SEO pages targeting Lenovo, ThinkPad, Dell, Dell Latitude, HP, HP EliteBook and Microsoft Surface Pro searches.
- Brand/family pages reuse LaptopLander's live qualifying deal data and fresh SOLD valuation evidence rather than static affiliate-style content.
- Added unique titles, descriptions, H1 copy and canonical URLs for each search intent.
- Added the new pages to the XML sitemap and strengthened internal links from the homepage and related-deals navigation.
- All pages retain the explicit distinction that LaptopLander finds deals rather than selling laptops.

## 0.10.32

### Search landing pages
- Added permanent, server-rendered SEO landing pages for `/cheap-laptops`, `/used-laptops`, `/laptops-under-200` and `/laptops-under-300`.
- Each page has unique search-focused metadata, canonical URL, H1, explanatory copy and CollectionPage structured data.
- Landing pages show current qualifying LaptopLander deals from the database; budget pages enforce the stated delivered-price ceiling.
- Every page explicitly states that LaptopLander finds deals rather than selling laptops.
- Added crawlable internal links between landing pages and from the homepage, and included all new pages in the sitemap.

## 0.10.31

### SEO and public positioning
- Repositioned the homepage around finding cheap laptops and used laptop deals while making clear that LaptopLander is a deal finder, not a laptop seller.
- Added a search-focused title, meta description, canonical URL, Open Graph and social metadata.
- Added WebSite structured data and consistent public `LaptopLander` branding.
- Added `/robots.txt` and `/sitemap.xml` routes.
- Marked diagnostics, analytics and settings pages `noindex,nofollow`.
- Added canonical metadata to the privacy notice.

## 0.10.29

### Evidence freshness, rule seeding and public hardening
- Persist the newest `collected_at` timestamp from the exact SOLD evidence set used by each valuation and gate public deals/alerts on that timestamp.
- Added a case-insensitive sold-model expression index and compatibility backfill for existing valuations.
- Prioritise currently displayed SOLD deals by evidence age so refresh work is less likely to starve.
- Built-in classifier defaults are now seeded once; later user deletions survive restarts.
- Validate public valuation-evidence item IDs and return a controlled 500 fragment on evidence-rendering failures.
- Replaced detailed public infrastructure errors with a generic delayed-data notice.
- Added analytics-consent withdrawal and `_ga*` cookie cleanup.
- Removed dead dashboard/settings code and the unused `shlex` import.
- Stopped persisting the live eBay SID cookie; the app now reads only its hash from helper status.
- Hardened Product Research URL validation against malformed ports.

## 0.10.28

### Valuation freshness and privacy
- Public deal tables and live-deal polling now require recent SOLD evidence within the configured sold-cache age.
- Public valuation age is based on the newest matching sold comparable's `collected_at`, not the last research attempt.
- Removed the obsolete `product-research.curl` prerequisite from valuation processing; Chromium remains the Product Research transport.
- Google Analytics is now loaded only after explicit analytics consent.
- Added a public privacy notice and updated the Product Research pause banner.

## 0.10.27

### Fault rules, public endpoint hardening and scoring
- Added plural `hinges` and `keycaps` moderate fault rules and revision-driven reanalysis.
- Preserved SOLD/ACTIVE valuation provenance when classifier rules change.
- Cached compiled fault patterns per rules revision.
- Added application throttling and caching for public evidence/live-deal endpoints.
- Kept price-refresh scoring consistent with the sold-valuation Q1 bonus.
- Added expiry cleanup for in-memory analytics/login rate-limit keys.

## 0.10.26

### Valuation provenance, proxy handling and Product Research IPC
- Prevented active asking-price fallback valuations from generating deal economics.
- Tightened fault-negation handling so unrelated negated phrases do not hide real faults.
- Added trusted-proxy handling for application rate-limit client keys.
- Validated Product Research browser IPC requests and bounded browser fetch time.

## 0.10.25

### Operational hardening
- Protected diagnostics with administrator authentication.
- Added application-side analytics and login throttling.
- Added public dashboard caching and analytics retention.
- Treats silent Product Research parse failures as errors rather than fresh zero-result searches.
- Added startup persistent-log rotation.

## 0.10.24

### Product Research IPC
- Prevented timed-out Product Research IPC requests from deleting a newer request file.
- Added matching request-ID checks to helper cleanup.

## 0.10.23

### Deal economics and promotion
- Recomputed deal economics when listing prices change.
- Tightened fault phrase matching and negation handling.
- Allowed refurbished laptops through ordinary-laptop filtering.
- Added stricter promotion eligibility for hero placement and Telegram alerts.

## 0.10.22

### Reanalysis valuation recovery
- Recalculate valuation immediately after classifier reanalysis.
- Recover valuations blanked by the earlier reanalysis path.

## 0.10.21

### Reanalysis priority
- Prioritised visible deals, auctions and stale classifier rows in the reanalysis queue.

## 0.10.20

### Windows 11 classification
- Classifies supported older Intel Core-i families as unofficial Windows 11 candidates even when benchmark data is absent or below the former performance gate.
- Added the `Win11 unofficial` dashboard badge and caveat wording.

## 0.10.6

### Telegram routing
- Product Research block/challenge notifications now go to the private administrator chat.
- Product Research recovery notifications now go to the private administrator chat.
- Public Telegram notifications remain reserved for qualifying laptop deals.
- Added `TELEGRAM_ADMIN_CHAT_ID`.

## 0.10.5

### Durable Product Research state
- Moved adaptive Product Research rate state into SQLite.
- Moved Product Research circuit-breaker state into SQLite.
- Learned request pacing now survives application redeploys.
- Legacy JSON state can be migrated into SQLite.
- Browser/helper IPC remains file-based.

## 0.10.3

### Product Research circuit breaker
- Added progressive cooldowns following repeated eBay Product Research challenges.
- Preserved the valuation backlog while Product Research is unavailable.
- Tightened Chromium recovery detection.
- Successful Product Research access resets challenge escalation.

## 0.10.2

### Recovery workflow
- Added Product Research block/recovery notifications.
- Added browser-assisted recovery signalling.
- Added Chromium GUI diagnostics support.

## 0.10.1

### Challenge protection
- Added a Product Research circuit breaker.
- Browse API discovery continues independently while Product Research is paused.

## 0.10.0

### Chromium Product Research
- Moved Product Research requests into the authenticated Chromium browser context.
- Added browser request/response IPC.
- Added explicit eBay anti-bot/challenge detection.

## 0.9.x

### Valuation and UI development
- Expanded sold-evidence handling.
- Improved CPU/model/specification extraction and confidence handling.
- Added fault-aware valuation behaviour.
- Added Product Research caching and reanalysis controls.
- Added Telegram deal alerts.
- Added Laptop Lander branding and dashboard improvements.

## 0.8.0

### Conservative valuation model
- Strengthened sold-comparable requirements.
- Improved deduplication and condition filtering.
- Tightened model, CPU, RAM, storage, display and GPU matching.
- Improved freshness and confidence handling.

For individual patch-level changes, see the Git commit history.
