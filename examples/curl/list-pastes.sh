#!/usr/bin/env bash
# Requires: PASTERLINK_API_KEY. Optional: PASTERLINK_API_URL (default https://pasterlink.com/api/v1).
set -euo pipefail
: "${PASTERLINK_API_KEY:?Set PASTERLINK_API_KEY to your API key}"
API="${PASTERLINK_API_URL:-https://pasterlink.com/api/v1}"

# List your pastes, newest first, 25 per page. Usage: ./list-pastes.sh [page]
PAGE="${1:-1}"
curl -sS --fail-with-body "$API/pastes?page=$PAGE" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json"
echo
