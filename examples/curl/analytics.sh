#!/usr/bin/env bash
# Requires: PASTERLINK_API_KEY. Optional: PASTERLINK_API_URL (default https://pasterlink.com/api/v1).
set -euo pipefail
: "${PASTERLINK_API_KEY:?Set PASTERLINK_API_KEY to your API key}"
API="${PASTERLINK_API_URL:-https://pasterlink.com/api/v1}"

# View analytics for all your pastes. Usage: ./analytics.sh [7days|30days|6months]
PERIOD="${1:-7days}"
curl -sS --fail-with-body "$API/analytics?period=$PERIOD" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json"
echo
