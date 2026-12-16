#!/usr/bin/env bash
# Requires: PASTERLINK_API_KEY. Optional: PASTERLINK_API_URL (default https://pasterlink.com/api/v1).
set -euo pipefail
: "${PASTERLINK_API_KEY:?Set PASTERLINK_API_KEY to your API key}"
API="${PASTERLINK_API_URL:-https://pasterlink.com/api/v1}"

# Earnings summary. All amounts are in cents.
curl -sS --fail-with-body "$API/earnings" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json"
echo
