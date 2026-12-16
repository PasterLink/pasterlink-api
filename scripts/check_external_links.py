"""Check that external https links in Markdown, the spec and the Postman files still respond.

Run on a schedule in CI (not on every push, so third-party outages don't block changes).
Template URLs and the API base URL (which needs a key) are skipped.
"""
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = re.compile(r"\{|example\.com|pasterlink\.com/paste/|/api/v1|127\.0\.0\.1|github\.com/PasterLink/pasterlink-api/actions|shields\.io|json-schema\.org|schema\.getpostman\.com")

urls = set()
for path in [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md"), *ROOT.glob("tools/**/*.md"),
             ROOT / "openapi" / "openapi.yaml", *ROOT.glob("postman/*.json")]:
    for url in re.findall(r"https://[^\s)\"'<>`*…|]+", path.read_text(encoding="utf-8")):
        url = url.rstrip(".,;:")
        if url == "https://":
            continue
        if not SKIP.search(url):
            urls.add(url)

failed = []
for url in sorted(urls):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception as e:  # noqa: BLE001
        status = type(e).__name__
    print(f"{status} {url}")
    if status != 200:
        failed.append(url)

sys.exit(1 if failed else 0)
