$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
New-Item -ItemType Directory -Force backups | Out-Null
$stamp = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'
$file = "backups/journal_$stamp.sql"
docker compose exec -T db pg_dump -U university_user -d university -f /tmp/journal_backup.sql
if ($LASTEXITCODE -ne 0) { throw 'pg_dump failed' }
docker compose cp db:/tmp/journal_backup.sql $file
if ($LASTEXITCODE -ne 0) { throw 'copy failed' }
Get-ChildItem backups -Filter 'journal_*.sql' | Where-Object LastWriteTime -lt (Get-Date).AddDays(-30) | Remove-Item
Write-Host "Backup: $file ($((Get-Item $file).Length) bytes)"
