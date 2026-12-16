"""Every example runs end to end against the local mock API (no real key, no production data)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
needs_curl = pytest.mark.skipif(not (shutil.which("curl") and shutil.which("bash")), reason="curl/bash not installed")
needs_node = pytest.mark.skipif(not shutil.which("node"), reason="node not installed")


def run(cmd, api, key="test-creator-key", ok=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PASTERLINK_")}
    env.update(PASTERLINK_API_URL=api, PASTERLINK_API_KEY=key, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
    if ok:
        assert p.returncode == 0, f"{cmd}\nstdout: {p.stdout}\nstderr: {p.stderr}"
    return p


def test_examples_default_to_production_and_need_a_key():
    for f in [*EX.glob("curl/*.sh"), *EX.glob("python/*.py"), *EX.glob("javascript/*.mjs")]:
        text = f.read_text(encoding="utf-8")
        assert "https://pasterlink.com/api/v1" in text, f"{f.name}: default base URL"
        assert "PASTERLINK_API_KEY" in text, f"{f.name}: key must come from the environment"
        assert "plk_live_" not in text, f"{f.name}: no key-shaped literals"


# ------------------------------------------------------------------ cURL
@needs_curl
def test_curl_workflow(api):
    created = json.loads(run(["bash", "examples/curl/create-paste.sh"], api).stdout)
    slug = created["slug"]
    assert json.loads(run(["bash", "examples/curl/get-paste.sh", slug], api).stdout)["slug"] == slug
    listed = json.loads(run(["bash", "examples/curl/list-pastes.sh"], api).stdout)
    assert listed["meta"]["total"] == 1
    updated = json.loads(run(["bash", "examples/curl/update-paste.sh", slug, 'A "quoted" title'], api).stdout)
    assert updated["title"] == 'A "quoted" title'
    assert json.loads(run(["bash", "examples/curl/delete-paste.sh", slug], api).stdout)["message"] == "Paste deleted."
    for script in ("profile.sh", "analytics.sh", "earnings.sh"):
        json.loads(run(["bash", f"examples/curl/{script}"], api).stdout)
    headers = run(["bash", "examples/curl/show-headers.sh"], api).stdout.lower()
    assert "x-api-version: 1" in headers and "x-ratelimit-remaining" in headers


@needs_curl
def test_curl_idempotent_create_replays(api):
    env_key = {"IDEMPOTENCY_KEY": "fixed-key-1"}
    os.environ.update(env_key)
    try:
        first = run(["bash", "examples/curl/create-paste.sh"], api).stdout
        second = run(["bash", "examples/curl/create-paste.sh"], api).stdout
    finally:
        os.environ.pop("IDEMPOTENCY_KEY")
    assert first == second


@needs_curl
def test_curl_fails_on_errors(api):
    p = run(["bash", "examples/curl/get-paste.sh", "doesNotExist"], api, ok=False)
    assert p.returncode != 0 and "NOT_FOUND" in p.stdout
    p = run(["bash", "examples/curl/profile.sh"], api, key="bad", ok=False)
    assert p.returncode != 0 and "UNAUTHORIZED" in p.stdout


# ------------------------------------------------------------------ Python
PY = [sys.executable, "-I"]


def test_python_workflow(api):
    out = run(PY + ["examples/python/verify_key.py"], api).stdout
    assert "Key OK" in out and "Creator Mode: unlocked" in out
    url = run(PY + ["examples/python/create_paste.py", "Hello", "Title"], api).stdout.strip()
    slug = url.rsplit("/", 1)[1]
    assert url == f"https://pasterlink.com/paste/{slug}"
    assert slug in run(PY + ["examples/python/list_all_pastes.py"], api).stdout
    assert "password protected: True" in run(PY + ["examples/python/update_paste.py", slug, "--password", "pw"], api).stdout
    assert "password protected: False" in run(PY + ["examples/python/update_paste.py", slug, "--remove-password"], api).stdout
    assert "Paste deleted." in run(PY + ["examples/python/delete_paste.py", slug], api).stdout
    assert "Period 30days" in run(PY + ["examples/python/analytics_report.py", "30days"], api).stdout


def test_python_list_walks_all_pages(api):
    for i in range(30):
        run(PY + ["examples/python/create_paste.py", f"p{i}"], api)
    p = run(PY + ["examples/python/list_all_pastes.py"], api)
    assert len(p.stdout.strip().splitlines()) == 30 and "30 paste(s)" in p.stderr


def test_python_create_retries_after_429(api):
    p = run(PY + ["examples/python/create_paste.py", "Hello"], api, key="test-ratelimit-key")
    assert p.stdout.startswith("https://pasterlink.com/paste/") and p.stderr.count("Rate limited") == 2


def test_python_reports_errors_from_the_envelope(api):
    p = run(PY + ["examples/python/verify_key.py"], api, key="test-regular-key", ok=False)
    assert p.returncode != 0 and "Creator account required." in p.stderr
    p = run(PY + ["examples/python/update_paste.py", "otherUs1", "--title", "x"], api, ok=False)
    assert "403 FORBIDDEN" in p.stderr


# ------------------------------------------------------------------ JavaScript
@needs_node
def test_javascript_workflow(api):
    out = run(["node", "examples/javascript/verify-key.mjs"], api).stdout
    assert "Key OK" in out and "API version: 1" in out
    url = run(["node", "examples/javascript/create-paste.mjs", "Hello", "Title"], api).stdout.strip()
    slug = url.rsplit("/", 1)[1]
    assert slug in run(["node", "examples/javascript/list-all-pastes.mjs"], api).stdout
    out = run(["node", "examples/javascript/update-paste.mjs", slug, "New title", "--remove-password"], api).stdout
    assert '"New title"' in out
    assert "Paste deleted." in run(["node", "examples/javascript/delete-paste.mjs", slug], api).stdout
    assert "Period 6months" in run(["node", "examples/javascript/analytics-report.mjs", "6months"], api).stdout


@needs_node
def test_javascript_create_retries_after_429(api):
    p = run(["node", "examples/javascript/create-paste.mjs", "Hello"], api, key="test-ratelimit-key")
    assert p.stdout.startswith("https://pasterlink.com/paste/") and p.stderr.count("Rate limited") == 2


@needs_node
def test_javascript_reports_errors(api):
    p = run(["node", "examples/javascript/delete-paste.mjs", "otherUs1"], api, ok=False)
    assert p.returncode != 0 and "403 FORBIDDEN" in p.stderr
