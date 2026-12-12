#!/bin/bash
set -e
cd "$(dirname "$0")/.."
mkdir -p backups
file="backups/journal_$(date +%Y-%m-%d_%H-%M-%S).sql"
if docker compose exec -T db pg_dump -U university_user -d university > "$file"; then
  find backups -name 'journal_*.sql' -type f -mtime +30 -delete
  echo "Backup: $file"
else
  rm -f "$file"
  exit 1
fi
