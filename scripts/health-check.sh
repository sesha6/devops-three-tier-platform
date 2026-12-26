#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8080}"

echo "Checking liveness..."
curl --fail --silent --show-error "$BASE_URL/healthz"
echo
echo "Checking readiness..."
curl --fail --silent --show-error "$BASE_URL/readyz"
echo
echo "Listing tasks..."
curl --fail --silent --show-error "$BASE_URL/api/tasks"
echo
