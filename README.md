<p align="center">
  <a href="https://pasterlink.com">
    <img src="assets/brand/pasterlink-logo.svg" width="96" height="96" alt="PasterLink logo">
  </a>
</p>

<h1 align="center">PasterLink API</h1>

<p align="center">
  OpenAPI specification, Postman collection, examples and tools for the
  <a href="https://pasterlink.com">PasterLink</a> REST API.
</p>

<p align="center">
  <a href="https://github.com/PasterLink/pasterlink-api/actions/workflows/ci.yml"><img src="https://github.com/PasterLink/pasterlink-api/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License"></a>
  <a href="openapi/openapi.yaml"><img src="https://img.shields.io/badge/OpenAPI-3.1-6BA539.svg" alt="OpenAPI 3.1"></a>
  <a href="https://pypi.org/project/pasterlink/"><img src="https://img.shields.io/pypi/v/pasterlink.svg?label=Python%20SDK" alt="Python SDK on PyPI"></a>
</p>

---

The PasterLink API lets you create, list, update and delete your pastes, and read
your analytics, earnings summary and profile, from any HTTP client. This
repository is the developer companion to the
[API reference on pasterlink.com](https://pasterlink.com/docs/api).

| You want to… | Go to |
|---|---|
| Generate a client, mock or docs | [`openapi/openapi.yaml`](openapi/openapi.yaml) (OpenAPI 3.1) |
| Click through the API | [`postman/`](postman/) (collection + environment) |
| Copy working code | [`examples/`](examples/): [cURL](examples/curl/), [Python](examples/python/), [JavaScript](examples/javascript/) |
| Upload many pastes from a TXT or CSV file | [`tools/bulk-uploader/`](tools/bulk-uploader/) |
| Understand a behaviour in depth | [`docs/`](docs/) |
| Try everything without a key | [The local mock API](#try-it-without-a-key) |

## Access: Creator Mode

API access is part of **Creator Mode**:

- Creator Mode **unlocks automatically when the pastes on your account reach
  1,000 total views**. There is no separate API price or subscription.
- Once unlocked, create API keys in **Creator Dashboard → API Keys** on
  pasterlink.com. Each key is shown once.
- Keys from accounts without Creator Mode receive `403 FORBIDDEN` on every
  endpoint.

Details: [docs/authentication.md](docs/authentication.md).

## Quick start

```sh
export PASTERLINK_API_KEY="YOUR_API_KEY"

# Check that the key works
curl -sS https://pasterlink.com/api/v1/profile \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json"

# Create a paste
curl -sS -X POST https://pasterlink.com/api/v1/pastes \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"title": "Hello", "body": "Hello from the PasterLink API"}'
```

```json
{
  "id": 1,
  "slug": "aB93kLx2",
  "url": "https://pasterlink.com/paste/aB93kLx2",
  "title": "Hello",
  "body": "<p>Hello from the PasterLink API</p>",
  "as_button": false,
  "status": null,
  "seen_nbr": 0,
  "password_protected": false,
  "created_at": "2026-01-01T00:00:00+00:00",
  "updated_at": "2026-01-01T00:00:00+00:00"
}
```

## API at a glance

Base URL: `https://pasterlink.com/api/v1`

| Method | Path | Description |
|---|---|---|
| `GET` | `/pastes?page=N` | List your pastes, newest first, 25 per page |
| `POST` | `/pastes` | Create a paste (supports `Idempotency-Key`) |
| `GET` | `/pastes/{slug}` | Get one of your pastes |
| `PATCH` | `/pastes/{slug}` | Update title, body, password or `as_button` |
| `DELETE` | `/pastes/{slug}` | Delete a paste permanently |
| `GET` | `/analytics?period=7days\|30days\|6months` | Views, unique visitors, countries, devices, referrers |
| `GET` | `/earnings` | Earnings summary, in cents |
| `GET` | `/profile` | Your profile and Creator Mode status |

Every request needs `Authorization: Bearer <key>`, and should send
`Accept: application/json`.

## Essentials

| Topic | Summary | Guide |
|---|---|---|
| **Authentication** | Bearer API key from Creator Dashboard → API Keys. One key per integration; revoke any time. | [authentication.md](docs/authentication.md) |
| **Rate limits** | 60 requests per minute per key. `429` comes with `Retry-After`; its body is not the error envelope. | [rate-limits.md](docs/rate-limits.md) |
| **Errors** | `{"error": {"code", "message", "details"}}`. Branch on `code`. | [errors.md](docs/errors.md) |
| **Pagination** | `?page=N`, 25 per page, `meta.last_page` tells you when to stop. | [pagination.md](docs/pagination.md) |
| **Idempotency** | Same `Idempotency-Key` + same payload within 60 s returns the original response. | [idempotency.md](docs/idempotency.md) |
| **Content** | Bodies are HTML. Plain text is converted; HTML is sanitized. | [content-format.md](docs/content-format.md) |
| **Versioning** | Version in the path (`/api/v1`); `X-API-Version` header; `Deprecation`/`Sunset` headers signal a deprecated version. | [versioning.md](docs/versioning.md) |

## Examples

All examples read your key from `PASTERLINK_API_KEY` and default to the production
API. Set `PASTERLINK_API_URL` to point them somewhere else, such as the local mock.

| | cURL | Python (`requests`) | JavaScript (Node.js 18+, no dependencies) |
|---|---|---|---|
| Check a key | [profile.sh](examples/curl/profile.sh) | [verify_key.py](examples/python/verify_key.py) | [verify-key.mjs](examples/javascript/verify-key.mjs) |
| Create (safe retries) | [create-paste.sh](examples/curl/create-paste.sh) | [create_paste.py](examples/python/create_paste.py) | [create-paste.mjs](examples/javascript/create-paste.mjs) |
| List all pages | [list-pastes.sh](examples/curl/list-pastes.sh) | [list_all_pastes.py](examples/python/list_all_pastes.py) | [list-all-pastes.mjs](examples/javascript/list-all-pastes.mjs) |
| Update | [update-paste.sh](examples/curl/update-paste.sh) | [update_paste.py](examples/python/update_paste.py) | [update-paste.mjs](examples/javascript/update-paste.mjs) |
| Delete | [delete-paste.sh](examples/curl/delete-paste.sh) | [delete_paste.py](examples/python/delete_paste.py) | [delete-paste.mjs](examples/javascript/delete-paste.mjs) |
| Analytics | [analytics.sh](examples/curl/analytics.sh) | [analytics_report.py](examples/python/analytics_report.py) | [analytics-report.mjs](examples/javascript/analytics-report.mjs) |

The examples use plain HTTP on purpose, so you can see every header and status
code. This repository contains no SDK.

### Python package

For Python projects, the official client wraps all of this (authentication,
pagination, idempotency, rate-limit handling, typed errors) and adds a
`pasterlink` command-line tool:

```sh
pip install pasterlink
```

See [pasterlink on PyPI](https://pypi.org/project/pasterlink/) and
[PasterLink/pasterlink-python](https://github.com/PasterLink/pasterlink-python).

## Postman

1. Import [`postman/PasterLink-API-v1.postman_collection.json`](postman/PasterLink-API-v1.postman_collection.json)
   and [`postman/PasterLink.postman_environment.json`](postman/PasterLink.postman_environment.json).
2. In the **PasterLink (production)** environment, put your key in `apiKey`
   (use the *Current value* so it is not synced).
3. Select the environment and send requests.

Every request has tests. Running the **Pastes** folder creates one real paste and
then deletes it.

## Bulk uploader

[`tools/bulk-uploader/`](tools/bulk-uploader/) creates one paste per line of a
TXT file, or per row of a CSV file with `title` and `body` columns. It waits and
retries when rate limited, and saves the URLs of the pastes it created.

The `pasterlink` Python package offers the same as a command,
`pasterlink bulk upload.csv`, with resumable runs. The standalone script stays
here for anyone who prefers a single file.

## Try it without a key

[`tests/mock_server.py`](tests/mock_server.py) is a small local stand-in for the
API that follows the specification. It is **not** the real API, but it lets you
run every example offline:

```sh
python tests/mock_server.py --port 8787 &
export PASTERLINK_API_URL=http://127.0.0.1:8787/api/v1
export PASTERLINK_API_KEY=test-creator-key   # mock-only key
python examples/python/create_paste.py "Hello, mock"
node examples/javascript/list-all-pastes.mjs
```

Mock keys: `test-creator-key` (creator), `test-regular-key` (no Creator Mode,
`403`), `test-ratelimit-key` (first two requests get `429`).

## What is tested

[CI](.github/workflows/ci.yml) runs on every push and pull request:

- the OpenAPI document is validated (`openapi-spec-validator`) and linted
  (Redocly), and every example in it is checked against its schemas;
- the mock API is checked against the specification;
- every cURL, Python and JavaScript example runs end to end against the mock;
- the Postman collection runs against the mock with Newman;
- the bulk uploader's unit tests run;
- relative links resolve, and the tree is scanned for secrets (gitleaks).

Run it all locally: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Support and security

- Questions and API feature requests: [pasterlink.com/support](https://pasterlink.com/support)
- Problems with this repository: open an issue (never include an API key)
- Security vulnerabilities: report privately, see [SECURITY.md](SECURITY.md)

## License

The code, specification and documentation are released under the [MIT License](LICENSE).
The PasterLink name and logo are not covered by it; PasterLink LLC reserves all rights
in them. See [BRAND.md](BRAND.md).
