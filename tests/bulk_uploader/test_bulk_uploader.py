"""Unit tests for the bulk uploader (tools/bulk-uploader/main.py).

Run with pytest, or directly: python3 -m unittest discover -s tests/bulk_uploader
"""
import csv
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

UPLOADER_DIR = Path(__file__).resolve().parents[2] / "tools" / "bulk-uploader"

try:
    import requests  # noqa: F401
except ImportError:  # the uploader only needs the module name at import time
    stub = types.ModuleType("requests")
    stub.Session = object
    sys.modules["requests"] = stub

sys.path.insert(0, str(UPLOADER_DIR))
import main  # noqa: E402


class FakeResponse:
    def __init__(self, status_code, headers=None, payload=None):
        self.status_code = status_code
        self.headers = headers or {}
        self._payload = payload if payload is not None else {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def post(self, url, headers=None, json=None, timeout=None):
        self.calls.append({"url": url, "headers": headers, "json": json})
        return self.responses.pop(0)


def created(url="https://pasterlink.com/paste/aB93kL2x"):
    return FakeResponse(201, payload={"url": url})


def limited(retry_after=None):
    headers = {} if retry_after is None else {"Retry-After": str(retry_after)}
    return FakeResponse(429, headers=headers)


class CreatePasteTest(unittest.TestCase):
    def setUp(self):
        self.sleeps = []

    def create(self, session, **kwargs):
        return main.create_paste(session, "plk_live_key", "Hello", sleep=self.sleeps.append, **kwargs)

    def test_sends_the_documented_request(self):
        session = FakeSession([created()])

        self.assertEqual(self.create(session, title="Title"), "https://pasterlink.com/paste/aB93kL2x")

        call = session.calls[0]
        self.assertEqual(call["url"], "https://pasterlink.com/api/v1/pastes")
        self.assertEqual(call["headers"]["Authorization"], "Bearer plk_live_key")
        self.assertEqual(call["json"], {"body": "Hello", "title": "Title"})
        self.assertEqual(self.sleeps, [])

    def test_waits_for_retry_after_and_tries_again(self):
        session = FakeSession([limited(7), created()])

        self.assertEqual(self.create(session), "https://pasterlink.com/paste/aB93kL2x")

        self.assertEqual(self.sleeps, [7.0])
        self.assertEqual(len(session.calls), 2)

    def test_backs_off_exponentially_without_retry_after(self):
        session = FakeSession([limited(), limited(), limited(), created()])

        self.create(session)

        self.assertEqual(self.sleeps, [2.0, 4.0, 8.0])

    def test_ignores_an_unreadable_retry_after(self):
        session = FakeSession([FakeResponse(429, headers={"Retry-After": "soon"}), created()])

        self.create(session)

        self.assertEqual(self.sleeps, [2.0])

    def test_retries_are_bounded(self):
        session = FakeSession([limited(1)] * (main.MAX_RETRIES + 1))

        with self.assertRaises(main.RateLimitError):
            self.create(session)

        self.assertEqual(len(session.calls), main.MAX_RETRIES + 1)
        self.assertEqual(len(self.sleeps), main.MAX_RETRIES)

    def test_refuses_to_wait_longer_than_the_cap(self):
        session = FakeSession([limited(main.MAX_WAIT_SECONDS + 1)])

        with self.assertRaises(main.RateLimitError):
            self.create(session)

        self.assertEqual(len(session.calls), 1)
        self.assertEqual(self.sleeps, [])

    def test_other_errors_are_not_retried(self):
        session = FakeSession([FakeResponse(422)])

        with self.assertRaises(RuntimeError):
            self.create(session)

        self.assertEqual(len(session.calls), 1)
        self.assertEqual(self.sleeps, [])


class ProcessFilesTest(unittest.TestCase):
    def setUp(self):
        self.previous_cwd = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        self.original_sleep = main.time.sleep
        main.time.sleep = lambda seconds: None

    def tearDown(self):
        main.time.sleep = self.original_sleep
        os.chdir(self.previous_cwd)
        self.tmp.cleanup()

    def test_txt_upload_writes_one_url_per_line(self):
        Path("upload.txt").write_text("first\n\nsecond\n", encoding="utf-8")
        session = FakeSession([created("https://pasterlink.com/paste/one"), created("https://pasterlink.com/paste/two")])

        main.process_txt(session, "key")

        self.assertEqual(
            Path("pasterlink.txt").read_text(encoding="utf-8").splitlines(),
            ["https://pasterlink.com/paste/one", "https://pasterlink.com/paste/two"],
        )

    def test_txt_upload_keeps_finished_urls_when_rate_limiting_stops_it(self):
        Path("upload.txt").write_text("first\nsecond\nthird\n", encoding="utf-8")
        session = FakeSession(
            [created("https://pasterlink.com/paste/one")]
            + [limited(main.MAX_WAIT_SECONDS + 5)]
        )

        with self.assertRaises(main.RateLimitError):
            main.process_txt(session, "key")

        self.assertEqual(Path("pasterlink.txt").read_text(encoding="utf-8"), "https://pasterlink.com/paste/one")

    def test_csv_upload_uses_title_and_body_and_skips_empty_bodies(self):
        Path("upload.csv").write_text("title,body\nMy title,Body one\n,\n,No title\n", encoding="utf-8")
        session = FakeSession([created("https://pasterlink.com/paste/one"), created("https://pasterlink.com/paste/two")])

        main.process_csv(session, "key")

        self.assertEqual(session.calls[0]["json"], {"body": "Body one", "title": "My title"})
        self.assertEqual(session.calls[1]["json"], {"body": "No title"})
        with open("pasterlink.csv", newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual([row["url"] for row in rows], ["https://pasterlink.com/paste/one", "https://pasterlink.com/paste/two"])

    def test_the_shipped_header_only_csv_uploads_nothing(self):
        Path("upload.csv").write_text((UPLOADER_DIR / "upload.csv").read_text(encoding="utf-8"), encoding="utf-8")
        session = FakeSession([])

        main.process_csv(session, "key")

        self.assertEqual(session.calls, [])
        self.assertFalse(Path("pasterlink.csv").exists())


if __name__ == "__main__":
    unittest.main()
