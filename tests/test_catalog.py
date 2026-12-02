import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent


def test_catalog_validates():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate.py")], capture_output=True, text=True, cwd=ROOT)  # noqa: S603
    assert r.returncode == 0, r.stdout + r.stderr


def test_no_secrets_in_the_catalog():
    for f in ROOT.joinpath("catalog").rglob("*.yaml"):
        text = f.read_text(encoding="utf-8")
        assert "AIza" not in text and "key=" not in text, f


def test_links_are_https_or_http():
    for f in ROOT.joinpath("catalog").rglob("*.yaml"):
        url = yaml.safe_load(f.read_text(encoding="utf-8")).get("url", "")
        assert not url or url.startswith(("https://", "http://")), f


def test_step_has_resource_or_pending():
    schema = json.loads((ROOT / "schema" / "trail.schema.json").read_text(encoding="utf-8"))
    base = {"id": "t", "title": "T", "description": "D"}
    jsonschema.validate({**base, "steps": [{"resource": "x"}, {"pending": "Tema", "comment": "falta"}]}, schema)
    for bad in ({"module": "M"}, {"resource": "x", "pending": "Tema"}):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate({**base, "steps": [bad]}, schema)


def test_certifications_say_what_the_exam_costs_and_when_it_was_checked():
    """Exam prices and free-exam programs change: each certification carries the price and the date it was seen."""
    for path in (ROOT / "catalog" / "certifications").glob("*.yaml"):
        r = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert r.get("exam_cost") and r.get("exam_checked_at"), path.name
        assert r.get("cost"), path.name  # free study material; "gratuito com parte paga" when the exam is paid


def test_no_youtube_view_counts_in_the_catalog():
    """API data (views) may only be kept 30 days: it lives in build/ and in the generated files, never in git."""
    import re

    for f in ROOT.joinpath("catalog").rglob("*.yaml"):
        assert not re.search(r"\d[\d.]* visualiza", f.read_text(encoding="utf-8")), f


def test_no_two_resources_share_name_and_institution():
    """Their pages would have the same title; usually it is the same course uploaded twice."""
    seen = {}
    for f in ROOT.joinpath("catalog").rglob("*.yaml"):
        r = yaml.safe_load(f.read_text(encoding="utf-8"))
        key = (r["name"].strip().lower(), str(r.get("institution", "")).strip().lower())
        assert key not in seen, f"{f.name} and {seen[key]}"
        seen[key] = f.name
