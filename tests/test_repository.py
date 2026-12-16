"""Repository hygiene: required files, working relative links, no secrets, no internal details."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache"}
FILES = [p for p in ROOT.rglob("*") if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS)]
TEXT = {p: p.read_text(encoding="utf-8", errors="ignore") for p in FILES if p.suffix not in (".png", ".ico")}


def test_required_files():
    for name in ("README.md", "LICENSE", "CHANGELOG.md", "SECURITY.md", "CONTRIBUTING.md", "BRAND.md",
                 "openapi/openapi.yaml", ".gitignore", "assets/brand/pasterlink-logo.svg"):
        assert (ROOT / name).is_file(), name


def test_license_is_mit():
    text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert text.startswith("MIT License") and "Permission is hereby granted, free of charge" in text


def test_relative_markdown_links_resolve():
    broken = []
    for path, text in TEXT.items():
        if path.suffix != ".md":
            continue
        for target in re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            file_part = target.split("#", 1)[0]
            if file_part and not (path.parent / file_part).resolve().exists():
                broken.append(f"{path.relative_to(ROOT)} -> {target}")
    assert not broken, broken


SECRET_PATTERNS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "real-looking API key": r"plk_live_[A-Za-z0-9]{20,}",
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
}


def test_no_secrets():
    hits = [f"{p.relative_to(ROOT)}: {name}" for p, t in TEXT.items()
            for name, pat in SECRET_PATTERNS.items() if re.search(pat, t)]
    assert not hits, hits


def test_no_env_or_key_files():
    for p in FILES:
        assert not p.name.startswith(".env"), p
        assert p.name != "api_key.txt", p
        assert p.suffix not in (".pem", ".key", ".sqlite3", ".sql"), p
