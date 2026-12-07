#!/usr/bin/env bash
set -euo pipefail
echo "Set ADMIN_EMAIL and ADMIN_PASSWORD in .env, then recreate the API container:"
echo "docker compose up -d --force-recreate api"
