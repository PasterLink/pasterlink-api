"""Check that an API key works and show the account's Creator Mode status.

Usage: PASTERLINK_API_KEY=... python verify_key.py
"""
import os
import sys

import requests

API = os.environ.get("PASTERLINK_API_URL", "https://pasterlink.com/api/v1")
KEY = os.environ.get("PASTERLINK_API_KEY") or sys.exit("Set PASTERLINK_API_KEY to your API key.")

response = requests.get(
    f"{API}/profile",
    headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json"},
    timeout=30,
)

if response.status_code == 401:
    sys.exit("The API key is missing, invalid, revoked or expired.")
if response.status_code == 403:
    sys.exit(f"Access refused: {response.json()['error']['message']}")
response.raise_for_status()

profile = response.json()
print(f"Key OK for account #{profile['id']} ({profile['name']})")
print(f"API version: {response.headers.get('X-API-Version')}")
print(f"Creator Mode: {'unlocked' if profile['is_creator'] else 'locked'}")
print(f"Total paste views: {profile['total_paste_views']} (unlock threshold {profile['creator_unlock_threshold']})")
print(f"Rate limit remaining this minute: {response.headers.get('X-RateLimit-Remaining')}")
