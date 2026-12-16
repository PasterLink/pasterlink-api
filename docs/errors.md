# Errors

## The error envelope

API errors use one JSON shape:

```json
{
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "The body field is required.",
    "details": {
      "body": ["The body field is required."]
    }
  }
}
```

- `code` is stable and machine-readable. **Branch on `code`**, not on `message`.
- `message` is for humans and may change.
- `details` appears only on `422` responses: field name → list of messages.

## Status codes

| Status | `error.code` | When |
|---|---|---|
| `401` | `UNAUTHORIZED` | Missing, invalid, revoked or expired API key |
| `403` | `FORBIDDEN` | The account is not a Creator Mode account, **or** you tried to update or delete another account's paste |
| `403` | `ACCOUNT_PENDING_DELETION` | The account is scheduled for deletion |
| `404` | `NOT_FOUND` | The paste does not exist, **or** (on `GET`) it belongs to another account |
| `409` | `IDEMPOTENCY_KEY_REUSED` | An `Idempotency-Key` was reused with a different payload |
| `422` | `VALIDATION_FAILED` | The request body is invalid; see `details` |
| `429` | — (not the envelope) | Rate limit exceeded; see [rate-limits.md](rate-limits.md) |
| `5xx` | — | Server error; retry with backoff |

Two cases do not use the envelope:

- **`429`**: `{"message": "Too Many Attempts."}` with `Accept: application/json`,
  an HTML page otherwise.
- **Paths that are not API endpoints** (a typo such as `/api/v1/paste`) return an
  HTML `404` page, not JSON. If you get HTML, check the URL.

## Ownership: 404 versus 403

- `GET /pastes/{slug}` on another account's paste returns **`404`**, exactly as if
  it did not exist.
- `PATCH` and `DELETE` on another account's paste return **`403 FORBIDDEN`**.
- Validation runs before the ownership check, so an invalid `PATCH` payload is a
  `422` whoever owns the paste.

Paste pages are public on pasterlink.com, so a slug itself is not secret.

## Validation rules

| Field | Create (`POST /pastes`) | Update (`PATCH /pastes/{slug}`) |
|---|---|---|
| `body` | **Required**, string, max 500,000 characters, must not be empty | Optional; if sent, same rules and **not** `null` |
| `title` | Optional, string or `null`, max 255 | Same |
| `password` | Optional, string or `null`, max 255 | Same; `null` removes the password |
| `as_button` | Optional boolean | Same |
| `slug` | Ignored (slugs are generated) | Not allowed (`422`) |
| `status` | — | Not allowed (`422`) |

An HTML body that contains no visible text (for example `<p> </p>`) counts as empty.

## Handling errors in code

Python:

```python
response = requests.post(f"{API}/pastes", json=payload, headers=headers, timeout=30)
if response.status_code == 429:
    wait = int(response.headers["Retry-After"])
elif response.status_code >= 400:
    error = response.json()["error"]
    if error["code"] == "VALIDATION_FAILED":
        for field, messages in error["details"].items():
            print(field, messages)
```

JavaScript:

```js
const response = await fetch(`${API}/pastes`, { method: "POST", headers, body: JSON.stringify(payload) });
if (response.status === 429) {
  const wait = Number(response.headers.get("retry-after"));
} else if (!response.ok) {
  const { error } = await response.json();
  if (error.code === "VALIDATION_FAILED") console.error(error.details);
}
```
