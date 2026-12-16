"""The OpenAPI document is valid, complete for API v1, and its examples match its own schemas."""
from pathlib import Path

import jsonschema
import pytest
import yaml
from openapi_spec_validator import validate

SPEC = yaml.safe_load((Path(__file__).resolve().parents[1] / "openapi" / "openapi.yaml").read_text(encoding="utf-8"))

EXPECTED_OPERATIONS = {
    ("get", "/pastes"), ("post", "/pastes"),
    ("get", "/pastes/{slug}"), ("patch", "/pastes/{slug}"), ("delete", "/pastes/{slug}"),
    ("get", "/analytics"), ("get", "/earnings"), ("get", "/profile"),
}
METHODS = {"get", "post", "put", "patch", "delete"}


def operations(spec):
    for path, item in spec["paths"].items():
        for method, op in item.items():
            if method in METHODS:
                yield method, path, op


def schema_validator(spec, ref_or_schema):
    schema = dict(ref_or_schema)
    schema["components"] = spec["components"]
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    return jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())


def resolve(spec, obj):
    while isinstance(obj, dict) and "$ref" in obj and obj["$ref"].startswith("#/components/") and "schemas" not in obj["$ref"]:
        node = spec
        for part in obj["$ref"][2:].split("/"):
            node = node[part]
        obj = node
    return obj


def test_spec_is_valid_openapi_31(spec):
    assert spec["openapi"].startswith("3.1")
    validate(spec)


def test_spec_covers_exactly_the_public_v1_endpoints(spec):
    assert {(m, p) for m, p, _ in operations(spec)} == EXPECTED_OPERATIONS
    assert spec["servers"][0]["url"] == "https://pasterlink.com/api/v1"


def test_every_operation_is_documented(spec):
    ids = set()
    for method, path, op in operations(spec):
        assert op.get("operationId") and op.get("summary") and op.get("tags"), f"{method} {path}"
        assert op["operationId"] not in ids
        ids.add(op["operationId"])
        codes = set(op["responses"])
        assert "401" in codes and "429" in codes, f"{method} {path} must document 401 and 429"


def collect_examples(spec):
    for method, path, op in operations(spec):
        body = op.get("requestBody", {}).get("content", {}).get("application/json")
        if body and "example" in body:
            yield f"{method} {path} request", body["schema"], body["example"]
        for code, resp in op["responses"].items():
            resp = resolve(spec, resp)
            media = resp.get("content", {}).get("application/json")
            if not media:
                continue
            if "example" in media:
                yield f"{method} {path} {code}", media["schema"], media["example"]
            for name, ex in media.get("examples", {}).items():
                yield f"{method} {path} {code} {name}", media["schema"], ex["value"]


EXAMPLES = list(collect_examples(SPEC))


@pytest.mark.parametrize("label,schema,example", EXAMPLES, ids=[e[0] for e in EXAMPLES])
def test_examples_match_their_schemas(spec, label, schema, example):
    errors = sorted(schema_validator(spec, schema).iter_errors(example), key=str)
    assert not errors, f"{label}: {errors[0].message}"


def test_there_are_examples_to_check(spec):
    assert len(list(collect_examples(spec))) >= 20


SCHEMA_KEYWORDS = {
    "type", "properties", "required", "items", "enum", "const", "default", "description", "format",
    "minimum", "maximum", "minLength", "maxLength", "maxItems", "minItems", "additionalProperties",
    "examples", "example", "$ref", "title", "nullable", "oneOf", "anyOf", "allOf",
}


def walk_schemas(node, path="schema"):
    if not isinstance(node, dict):
        return
    yield path, node
    for name, sub in (node.get("properties") or {}).items():
        yield from walk_schemas(sub, f"{path}.{name}")
    if isinstance(node.get("items"), dict):
        yield from walk_schemas(node["items"], f"{path}[]")
    if isinstance(node.get("additionalProperties"), dict):
        yield from walk_schemas(node["additionalProperties"], f"{path}{{}}")


def test_schemas_use_only_known_keywords(spec):
    """Catches YAML slips such as an unquoted comma turning text into a bogus key."""
    roots = list(spec["components"]["schemas"].items())
    for method, path, op in operations(spec):
        for code, resp in op["responses"].items():
            media = resolve(spec, resp).get("content", {}).get("application/json", {})
            if "schema" in media:
                roots.append((f"{method} {path} {code}", media["schema"]))
    for name, schema in roots:
        for where, node in walk_schemas(schema, name):
            unknown = set(node) - SCHEMA_KEYWORDS
            assert not unknown, f"{where}: unexpected keys {unknown}"
