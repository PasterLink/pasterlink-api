"""The Postman collection is importable, covers every API operation, holds no secrets and passes against the mock."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COLLECTION = json.loads((ROOT / "postman" / "PasterLink-API-v1.postman_collection.json").read_text(encoding="utf-8"))
ENVIRONMENT = json.loads((ROOT / "postman" / "PasterLink.postman_environment.json").read_text(encoding="utf-8"))
METHODS = {"get", "post", "put", "patch", "delete"}


def requests_in(node):
    for item in node.get("item", []):
        if "request" in item:
            yield item
        yield from requests_in(item)


def test_collection_format():
    assert COLLECTION["info"]["schema"] == "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    assert COLLECTION["auth"] == {"type": "bearer", "bearer": [{"key": "token", "value": "{{apiKey}}", "type": "string"}]}
    ids = [i["id"] for i in requests_in(COLLECTION)]
    assert len(ids) == len(set(ids))
    for item in requests_in(COLLECTION):
        r = item["request"]
        assert r["url"]["raw"].startswith("{{baseUrl}}/"), item["name"]
        assert {"key": "Accept", "value": "application/json"} in r["header"], item["name"]
        assert item["event"][-1]["listen"] == "test" and item["event"][-1]["script"]["exec"], item["name"]
        if "body" in r:
            json.loads(r["body"]["raw"])


def test_collection_covers_every_spec_operation(spec):
    def norm(path):
        return re.sub(r"\{[^}]+\}", "{}", re.sub(r"\{\{[^}]+\}\}", "{}", path))

    in_spec = {(m.upper(), norm(p)) for p, item in spec["paths"].items() for m in item if m in METHODS}
    in_collection = set()
    for item in requests_in(COLLECTION):
        path = "/" + "/".join(item["request"]["url"]["path"])
        if "this-paste-does-not-exist" in path:
            path = "/pastes/{}"
        in_collection.add((item["request"]["method"], norm(path)))
    assert in_spec <= in_collection, f"missing from Postman: {in_spec - in_collection}"
    assert in_collection <= in_spec, f"not in the spec: {in_collection - in_spec}"


def test_environment_template_has_no_secret():
    values = {v["key"]: v for v in ENVIRONMENT["values"]}
    assert values["baseUrl"]["value"] == "https://pasterlink.com/api/v1"
    assert values["apiKey"]["value"] == "" and values["apiKey"]["type"] == "secret"


NEWMAN = shutil.which("newman") or (ROOT / "node_modules" / ".bin" / "newman")


@pytest.mark.skipif(not Path(str(NEWMAN)).exists(), reason="newman not installed (npm ci)")
def test_collection_passes_against_mock(api):
    p = subprocess.run(
        [str(NEWMAN), "run", "postman/PasterLink-API-v1.postman_collection.json",
         "-e", "postman/PasterLink.postman_environment.json",
         "--env-var", f"baseUrl={api}", "--env-var", "apiKey=test-creator-key",
         "--reporters", "cli", "--color", "off", "--disable-unicode"],
        cwd=ROOT, capture_output=True, text=True, timeout=120,
    )
    assert p.returncode == 0, p.stdout[-4000:] + p.stderr[-2000:]
