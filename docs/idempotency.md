# Idempotency

A network error after `POST /pastes` leaves you unsure whether the paste was
created. Retrying blindly can create it twice. The `Idempotency-Key` header
solves this.

## How it works

Send any unique string (a UUID is a good choice) in `Idempotency-Key` on
`POST /pastes`, and send **the same key on every retry** of that request:

```sh
curl -sS -X POST https://pasterlink.com/api/v1/pastes \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: 00000000-0000-4000-8000-000000000001" \
  -d '{"title": "Hello", "body": "Hello from the PasterLink API"}'
```

| Request | Result |
|---|---|
| First request succeeds | `201`, the paste is created and the response is remembered |
| Same key, same payload, within **60 seconds** | The **original** status and body, with `Idempotency-Replay: true`. Nothing new is created. |
| Same key, **different** payload, within 60 seconds | `409 IDEMPOTENCY_KEY_REUSED` |
| First request failed (any non-2xx) | Nothing is remembered: retry with the same key |
| After 60 seconds | The key is forgotten: the same request creates a new paste |

## Limits

- Supported on `POST /pastes` only. `PATCH` and `DELETE` are naturally safe to
  repeat.
- Keys are scoped to your account; other accounts cannot collide with your keys.
- A key is remembered once the first request has **finished**. Two identical
  requests sent at the same moment are not de-duplicated, so don't send parallel
  copies of the same create.
- The 60-second window is short. Retry promptly, and keep total retry time under
  a minute when you rely on replay.

## Examples

- cURL: [examples/curl/create-paste.sh](../examples/curl/create-paste.sh) (set `IDEMPOTENCY_KEY` to reuse a key)
- Python: [examples/python/create_paste.py](../examples/python/create_paste.py)
- JavaScript: [examples/javascript/create-paste.mjs](../examples/javascript/create-paste.mjs)
