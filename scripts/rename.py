#!/usr/bin/env python3
"""Renames the project in every text file of the repository.

Usage: python scripts/rename.py <slug> "<Name>"     e.g. python scripts/rename.py grade-livre "Grade Livre"
Then: uv lock (the package name changes) and uv run task check.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CURRENT = ("grade-livre", "Grade Livre", "grade_livre")
SKIP = {".git", ".venv", "build", "dist", "catalog", "trails", "decks", "__pycache__", ".ruff_cache", ".pytest_cache"}
TEXT = {".py", ".md", ".yml", ".yaml", ".toml", ".html", ".json", ".example", ".txt", ""}


def files():
    for p in ROOT.rglob("*"):
        if p.is_file() and not SKIP.intersection(p.relative_to(ROOT).parts) and p.suffix in TEXT and p.name not in ("uv.lock", "rename.py"):
            yield p


def main():
    if len(sys.argv) != 3 or not sys.argv[1].replace("-", "").isalnum() or sys.argv[1] != sys.argv[1].lower():
        sys.exit(__doc__)
    slug, name = sys.argv[1], sys.argv[2]
    new = (slug, name, slug.replace("-", "_"))
    for p in files():
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        changed = text
        for a, b in zip(CURRENT, new, strict=True):
            changed = changed.replace(a, b)
        if changed != text:
            p.write_text(changed, encoding="utf-8")
            print(p.relative_to(ROOT))


if __name__ == "__main__":
    main()
