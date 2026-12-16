"""Update a paste: change its title and, optionally, set or remove its password.

Usage:
  python update_paste.py <slug> --title "New title"
  python update_paste.py <slug> --password "secret"
  python update_paste.py <slug> --remove-password
"""
import argparse
import os
import sys

import requests

API = os.environ.get("PASTERLINK_API_URL", "https://pasterlink.com/api/v1")
KEY = os.environ.get("PASTERLINK_API_KEY") or sys.exit("Set PASTERLINK_API_KEY to your API key.")

parser = argparse.ArgumentParser()
parser.add_argument("slug")
parser.add_argument("--title")
group = parser.add_mutually_exclusive_group()
group.add_argument("--password")
group.add_argument("--remove-password", action="store_true")
args = parser.parse_args()

changes = {}
if args.title is not None:
    changes["title"] = args.title
if args.password is not None:
    changes["password"] = args.password
if args.remove_password:
    changes["password"] = None  # null removes the password
if not changes:
    sys.exit("Nothing to change.")

response = requests.patch(
    f"{API}/pastes/{args.slug}",
    json=changes,
    headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json"},
    timeout=30,
)
if response.status_code in (403, 404, 422):
    error = response.json()["error"]
    sys.exit(f"{response.status_code} {error['code']}: {error['message']}")
response.raise_for_status()
paste = response.json()
print(f"Updated {paste['url']} (title: {paste['title']!r}, password protected: {paste['password_protected']})")
