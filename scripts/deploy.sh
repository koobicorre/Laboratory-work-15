#!/bin/bash
set -e
cd "$(dirname "$0")/.."
echo 'Starting deployment...'
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
echo 'Deployment completed.'
