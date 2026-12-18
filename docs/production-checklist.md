# Production launch checklist

Current verified staging location from the prior deployment: OVH /opt/meverdi/src, compose project meverdi-staging, loopback port 18081. Do not expose this port, reuse another project's database, or overwrite existing Nginx server blocks.

1. Restore authorized SSH access. On OVH, inspect git status, compose services and available disk; back up the MEVERDI PostgreSQL volume via pg_dump. Keep the .env and backups private.
2. Pull the exact reviewed main commit using git pull --ff-only. Build the web image, run migrations, seed sources, collectstatic, run Django checks, then recreate ONLY the MEVERDI web service. Confirm the database remains healthy, internal pages return HTTP 200, /robots.txt disallows all, and /admin/ is not exposed without proper auth.
3. Confirm control of the registrar/DNS for meverdi.com. Point apex A at the authorized OVH server and www to apex; remove conflicting records only after reviewing their purpose. Verify both with public resolvers. Do not alter MX/TXT for email or unrelated services.
4. Configure a separate Nginx site for this domain. Set proxy Host explicitly and overwrite X-Forwarded-Proto, serve static assets securely, validate nginx -t, obtain a valid certificate, redirect HTTP and alternate hostname to canonical HTTPS. Check existing sites remain healthy.
5. Establish source permissions, naming rights, named publisher and editorial affiliations, corrections contact and privacy notice; load reviewed original articles and verified price series. Configure backup/monitoring and verify production security.
6. Enable MEVERDI_PUBLIC_INDEXING only after release checks and reviewed substantive content. Verify canonical, sitemap HTTP 200, crawlable SSR pages, metadata, structured data and no unintended noindex. Ensure search bots can access the pages, independent of AI training opt-out choices.
7. Add/verify the domain in Google Search Console with the actual DNS verification TXT; register in Bing Webmaster Tools using verified ownership. Submit https://meverdi.com/sitemap.xml only when reachable and valid. Set up IndexNow with the real key file and verified site if desired. Monitor real organic/AI referrals and crawl errors.

DNS, TLS, webmaster verification and production release are external operations, not satisfied merely by a repository commit.
