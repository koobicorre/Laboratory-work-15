$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$file = Get-ChildItem backups -Filter 'journal_*.sql' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (!$file) { throw 'Run backup first' }
docker compose cp $file.FullName db:/tmp/journal_restore.sql
if ($LASTEXITCODE -ne 0) { throw 'Copy failed' }
docker compose exec -T db dropdb -U university_user --if-exists university_restore
if ($LASTEXITCODE -ne 0) { throw 'dropdb failed' }
docker compose exec -T db createdb -U university_user university_restore
if ($LASTEXITCODE -ne 0) { throw 'createdb failed' }
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U university_user -d university_restore -f /tmp/journal_restore.sql
if ($LASTEXITCODE -ne 0) { throw 'Restore failed' }
docker compose exec -T db psql -U university_user -d university_restore -c 'SELECT * FROM grades ORDER BY id;'
