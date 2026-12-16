#!/usr/bin/env bash
# Requires: PASTERLINK_API_KEY. Optional: PASTERLINK_API_URL (default https://pasterlink.com/api/v1).
set -euo pipefail
: "${PASTERLINK_API_KEY:?Set PASTERLINK_API_KEY to your API key}"
API="${PASTERLINK_API_URL:-https://pasterlink.com/api/v1}"

# Show the response headers that matter for clients: API version and rate limit.
curl -sS -o /dev/null -D - "$API/profile" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json" | grep -iE '^(HTTP/|x-api-version|x-ratelimit-|retry-after|sunset|deprecation)'
