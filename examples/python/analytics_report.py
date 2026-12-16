"""Print a short analytics report for all your pastes.

Usage: PASTERLINK_API_KEY=... python analytics_report.py [7days|30days|6months]
"""
import os
import sys

import requests

API = os.environ.get("PASTERLINK_API_URL", "https://pasterlink.com/api/v1")
KEY = os.environ.get("PASTERLINK_API_KEY") or sys.exit("Set PASTERLINK_API_KEY to your API key.")
period = sys.argv[1] if len(sys.argv) > 1 else "7days"

response = requests.get(
    f"{API}/analytics",
    params={"period": period},
    headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json"},
    timeout=30,
)
response.raise_for_status()
data = response.json()

print(f"Period {data['period']}: {data['dateRange']['start']} to {data['dateRange']['end']}")
print(f"Views: {data['totals']['views']}  Unique visitors: {data['totals']['unique_visitors']}")
busiest = max(data["daily"], key=lambda day: day["views"], default=None)
if busiest and busiest["views"]:
    print(f"Busiest day: {busiest['date']} ({busiest['views']} views)")
for title, rows, label in (("Top countries", data["countries"], "country"),
                           ("Devices", data["devices"], "device"),
                           ("Top referrers", data["referrers"], "referrer")):
    print(f"\n{title}:")
    for row in rows[:5]:
        print(f"  {row[label]:<30} {row['views']}")
    if not rows:
        print("  (none yet)")
