#!/usr/bin/env python3
"""Validates the catalog, the trails and the review decks. Usage: python scripts/validate.py [--export out.json]"""

import json
import pathlib
import sys

import yaml
from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors = []


def load(folder, schema):
    validator = Draft202012Validator(json.loads((ROOT / "schema" / schema).read_text(encoding="utf-8")))
    items = []
    for path in sorted((ROOT / folder).rglob("*.yaml")):
        item = yaml.safe_load(path.read_text(encoding="utf-8"))
        rel = path.relative_to(ROOT)
        for e in validator.iter_errors(item):
            errors.append(f"{rel}: {e.message}")
        if isinstance(item, dict):
            if item.get("id") != path.stem:
                errors.append(f"{rel}: the id must match the file name")
            item["_file"] = str(rel)
            items.append(item)
    return items


resources = load("catalog", "resource.schema.json")
trails = load("trails", "trail.schema.json")
decks = load("decks", "deck.schema.json")

ids, urls = {}, {}
for r in resources:
    if r.get("id") in ids:
        errors.append(f"{r['_file']}: duplicate id (also in {ids[r['id']]})")
    ids[r.get("id")] = r["_file"]
    u = (r.get("url") or "").rstrip("/")
    if u:
        if u in urls:
            errors.append(f"{r['_file']}: duplicate url (also in {urls[u]})")
        urls[u] = r["_file"]
for r in resources:
    for field in ("prerequisites", "practice", "via"):
        for ref in r.get(field, []):
            if ref not in ids:
                errors.append(f"{r['_file']}: {field} points to a missing resource: {ref}")
for t in trails:
    for s in t.get("steps", []):
        if "pending" not in s and s.get("resource") not in ids:
            errors.append(f"{t['_file']}: step points to a missing resource: {s.get('resource')}")
for d in decks:
    for rid in d.get("resources", []):
        if rid not in ids:
            errors.append(f"{d['_file']}: deck points to a missing resource: {rid}")
    seen = set()
    for c in d.get("cards", []):
        if c.get("id") in seen:
            errors.append(f"{d['_file']}: duplicate card id: {c.get('id')}")
        seen.add(c.get("id"))

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(resources)} resources, {len(trails)} trails, {len(decks)} decks, {sum(len(d['cards']) for d in decks)} cards")
pending = [(t["title"], s["pending"]) for t in trails for s in t["steps"] if "pending" in s]
if pending:
    print(f"{len(pending)} pending steps, with no resource in the catalog yet:")
    for title, topic in pending:
        print(f"  {title}: {topic}")
if "--export" in sys.argv:
    out = pathlib.Path(sys.argv[sys.argv.index("--export") + 1])
    for r in resources:
        r["group"] = pathlib.Path(r.pop("_file")).parent.name
    for item in trails + decks:
        item.pop("_file")
    out.write_text(json.dumps({"resources": resources, "trails": trails, "decks": decks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Exported to {out}")
