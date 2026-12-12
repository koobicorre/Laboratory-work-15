#!/bin/bash
set -e
cd "$(dirname "$0")/.."
docker compose ps
docker compose logs --tail=20
