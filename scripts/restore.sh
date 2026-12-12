#!/bin/bash
set -e
cd "$(dirname "$0")/.."
file=$(ls -t backups/journal_*.sql | head -n 1)
docker compose exec -T db dropdb -U university_user --if-exists university_restore
docker compose exec -T db createdb -U university_user university_restore
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U university_user -d university_restore < "$file"
docker compose exec -T db psql -U university_user -d university_restore -c 'SELECT * FROM grades ORDER BY id;'
