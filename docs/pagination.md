# Pagination

`GET /pastes` returns your pastes **newest first**, **25 per page**. The page size
is fixed.

```sh
curl -sS "https://pasterlink.com/api/v1/pastes?page=2" \
  -H "Authorization: Bearer $PASTERLINK_API_KEY" \
  -H "Accept: application/json"
```

```json
{
  "data": [ { "id": 51, "slug": "aB93kLx2", "title": "My Paste", "status": "active",
              "as_button": false, "seen_nbr": 42,
              "created_at": "2026-01-01T00:00:00.000000Z", "updated_at": "2026-01-01T00:00:00.000000Z" } ],
  "meta": { "current_page": 2, "last_page": 3, "per_page": 25, "total": 72 }
}
```

- `page` starts at 1. A page after the last one returns an empty `data` array.
- Stop when `meta.current_page >= meta.last_page`.
- List items are summaries: there is no `url`, `body` or `password_protected`.
  Build a paste URL as `https://pasterlink.com/paste/{slug}`, or call
  `GET /pastes/{slug}` for the full object.
- Pages are computed when you request them. If pastes are created or deleted while
  you walk the list, items can shift between pages. For an exact snapshot, collect
  slugs and de-duplicate them.
- Timestamps in list items use a microsecond format (`…00.000000Z`), while single
  paste responses use `+00:00`. Both are ISO 8601; parse them with a date library,
  not by string comparison.

Walking every page:

- Python: [examples/python/list_all_pastes.py](../examples/python/list_all_pastes.py)
- JavaScript: [examples/javascript/list-all-pastes.mjs](../examples/javascript/list-all-pastes.mjs)

There are no filter, sort or search parameters, and no `per_page` parameter.
