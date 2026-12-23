#!/usr/bin/env python3
"""Writes one Anki .apkg file per deck in decks/.
Usage: python scripts/export_anki.py [output_folder]
"""

import hashlib
import html
import pathlib
import re
import sys

import genanki
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build" / "anki"
OUT.mkdir(parents=True, exist_ok=True)


def stable_id(text):
    """A stable number, so Anki recognizes the same deck on every export."""
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16) % (1 << 30) + (1 << 30)


def render(text):
    """Escapes HTML and turns `code` into <code>. Card text is never treated as HTML."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


MODEL = genanki.Model(
    stable_id("grade-livre-basic-model"),
    "Grade Livre (básico)",
    fields=[{"name": "Frente"}, {"name": "Verso"}],
    templates=[{"name": "Card", "qfmt": "{{Frente}}", "afmt": "{{FrontSide}}<hr id=answer>{{Verso}}"}],
)

for path in sorted((ROOT / "decks").glob("*.yaml")):
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    deck = genanki.Deck(stable_id(d["id"]), f"Grade Livre::{d['title']}")
    for c in d["cards"]:
        deck.add_note(
            genanki.Note(
                model=MODEL,
                fields=[render(c["front"]), render(c["back"])],
                guid=genanki.guid_for(d["id"], c["id"]),
                tags=[re.sub(r"\s+", "-", t) for t in c.get("tags", [])],
            )
        )
    target = OUT / f"{d['id']}.apkg"
    genanki.Package(deck).write_to_file(target)
    print(f"{target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}: {len(d['cards'])} cards")
