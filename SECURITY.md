# Security policy

## Reporting a vulnerability

Please **do not** report security vulnerabilities in public GitHub issues,
discussions or pull requests.

Report them privately through **https://pasterlink.com/support**. Include:

- what is affected (this repository, the PasterLink API, or pasterlink.com);
- steps to reproduce, and the impact you expect;
- your contact details, if you would like us to follow up.

Please give us reasonable time to investigate and fix the issue before
disclosing it publicly. Do not access, modify or delete other users' data while
testing, and do not run tests that degrade the service (such as load or
denial-of-service tests).

## API keys

- Never post an API key in an issue, pull request, log, screenshot or commit.
  Use `YOUR_API_KEY` or the mock keys in `tests/mock_server.py` instead.
- If a key was exposed, revoke it immediately in **Creator Dashboard → API Keys**
  on pasterlink.com, then create a new one.
- Keep keys on the server side. Never put them in browser JavaScript, mobile apps
  or public repositories.

## Supported versions

This repository documents the current API version, **v1**. Security fixes to the
examples and tools are made on the `main` branch.
