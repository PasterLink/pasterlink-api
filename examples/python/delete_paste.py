"""Permanently delete one of your pastes.

Usage: PASTERLINK_API_KEY=... python delete_paste.py <slug>
"""
import os
import sys

import requests

API = os.environ.get("PASTERLINK_API_URL", "https://pasterlink.com/api/v1")
KEY = os.environ.get("PASTERLINK_API_KEY") or sys.exit("Set PASTERLINK_API_KEY to your API key.")

if len(sys.argv) != 2:
    sys.exit(__doc__)

response = requests.delete(
    f"{API}/pastes/{sys.argv[1]}",
    headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json"},
    timeout=30,
)
if response.status_code == 404:
    sys.exit("No such paste.")
if response.status_code == 403:
    sys.exit("That paste belongs to another account.")
response.raise_for_status()
print(response.json()["message"])
