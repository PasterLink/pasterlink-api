# Contributing

Thanks for helping improve the PasterLink API resources.

## What belongs here

- Corrections to the OpenAPI specification, documentation and examples.
- New examples that use **plain HTTP** (cURL, Python `requests`, Node.js `fetch`).
  This repository deliberately contains no SDK or client library.
- Improvements to the Postman collection, the bulk uploader and the tests.

Please open an issue before proposing an endpoint or field that the API does not
have: this repository documents the API as it exists, and cannot add features
to it. Feature requests for the API itself are welcome through
https://pasterlink.com/support.

## Ground rules

- **Never commit an API key.** Tests and examples use the mock keys in
  `tests/mock_server.py`. Read keys from the `PASTERLINK_API_KEY` environment
  variable, never from source code.
- Keep the spec, docs, examples and Postman collection consistent. The tests
  check most of this for you.
- Keep examples short, dependency-light and copy-pasteable.

## Development setup

Requirements: Python 3.10+, Node.js 18+, `curl` and `bash`.

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
npm ci

pytest                      # spec, contract, example, Postman and repository tests
npm run lint:openapi        # Redocly lint of openapi/openapi.yaml
```

The tests run every example and the Postman collection against a local mock of
the API (`tests/mock_server.py`). They never call pasterlink.com and need no key.

You can also start the mock yourself and try the examples by hand:

```sh
python tests/mock_server.py --port 8787
export PASTERLINK_API_URL=http://127.0.0.1:8787/api/v1 PASTERLINK_API_KEY=test-creator-key
python examples/python/verify_key.py
```

## Pull requests

1. Fork the repository and create a branch.
2. Make your change and run the checks above.
3. Add an entry under **Unreleased** in [CHANGELOG.md](CHANGELOG.md).
4. Open a pull request that explains what changed and why.

By contributing, you agree that your contributions are licensed under the
repository's [MIT License](LICENSE).
