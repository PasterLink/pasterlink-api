# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

This file tracks the **repository** (spec, docs, examples, tools), not the API
itself. See [docs/versioning.md](docs/versioning.md) for how the API signals its
version.

## [Unreleased]

### Added

- Links to the official Python package, [`pasterlink`](https://pypi.org/project/pasterlink/)
  (`pip install pasterlink`).

- OpenAPI 3.1 specification for PasterLink API v1: pastes (list, create, get,
  update, delete), analytics, earnings and profile.
- Postman collection and environment template.
- cURL, Python and JavaScript (Node.js) examples.
- Guides: authentication and Creator Mode access, rate limits and retries,
  errors, pagination, idempotency, content format and versioning.
- The Python bulk uploader, with its unit tests. `upload.txt` now ships empty and
  no `api_key.txt` is included, so nothing is uploaded or committed by accident.
- A local mock API for tests and offline experiments.
- CI: tests, OpenAPI lint, Postman run against the mock, and a secret scan.
