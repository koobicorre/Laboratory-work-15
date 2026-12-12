$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
Write-Host 'Starting deployment...'
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Invalid Compose config' }
docker compose up -d --build --wait
if ($LASTEXITCODE -ne 0) { throw 'Deployment failed' }
docker compose ps
Write-Host 'Deployment completed.'
