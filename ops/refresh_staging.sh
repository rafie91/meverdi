#!/usr/bin/env bash
# Run only on the existing, authorized MEVERDI staging server.
set -euo pipefail
umask 077
cd /opt/meverdi/src
expected="${1:-}"
[[ "$expected" =~ ^[0-9a-f]{40}$ ]] || { echo "Usage: bash ops/refresh_staging.sh <reviewed-main-commit-sha>"; exit 2; }
[[ -f .env ]] || { echo "Existing staging env required"; exit 1; }
grep -qx 'MEVERDI_PUBLIC_INDEXING=0' .env || { echo "Refusing to refresh an indexable site"; exit 1; }
[[ -z "$(git status --porcelain)" ]] || { echo "Working tree is not clean"; exit 1; }
[[ "$(git branch --show-current)" == main ]] || { echo "Expected main branch"; exit 1; }
exec 9>/opt/meverdi/.refresh.lock
flock -n 9 || { echo "Another refresh is active"; exit 1; }
compose() { sudo -n docker compose -p meverdi-staging "$@"; }
git fetch origin main
[[ "$(git rev-parse origin/main)" == "$expected" ]] || { echo "Remote commit differs from reviewed revision"; exit 1; }
git merge-base --is-ancestor HEAD "$expected" || { echo "Not a fast-forward update"; exit 1; }
mkdir -p /opt/meverdi/backups
backup="/opt/meverdi/backups/staging-$(date -u +%Y%m%dT%H%M%SZ).sql"
compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$backup.partial"
test -s "$backup.partial"
mv "$backup.partial" "$backup"
git merge --ff-only "$expected"
compose build web
compose run --rm -T web python manage.py check
compose run --rm -T web python manage.py makemigrations --check --dry-run
compose run --rm -T web python manage.py migrate --noinput
compose run --rm -T web python manage.py seed_sources
compose run --rm -T web python manage.py collectstatic --noinput
compose up -d --no-deps web
for path in / /prices/ /news/ /sources/ /methodology/; do
  curl --retry 5 --retry-all-errors --retry-delay 2 --max-time 10 -fsS \
    -H 'Host: meverdi.com' -H 'X-Forwarded-Proto: https' "http://127.0.0.1:18081$path" -o /dev/null
  echo "HTTP OK $path"
done
curl -fsS -H 'Host: meverdi.com' -H 'X-Forwarded-Proto: https' http://127.0.0.1:18081/robots.txt | grep -Fx 'Disallow: /'
echo "Staging refreshed to $expected; indexing remains off."
compose ps
