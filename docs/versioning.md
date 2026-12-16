# Versioning

This page describes how the API signals its version today. It is guidance for
building robust clients, not a contractual guarantee. The
[API reference on pasterlink.com](https://pasterlink.com/docs/api) and the
PasterLink terms of service are authoritative.

## Versions in the URL

The API version is part of the path: `https://pasterlink.com/api/v1/…`. **v1** is
currently the only version.

Successful responses include:

```http
X-API-Version: 1
```

Error responses produced before the request reaches a versioned endpoint (such as
`401`) do not carry this header.

## Deprecation signals

The API has a built-in way to announce that a version is being retired. When a
version is deprecated, its responses gain two headers:

```http
Deprecation: true
Sunset: Sun, 01 Jan 2028 00:00:00 GMT
```

(The date shown is an example.) v1 is not deprecated, and these headers are not
sent today. The API reference on pasterlink.com describes the current deprecation
and notice policy.

Logging or alerting on the `Deprecation` header is a cheap way to hear about a
retirement early.

## Building clients that age well

The API can change over time. To reduce the chance that a change breaks your
integration:

- **ignore response fields you don't recognise**, rather than failing on them;
- handle **unknown `error.code` values** with a generic fallback;
- don't depend on the exact wording of `message` fields;
- treat string values such as `status` as open-ended rather than a fixed list;
- pin the version you use in the URL (`/api/v1/`) instead of building it dynamically.

## This repository

The OpenAPI document's `info.version` tracks revisions of the **description** of
the API, not the API version itself. Repository changes are listed in
[CHANGELOG.md](../CHANGELOG.md). If you find a difference between this repository
and the live API, please [open an issue](../CONTRIBUTING.md).
