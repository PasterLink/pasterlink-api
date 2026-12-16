"""The local mock behaves as the OpenAPI document says, so examples tested against it are tested against the contract."""
import jsonschema
import pytest

from conftest import call

CREATOR, REGULAR = "test-creator-key", "test-regular-key"


def response_schema(spec, method, path, status):
    op = spec["paths"][path][method]
    resp = op["responses"][str(status)]
    if "$ref" in resp:
        node = spec
        for part in resp["$ref"][2:].split("/"):
            node = node[part]
        resp = node
    return resp


def assert_conforms(spec, method, path, status, headers, body):
    resp = response_schema(spec, method, path, status)
    media = resp.get("content", {}).get("application/json")
    assert media, f"{method} {path} {status} has no JSON body in the spec"
    schema = dict(media["schema"], components=spec["components"])
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(body)
    for name in resp.get("headers", {}):
        if name in ("Idempotency-Replay", "Sunset", "Deprecation"):
            continue  # conditional headers
        assert name.lower() in {h.lower() for h in headers}, f"{method} {path} {status}: missing header {name}"


def test_profile(api, spec):
    s, h, b = call(api, "GET", "/profile")
    assert s == 200
    assert_conforms(spec, "get", "/profile", s, h, b)


@pytest.mark.parametrize("period", ["7days", "30days", "6months"])
def test_analytics_periods(api, spec, period):
    s, h, b = call(api, "GET", f"/analytics?period={period}")
    assert s == 200 and b["period"] == period
    assert_conforms(spec, "get", "/analytics", s, h, b)


def test_analytics_unknown_period_falls_back(api):
    s, _, b = call(api, "GET", "/analytics?period=1year")
    assert s == 200 and b["period"] == "7days" and len(b["daily"]) == 7


def test_earnings(api, spec):
    s, h, b = call(api, "GET", "/earnings")
    assert s == 200
    assert_conforms(spec, "get", "/earnings", s, h, b)


def test_paste_lifecycle(api, spec):
    s, h, created = call(api, "POST", "/pastes", body={"title": "T", "body": "Line one\n5 > 3 & done"})
    assert s == 201 and created["status"] is None
    assert created["body"] == "<p>Line one</p><p>5 &gt; 3 &amp; done</p>"
    assert_conforms(spec, "post", "/pastes", s, h, created)
    slug = created["slug"]

    s, h, got = call(api, "GET", f"/pastes/{slug}")
    assert s == 200 and got["status"] == "active"
    assert_conforms(spec, "get", "/pastes/{slug}", s, h, got)

    s, h, listed = call(api, "GET", "/pastes")
    assert s == 200 and [p["slug"] for p in listed["data"]] == [slug]
    assert "url" not in listed["data"][0]
    assert_conforms(spec, "get", "/pastes", s, h, listed)

    s, h, updated = call(api, "PATCH", f"/pastes/{slug}", body={"title": "New", "password": "pw"})
    assert s == 200 and updated["title"] == "New" and updated["password_protected"] is True
    assert_conforms(spec, "patch", "/pastes/{slug}", s, h, updated)
    s, _, updated = call(api, "PATCH", f"/pastes/{slug}", body={"password": None})
    assert updated["password_protected"] is False

    s, h, deleted = call(api, "DELETE", f"/pastes/{slug}")
    assert s == 200 and deleted == {"message": "Paste deleted."}
    assert_conforms(spec, "delete", "/pastes/{slug}", s, h, deleted)
    assert call(api, "GET", f"/pastes/{slug}")[0] == 404


def test_pagination(api, spec):
    for i in range(27):
        call(api, "POST", "/pastes", body={"body": f"paste {i}"})
    s, h, page1 = call(api, "GET", "/pastes?page=1")
    assert page1["meta"] == {"current_page": 1, "last_page": 2, "per_page": 25, "total": 27}
    assert len(page1["data"]) == 25
    s, h, page2 = call(api, "GET", "/pastes?page=2")
    assert len(page2["data"]) == 2
    s, h, page3 = call(api, "GET", "/pastes?page=3")
    assert page3["data"] == [] and page3["meta"]["current_page"] == 3
    assert_conforms(spec, "get", "/pastes", s, h, page3)


