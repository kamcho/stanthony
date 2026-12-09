# St. Anthony SEO Package — Design

**Date:** 2026-11-30  
**Status:** Approved  
**Approach:** Django-native SEO layer (no new pip packages)

## Goals

- Improve ranking for **local clinic search** (Abossi / Trans Mara East / Narok) and **service keywords** (outpatient, maternity, lab, imaging, CCC/PMTCT/HTS, etc.).
- Ship a complete technical SEO package: meta tags, Open Graph/Twitter, canonical URLs, sitemap, robots.txt, structured data, and correct indexing rules for public vs private pages.
- Keep existing page structure — **no dedicated service landing pages** (meta + schema only).

## Non-goals

- Google Business Profile setup or Google Ads.
- Search Console / Analytics UI (optional env-based verification meta may be added later).
- Blog or new marketing content pages.
- New pip dependencies (`django-meta`, etc.).

## Architecture

| Piece | Role |
|---|---|
| Settings + context processor | Site-wide SEO defaults: name, default description, locale, NAP, canonical host, default OG image |
| `templates/base.html` blocks | `meta_description`, Open Graph, Twitter Card, canonical, robots, JSON-LD |
| Per-page template overrides | Unique title + description on public pages |
| `django.contrib.sitemaps` | Dynamic `/sitemap.xml` for public URLs only |
| `robots.txt` view | Crawl rules + sitemap pointer |
| JSON-LD | `MedicalClinic` on homepage; light `WebPage` elsewhere; optional `JobPosting` on career detail |

Canonical host: **`https://www.stanthonyhcabossi.org`**. All canonical, OG `url`, and sitemap absolute URLs use this host.

## Meta & social

### Defaults (fallback)

- Title pattern: `{Page} — St. Anthony's Health Centre Abossi` (homepage may omit the page prefix or use a local-intent primary title).
- Default description: faith-based 24/7 care in Abossi, Trans Mara East, Narok County — outpatient, maternity, laboratory, imaging, HIV services; phone 0739 983 657.
- `og:type`: `website`
- `twitter:card`: `summary_large_image`
- Default `og:image` / `twitter:image`: site logo (or configurable via `SEO_OG_IMAGE`)

### Page-specific focus

| URL | Focus |
|---|---|
| `/` | Health centre Abossi / Narok; services + book appointment |
| `/about/` | Since 1987, Little Sisters, community care |
| `/gallery/` | Facilities & community life |
| `/careers/` | Jobs at the health centre |
| `/careers/<slug>/` | Job title + Abossi / Narok location |

Each public page sets a unique `<title>` and meta description (~150–160 characters) that weave local and relevant service terms without keyword stuffing.

### Private pages

`/login/`, `/manage/*` (and related manage templates): `noindex,nofollow`. Titles may stay as today.

## Sitemap

**Included**

- `/`
- `/about/`
- `/gallery/`
- `/careers/`
- Active career detail pages (`/careers/<slug>/`)

**Excluded**

- `/book/` (POST-only appointment endpoint)
- `/login/`, `/logout/`
- `/manage/*`
- `/admin/*`
- Media/static asset URLs

Priorities/changefreq: homepage highest; about/gallery/careers medium; career details lower. Career detail `lastmod` uses `Career.updated_at`. Static public pages omit `lastmod`.

Serve at: `https://www.stanthonyhcabossi.org/sitemap.xml`

## robots.txt

Serve at `/robots.txt`:

```
User-agent: *
Allow: /
Disallow: /admin/
Disallow: /manage/
Disallow: /login/
Disallow: /book/

Sitemap: https://www.stanthonyhcabossi.org/sitemap.xml
```

## Structured data (JSON-LD)

### Homepage — `MedicalClinic`

- `@type`: `MedicalClinic` only (do not dual-type)
- `name`, `url`, `logo`, `image`
- `telephone`: `+254739983657`
- `email`: `info@stanthonyhcabossi.org` (domain mailbox; footer may still show legacy Gmail for humans)
- `address`: PostalAddress — Abossi – Ndanai Road, Trans Mara East, Narok County; P.O. Box 173-20404, Ndanai; Kenya
- `openingHoursSpecification`: all seven days, `opens` 00:00 / `closes` 23:59
- `hasOfferCatalog` listing homepage services: out-patient, in-patient, maternity & MCH, laboratory, X-ray & ultra-sound, CCC / PMTCT / HTS, referral
- Include `geo` only if accurate coordinates already exist in maps/settings config; never invent coordinates

### Other public pages

- `WebPage` with `name`, `description`, `url`
- `BreadcrumbList` on about, gallery, careers, career detail

### Career detail

- Emit `JobPosting` for active career detail pages using title, description, `datePosted` from `posted_at`, optional `validThrough` from `closing_date`, `hiringOrganization` = clinic, `jobLocation` from `location` (default Abossi / Narok)

## Implementation touchpoints

1. **`config/settings.py`**
   - Add SEO-related settings: `SITE_NAME`, `SITE_CANONICAL_HOST` (default `https://www.stanthonyhcabossi.org`), `SEO_DEFAULT_DESCRIPTION`, `SEO_OG_IMAGE` (path or absolute URL), NAP fields as needed.
   - Add `django.contrib.sitemaps` to `INSTALLED_APPS`.

2. **`config/context_processors.py`**
   - Extend existing processor or add `seo` processor exposing defaults + absolute canonical base for templates.

3. **`templates/base.html`**
   - Blocks: description, robots, canonical, Open Graph, Twitter, extra JSON-LD.
   - Emit sensible defaults when blocks are empty.

4. **Public templates**
   - Override title + description (and page-level JSON-LD where needed) on index, about, gallery, careers, career_detail.

5. **`home/sitemaps.py` + URL wiring**
   - StaticViewSitemap for fixed public pages; CareerSitemap for active careers.
   - `path('sitemap.xml', ...)`, `path('robots.txt', ...)`.

6. **`.env.hostinger.example`**
   - Document `SITE_CANONICAL_HOST`, optional `SEO_OG_IMAGE`, optional future `GOOGLE_SITE_VERIFICATION`.

7. **Tests**
   - robots.txt contains Sitemap line and Disallow rules.
   - sitemap.xml returns 200 and includes `/` and `/about/`.
   - Public homepage HTML includes meta description and JSON-LD `MedicalClinic`.
   - Manage/login response (or rendered template path) includes `noindex`.

## Error handling & edge cases

- Missing OG image file: fall back to logo static path; never emit empty `og:image` if a default exists.
- Empty careers queryset: sitemap still lists `/careers/` only.
- Invalid or missing `SITE_CANONICAL_HOST`: default to `https://www.stanthonyhcabossi.org`.
- Do not index query-string variants; canonical always strips to clean path.

## Success criteria

- `/robots.txt` and `/sitemap.xml` live and correct after deploy.
- Every public page has unique title + meta description + canonical.
- Homepage exposes valid `MedicalClinic` JSON-LD with NAP and services.
- Staff/auth areas are `noindex`.
- No new dependencies; existing performance asset pipeline unchanged.
