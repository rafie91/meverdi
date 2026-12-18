# Development and launch runbook

## Local development

Python 3.12 recommended.

    python -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    export DJANGO_DEBUG=1
    python manage.py migrate
    python manage.py seed_sources
    python manage.py createsuperuser
    python manage.py test
    python manage.py runserver

SQLite is for local development/testing only. Never expose the development server publicly.

## Exchange collectors

A single dated bulletin can be inspected with:

    python manage.py collect_exchange gaziantep 2026-10-28 --live
    python manage.py collect_exchange nizip 2026-12-17 --live

Alternatively supply --html /path/to/authorized-local-bulletin.html instead of --live. Default is dry run; no rows stored. Date, table header, price range, unit and turnover/weight reconciliation must pass. --store requires approved reuse rights and creates drafts only, never public prices. Do not scrape restricted or paywalled data. Request permission and verify rate limits before scheduling.

## Production prerequisites

- Confirm naming rights, publisher identity, editorial ownership, privacy and corrections contacts.
- Review source reuse and editorial workflows, add revision history, backups, monitoring and security checks.
- Provision a separate PostgreSQL database and isolated MEVERDI containers. Copy .env.example to .env locally and fill unique strong secrets. Keep indexing disabled.
- Use Docker Compose to build and start db; run migrations and seed_sources; create superuser via interactive command; collect static files. Ensure the static volume is writable to the application user and readable by the trusted reverse proxy.
- Configure TLS and reverse proxy on the existing OVH server; do not modify other sites. Proxy must overwrite X-Forwarded-Proto before enabling TRUST_PROXY_HTTPS. Serve /static/ from collected assets. Validate host redirects and canonical URLs. No deployment until these steps have been verified.
- Once substantial rights-cleared content is reviewed and launch prerequisites met, enable MEVERDI_PUBLIC_INDEXING=1; check robots, sitemap, metadata, structured data and actual rendering. Submit to Search Console and Bing Webmaster. Monitor results and real referral traffic.

## Editorial queue and historical batches

    python manage.py collect_news --live
    python manage.py collect_news --live --store
    python manage.py backfill_exchange nizip 2024-01-01 2024-12-31 --directory /path/to/authorized/archive

News discovery stores only metadata in the private NewsCandidate admin queue; review each source and author original reporting as a separate Article. Duplicate URLs are ignored. Nothing is published automatically. Archive imports default to dry-run; --store requires approved source rights and creates only drafts. For live daily backfill use a maximum of 31 calendar days and at least five seconds between requests; the first rejected bulletin stops the live batch. See [source rights review](source-rights-review.md).

## Existing staging refresh

Review a green main commit, obtain the updated ops script on the authorized OVH host, then run `bash ops/refresh_staging.sh <full-reviewed-main-commit-sha>` from the existing repository. The script backs up only the MEVERDI database, requires staging noindex and a clean fast-forward checkout, and verifies the internal pages. It has not yet been executed against the server for the new release. Once the refreshed site and private queue pass checks, install the two ops/meverdi-news systemd units and enable the timer if authorized. Proposed cadence: 06:30 UTC daily with up to 5 minutes jitter. It is not enabled yet. Source-specific collection permissions must be observed. See [production checklist](production-checklist.md).
