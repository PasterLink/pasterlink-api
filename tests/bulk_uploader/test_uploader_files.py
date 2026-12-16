"""The uploader folder must ship what its README promises, and nothing that could leak or upload by accident."""
from pathlib import Path

UPLOADER_DIR = Path(__file__).resolve().parents[2] / "tools" / "bulk-uploader"
README = (UPLOADER_DIR / "README.md").read_text(encoding="utf-8")


def test_readme_files_exist():
    for name in ("main.py", "upload.txt", "upload.csv", "requirements.txt"):
        assert (UPLOADER_DIR / name).is_file(), f"{name} is missing"


def test_no_api_key_file_is_shipped():
    assert not (UPLOADER_DIR / "api_key.txt").exists()
    gitignore = (UPLOADER_DIR.parents[1] / ".gitignore").read_text(encoding="utf-8")
    assert "api_key.txt" in gitignore


def test_shipped_inputs_upload_nothing():
    assert (UPLOADER_DIR / "upload.csv").read_text(encoding="utf-8").strip() == "title,body"
    assert (UPLOADER_DIR / "upload.txt").read_text(encoding="utf-8").strip() == ""


def test_readme_and_script_agree_on_429_handling():
    script = (UPLOADER_DIR / "main.py").read_text(encoding="utf-8")
    for needle in ("MAX_RETRIES = 5", "MAX_WAIT_SECONDS = 120", 'response.headers.get("Retry-After")', "status_code != 429"):
        assert needle in script
    for needle in ("60 requests per minute per API key", "`Retry-After`", "up to 5 times per paste",
                   "longer than 120 seconds", "Otherwise those pastes are created twice."):
        assert needle in README
