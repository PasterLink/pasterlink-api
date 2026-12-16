# Rate limits and retries

## The limit

All `/api/v1` endpoints share **one limit of 60 requests per minute per API key**.
The count is kept per key, not per IP address, so two keys on the same account
each have their own 60 requests.

Responses carry the current state:

| Header | Meaning |
|---|---|
| `X-RateLimit-Limit` | Requests allowed per minute (`60`) |
| `X-RateLimit-Remaining` | Requests left in the current minute |

## When you go over

The API answers `429 Too Many Requests` with a **`Retry-After`** header: the number
of seconds to wait before retrying.

The `429` body is **not** the usual error envelope. With `Accept: application/json`
it is:

```json
{ "message": "Too Many Attempts." }
```

Without that header it is an HTML page. Always send `Accept: application/json`,
and handle `429` by status code and `Retry-After`, not by parsing the body.

## Retrying safely

| Situation | Retry? |
|---|---|
| `429` | Yes, after `Retry-After` seconds. Nothing was done. |
| Network error or timeout on `GET`, `PATCH` or `DELETE` | Yes. Repeating these requests has the same effect. |
| Network error or timeout on `POST /pastes` | Only with an `Idempotency-Key` (see [idempotency.md](idempotency.md)), otherwise you may create the paste twice. |
| `5xx` | Yes, with exponential backoff and a limit on attempts. |
| `400`–`422` | No. Fix the request first. |

A retry loop should:

1. cap the number of attempts (for example 5);
2. wait `Retry-After` seconds on `429`, or back off exponentially (2 s, 4 s, 8 s…) otherwise;
3. give up if asked to wait unreasonably long (the bulk uploader stops above 120 s);
4. reuse the **same** `Idempotency-Key` on every attempt of the same create.

Working implementations:

- Python: [examples/python/create_paste.py](../examples/python/create_paste.py)
- JavaScript: [examples/javascript/create-paste.mjs](../examples/javascript/create-paste.mjs)
- Bulk uploads: [tools/bulk-uploader](../tools/bulk-uploader/)

## Staying under the limit

- For bulk work, pace requests at about one per second.
- Cache analytics: they are aggregated and can be a few minutes old anyway,
  so polling them more than every few minutes gains nothing.
- Use `GET /pastes` pages (25 pastes per request) rather than one `GET` per paste
  when you only need the summary fields.