@pytest.mark.parametrize("key,status", [(None, 401), ("plk_live_wrong", 401), (REGULAR, 403)])
def test_auth_failures(api, spec, key, status):
    s, h, b = call(api, "GET", "/pastes", key=key)
    assert s == status
    assert "X-API-Version" not in h
    assert_conforms(spec, "get", "/pastes", s, h, b)


def test_ownership_rules(api, spec):
    other = "otherUs1"
    s, h, b = call(api, "GET", f"/pastes/{other}")
    assert s == 404 and b["error"]["code"] == "NOT_FOUND"
    s, h, b = call(api, "PATCH", f"/pastes/{other}", body={"title": "x"})
    assert s == 403 and b["error"]["code"] == "FORBIDDEN"
    assert_conforms(spec, "patch", "/pastes/{slug}", s, h, b)
    s, h, b = call(api, "DELETE", f"/pastes/{other}")
    assert s == 403
    # Validation runs before authorization.
    s, h, b = call(api, "PATCH", f"/pastes/{other}", body={"slug": "mine"})
    assert s == 422
    assert call(api, "DELETE", "/pastes/doesNotExist")[0] == 404


@pytest.mark.parametrize("payload,field", [
    ({}, "body"), ({"body": ""}, "body"), ({"body": "<p> </p>"}, "body"),
    ({"body": "x" * 500001}, "body"), ({"body": "ok", "title": "t" * 256}, "title"),
])
def test_create_validation(api, spec, payload, field):
    s, h, b = call(api, "POST", "/pastes", body=payload)
    assert s == 422 and b["error"]["code"] == "VALIDATION_FAILED" and field in b["error"]["details"]
    assert_conforms(spec, "post", "/pastes", s, h, b)


def test_create_ignores_slug(api):
    s, _, b = call(api, "POST", "/pastes", body={"body": "x", "slug": "custom"})
    assert s == 201 and b["slug"] != "custom"


@pytest.mark.parametrize("payload", [{"slug": "x"}, {"status": "disabled"}, {"body": None}, {"body": ""}])
def test_update_validation(api, payload):
    slug = call(api, "POST", "/pastes", body={"body": "x"})[2]["slug"]
    s, _, b = call(api, "PATCH", f"/pastes/{slug}", body=payload)
    assert s == 422 and b["error"]["code"] == "VALIDATION_FAILED"


def test_idempotency(api, spec):
    key = {"Idempotency-Key": "abc-123"}
    s1, h1, b1 = call(api, "POST", "/pastes", body={"body": "once"}, headers=key)
    s2, h2, b2 = call(api, "POST", "/pastes", body={"body": "once"}, headers=key)
    assert (s1, s2) == (201, 201) and b1 == b2 and h2.get("Idempotency-Replay") == "true"
    assert call(api, "GET", "/pastes")[2]["meta"]["total"] == 1
    s3, h3, b3 = call(api, "POST", "/pastes", body={"body": "different"}, headers=key)
    assert s3 == 409 and b3["error"]["code"] == "IDEMPOTENCY_KEY_REUSED"
    assert_conforms(spec, "post", "/pastes", s3, h3, b3)


def test_rate_limit_is_not_the_envelope(api, spec):
    s, h, b = call(api, "GET", "/profile", key="test-ratelimit-key")
    assert s == 429 and h.get("Retry-After") and b == {"message": "Too Many Attempts."}
    assert_conforms(spec, "get", "/profile", s, h, b)


def test_unknown_paths_are_html_not_json(api):
    s, h, b = call(api, "GET", "/nope")
    assert s == 404 and h["Content-Type"].startswith("text/html")
