"""Print every paste on the account by walking all pages (25 per page, newest first).

Usage: PASTERLINK_API_KEY=... python list_all_pastes.py
"""
import os
import sys

import requests

API = os.environ.get("PASTERLINK_API_URL", "https://pasterlink.com/api/v1")
KEY = os.environ.get("PASTERLINK_API_KEY") or sys.exit("Set PASTERLINK_API_KEY to your API key.")


def iter_pastes():
    session = requests.Session()
    session.headers.update({"Authorization": f"Bearer {KEY}", "Accept": "application/json"})
    page = 1
    while True:
        response = session.get(f"{API}/pastes", params={"page": page}, timeout=30)
        response.raise_for_status()
        result = response.json()
        yield from result["data"]
        if result["meta"]["current_page"] >= result["meta"]["last_page"]:
            return
        page += 1


if __name__ == "__main__":
    count = 0
    for paste in iter_pastes():
        count += 1
        # List items have no url field; build it from the slug.
        print(f"{paste['slug']}\t{paste['seen_nbr']} views\thttps://pasterlink.com/paste/{paste['slug']}\t{paste['title'] or ''}")
    print(f"{count} paste(s)", file=sys.stderr)
