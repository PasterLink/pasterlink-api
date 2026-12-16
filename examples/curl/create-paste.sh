#!/usr/bin/env bash
# Requires: PASTERLINK_API_KEY. Optional: PASTERLINK_API_URL (default https://pasterlink.com/api/v1).
set -euo pipefail
: "${PASTERLINK_API_KEY:?Set PASTERLINK_API_KEY to your API key}"
API="${PASTERLINK_API_URL:-https://pasterlink.com/api/v1}"

# Create a paste. The Idempotency-Key makes it safe to re-run this exact request
# within 60 seconds: you get the original response back instead of a duplicate.
IDEMPOTENCY_KEY="${IDEMPOTENCY_KEY:-$(uuidgen 2>/dev/null || date +%s%N)}"

curl -sS --fail-with-body -X POST "$API/pastes" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $IDEMPOTENCY_KEY" \
  -d '{"title": "Hello", "body": "Hello from the PasterLink API"}'
echo
