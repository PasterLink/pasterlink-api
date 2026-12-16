"""Create a paste safely: retry on rate limits and network errors without duplicates.

The same Idempotency-Key is sent on every attempt, so if a response is lost after
the paste was created, the retry gets the original response back (within 60 s)
instead of creating a second paste.

Usage: PASTERLINK_API_KEY=... python create_paste.py "Paste body" ["Optional title"]
"""
import os
import sys
import time
import uuid

import requests

API = os.environ.get("PASTERLINK_API_URL", "https://pasterlink.com/api/v1")
KEY = os.environ.get("PASTERLINK_API_KEY") or sys.exit("Set PASTERLINK_API_KEY to your API key.")
MAX_ATTEMPTS = 5
MAX_WAIT_SECONDS = 120


def create_paste(body: str, title: str | None = None) -> dict:
    payload = {"body": body}
    if title:
        payload["title"] = title
    headers = {
        "Authorization": f"Bearer {KEY}",
        "Accept": "application/json",
        "Idempotency-Key": str(uuid.uuid4()),
    }

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.post(f"{API}/pastes", json=payload, headers=headers, timeout=30)
        except (requests.ConnectionError, requests.Timeout):
            if attempt == MAX_ATTEMPTS:
                raise
            time.sleep(2 ** attempt)
            continue

        if response.status_code == 429:
            wait = float(response.headers.get("Retry-After", 2 ** attempt))
            if attempt == MAX_ATTEMPTS or wait > MAX_WAIT_SECONDS:
                raise RuntimeError("Rate limited; try again later.")
            print(f"Rate limited, waiting {wait:.0f}s...", file=sys.stderr)
            time.sleep(wait)
            continue

        if response.status_code >= 400:
            error = response.json().get("error", {})
            details = "; ".join(f"{field}: {' '.join(msgs)}" for field, msgs in error.get("details", {}).items())
            raise RuntimeError(f"{response.status_code} {error.get('code')}: {error.get('message')} {details}".strip())

        return response.json()

    raise RuntimeError("unreachable")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    paste = create_paste(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(paste["url"])
