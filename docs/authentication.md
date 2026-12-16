# Authentication and access

## Who can use the API

The API is part of **Creator Mode**. A regular PasterLink account does not
include API access.

- Creator Mode **unlocks automatically** when the pastes on your account reach
  **1,000 total views**. There is no application form and no separate price;
  the API routes check for Creator Mode, not for a subscription.
- Until then, you can still create pastes on pasterlink.com, and follow your
  progress in the dashboard.
- With a key from an account that is not a Creator Mode account, every endpoint
  answers `403` with the code `FORBIDDEN` ("Creator account required.").

Once Creator Mode is unlocked, `GET /profile` shows the account's status:

```json
{
  "is_creator": true,
  "total_paste_views": 1520,
  "creator_unlock_threshold": 1000,
  "creator_unlock_progress": 100,
  "remaining_views_to_creator": 0
}
```

`creator_mode_enabled` reflects whether the Creator dashboard is switched on.
API access does not depend on it.

## API keys

Create keys in **Creator Dashboard → API Keys** on pasterlink.com.

- Keys start with `plk_live_`.
- The key is shown **once**, when you create it. PasterLink stores only a SHA-256
  hash, so a lost key cannot be recovered: create a new one.
- Create **one key per integration**, so you can revoke one without breaking
  the others.
- Revoke a key at any time from the same page. Revoked or expired keys get `401`.
- A key has full access to the account's API: pastes, analytics, earnings and
  profile (which includes the account's email address). There are no read-only
  or per-endpoint keys.

## Sending the key

Send the key in the `Authorization` header, with `Accept: application/json`:

```http
GET /api/v1/profile HTTP/1.1
Host: pasterlink.com
Authorization: Bearer YOUR_API_KEY
Accept: application/json
```

`GET /profile` is a good first call to check that a key works:

```sh
curl -sS https://pasterlink.com/api/v1/profile \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json"
```

## Keeping keys safe

- Keep keys on a server or your own machine. Never put a key in browser
  JavaScript, a mobile app, a public repository, a screenshot or a support ticket.
- Load the key from an environment variable or a secrets manager. All examples
  in this repository read `PASTERLINK_API_KEY`.
- If a key may have been exposed, revoke it immediately and create a new one.

## Authentication errors

| Status | `error.code` | Meaning |
|---|---|---|
| `401` | `UNAUTHORIZED` | Missing, invalid or revoked key (`"Unauthorized."`), or an expired key (`"Token expired."`) |
| `403` | `FORBIDDEN` | The account is not a Creator Mode account |
| `403` | `ACCOUNT_PENDING_DELETION` | The account is scheduled for deletion |

See [errors.md](errors.md) for all error codes.
