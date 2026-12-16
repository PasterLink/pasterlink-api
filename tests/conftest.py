import json
import sys
import urllib.request
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mock_server  # noqa: E402


@pytest.fixture(scope="session")
def spec() -> dict:
    return yaml.safe_load((ROOT / "openapi" / "openapi.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def server():
    srv = mock_server.serve(0)
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


@pytest.fixture()
def api(server):
    """Base URL of a freshly reset mock API."""
    urllib.request.urlopen(urllib.request.Request(f"{server}/__reset", method="POST"))
    return f"{server}/api/v1"


def call(api: str, method: str, path: str, key: str = "test-creator-key", body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(api + path, data=data, method=method)
    req.add_header("Accept", "application/json")
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return r.status, dict(r.headers), (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        ctype = e.headers.get("Content-Type", "")
        return e.code, dict(e.headers), (json.loads(raw) if raw and "json" in ctype else raw.decode())
