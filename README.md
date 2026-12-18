# MEVERDI

Global pistachio market intelligence — a proposed independent information platform for prices, trade statistics, crop reports and industry news.

## Product objectives

- Publish useful, original, source-attributed market information, not a catalogue or a collection of rewritten headlines.
- Build a historical, auditable price database with stable public URLs and readable tables.
- Make search and AI-answer visibility first-class engineering and editorial acceptance criteria. No ranking or citation is guaranteed.

## Initial scope

English-first server-rendered Django application with PostgreSQL; add professionally reviewed translations later. Docker deployment, automated tests and staging before production. Scope includes price series, market reports, news, crop and trade statistics, methodology, editorial policy, corrections and publisher disclosure. Use a separate database, service and repository from other projects.

## Data integrity

Each published observation must record source and rights status, observed and published timestamps, origin, variety, grade, size, product form, crop year where known, currency, unit, delivery basis, and quote/transaction/benchmark classification. Keep original values and documented conversions. Do not mix incompatible specifications or publish missing values as estimates. Review and approve observations before publication; preserve corrections and provenance. Do not publish private quotations without permission. Any index requires a published methodology, adequate comparable observations, and a stated revision policy. Disclose commercial affiliations and distinguish advertising from reporting.

## Search and AI discovery — release criteria

- Public, crawlable SSR HTML; unique descriptive titles and descriptions; stable canonical URLs; useful internal linking; correct HTTP status codes; accessible mobile layouts.
- XML sitemap with accurate modification dates, robots.txt, and language alternates once translations exist. Keep admin, previews, private data and thin filter combinations out of search indexes. Do not block intended search crawlers. Review AI crawler policies separately from model-training permissions.
- Structured data matching visible content: Organization, BreadcrumbList, Article/NewsArticle and Dataset where appropriate. Validate schema and do not invent facts or markup.
- Clear source links, dates, bylines, methodology, units, definitions and correction notices. Publish readable data tables and permitted CSV exports with persistent series identifiers.
- Measure Search Console indexing and organic performance, Bing Webmaster Tools and IndexNow submissions, referral traffic and available AI citation metrics. Use a repeatable query set and dated observations, not promises of first place.
- Avoid scaled low-value generated pages, copied articles, misleading freshness, fake author biographies and unsupported market claims. Human review for publication.

## Milestones

1. Foundation: Django project, settings, test suite, database models, editorial admin, accessible homepage and SEO foundations.
2. Market prices: source verification, curated observations, filters, charts, downloadable datasets and methodology.
3. News and crop reports: approved source registry, rights-aware ingestion, review queue and original analysis.
4. Trade data and multilingual publishing.
5. Deployment, webmaster verification, monitoring, performance and editorial quality review.

## Official implementation references

- Google Search: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google Search Essentials: https://developers.google.com/search/docs/essentials
- Bing Webmaster Guidelines: https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a
- IndexNow: https://www.indexnow.org/

## Status

Development MVP implemented and tested on the existing Home server (2026-12-18). Django checks, migrations, and 12 automated tests passed. The source registry contains 13 candidates. Gaziantep and Nizip exchange adapters reconciled 11 actual rows in dry runs; the Nizip 2026-12-17 live request passed, while Gaziantep returned a mismatched bulletin date and was rejected. No market data has been published, scheduled collection is disabled, and production deployment has not occurred. See [source research](docs/data-sources.md) and [runbook](docs/runbook.md). Verify naming/trademark rights and publisher disclosures before public launch. No secrets, private customer information or unpublished supplier quotes belong in this repository.


### 2026-12-18 second development update

Implemented the private, deduplicated editorial metadata queue, bounded historical bulletin importer, corrected USDA package normalization, and staged deployment/backup and daily news timer scripts. GitHub Actions passed all 16 tests at commit b2f99a155c9a3db35c4c67a6c8a70ef222904b12. See [source rights review](docs/source-rights-review.md), [production launch checklist](docs/production-checklist.md) and [runbook](docs/runbook.md). The historic source archives have been identified but the actual multi-year dataset has not been downloaded/imported. The refreshed OVH deployment, DNS/TLS, timer activation and webmaster registration remain pending: remote devices are offline and the connected GSC Wizard subscription is inactive. No public release or indexing has been enabled.
