#!/usr/bin/env bash
# Requires: PASTERLINK_API_KEY. Optional: PASTERLINK_API_URL (default https://pasterlink.com/api/v1).
set -euo pipefail
: "${PASTERLINK_API_KEY:?Set PASTERLINK_API_KEY to your API key}"
API="${PASTERLINK_API_URL:-https://pasterlink.com/api/v1}"

# Change a paste's title and remove its password. Send only the fields to change.
# Usage: ./update-paste.sh <slug> [new title]
SLUG="${1:?Usage: $0 <slug> [new title]}"
TITLE="${2:-Updated title}"
BODY=$(printf '{"title": %s, "password": null}' "$(printf '%s' "$TITLE" | sed 's/\\/\\\\/g; s/"/\\"/g; s/^/"/; s/$/"/')")

curl -sS --fail-with-body -X PATCH "$API/pastes/$SLUG" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -d "$BODY"
echo
