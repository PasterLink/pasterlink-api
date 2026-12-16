import csv
import sys
import time
from pathlib import Path
from typing import Callable, Optional

import requests

API_BASE_URL = "https://pasterlink.com/api/v1/pastes"
API_KEY_FILE = "api_key.txt"
TXT_FILE = "upload.txt"
CSV_FILE = "upload.csv"
OUTPUT_TXT = "pasterlink.txt"
OUTPUT_CSV = "pasterlink.csv"

# The API allows 60 requests per minute per key and answers 429 with a
# Retry-After header when you go over. We wait that long and try again, a
# bounded number of times, instead of stopping at the first 429.
MAX_RETRIES = 5
BACKOFF_SECONDS = 2
MAX_WAIT_SECONDS = 120


class RateLimitError(RuntimeError):
    """The API kept answering 429, or asked for a longer wait than we allow."""


def load_api_key() -> str:
    api_key_path = Path(API_KEY_FILE)
    if not api_key_path.exists():
        raise FileNotFoundError(f"Missing {API_KEY_FILE}. Add your API key to the file.")

    api_key = api_key_path.read_text(encoding="utf-8").strip()
    if not api_key:
        raise ValueError("API key file is empty. Add your API key to api_key.txt.")

    return api_key


def retry_delay(response, attempt: int) -> float:
    """Seconds to wait after a 429: the Retry-After value, else exponential backoff."""
    retry_after = response.headers.get("Retry-After")
    if retry_after is not None:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            pass

    return float(min(BACKOFF_SECONDS * 2**attempt, MAX_WAIT_SECONDS))


def create_paste(
    session: requests.Session,
    api_key: str,
    body: str,
    title: Optional[str] = None,
    sleep: Optional[Callable[[float], None]] = None,
) -> str:
    payload = {"body": body}
    if title:
        payload["title"] = title

    for attempt in range(MAX_RETRIES + 1):
        response = session.post(
            API_BASE_URL,
            headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
            json=payload,
            timeout=30,
        )
        if response.status_code != 429:
            break

        # A 429 means nothing was created, so repeating the request is safe.
        if attempt == MAX_RETRIES:
            raise RateLimitError(f"Still rate limited after {MAX_RETRIES} retries.")

        delay = retry_delay(response, attempt)
        if delay > MAX_WAIT_SECONDS:
            raise RateLimitError(
                f"The API asked to wait {delay:.0f} seconds, longer than the {MAX_WAIT_SECONDS} seconds this script allows."
            )

        print(f"Rate limited. Waiting {delay:.0f} seconds (retry {attempt + 1} of {MAX_RETRIES})...")
        (sleep or time.sleep)(delay)

    response.raise_for_status()
    data = response.json()
    return data.get("url", "")


def process_txt(session: requests.Session, api_key: str) -> None:
    txt_path = Path(TXT_FILE)
    if not txt_path.exists():
        return

    lines = [line.strip() for line in txt_path.read_text(encoding="utf-8").splitlines()]
    bodies = [line for line in lines if line]
    if not bodies:
        return

    output_lines = []
    try:
        for body in bodies:
            url = create_paste(session, api_key, body)
            output_lines.append(url)
    finally:
        # Keep the URLs of the pastes already created, even if the run stops early.
        if output_lines:
            Path(OUTPUT_TXT).write_text("\n".join(output_lines), encoding="utf-8")


def process_csv(session: requests.Session, api_key: str) -> None:
    csv_path = Path(CSV_FILE)
    if not csv_path.exists():
        return

    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)

    if not rows:
        return

    output_rows = []
    try:
        for row in rows:
            body = (row.get("body") or "").strip()
            if not body:
                continue
            title = (row.get("title") or "").strip() or None
            url = create_paste(session, api_key, body, title)
            output_rows.append({"title": title or "", "body": body, "url": url})
    finally:
        if output_rows:
            with Path(OUTPUT_CSV).open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["title", "body", "url"])
                writer.writeheader()
                writer.writerows(output_rows)


def main() -> None:
    api_key = load_api_key()
    session = requests.Session()

    try:
        process_txt(session, api_key)
        process_csv(session, api_key)
    except RateLimitError as error:
        print(f"Stopped early: {error}")
        print("Pastes created before this point are listed in pasterlink.txt and/or pasterlink.csv.")
        print("Remove those entries from your input file before you run the script again.")
        sys.exit(1)

    if not Path(OUTPUT_TXT).exists() and not Path(OUTPUT_CSV).exists():
        print("No output generated. Add data to upload.txt or upload.csv and try again.")
    else:
        print("Done! Check pasterlink.txt and/or pasterlink.csv for results.")


if __name__ == "__main__":
    main()
