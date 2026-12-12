Set-Location (Join-Path $PSScriptRoot '..')
Write-Host 'Container status:'
docker compose ps
Write-Host 'Application logs:'
docker compose logs --tail=20
