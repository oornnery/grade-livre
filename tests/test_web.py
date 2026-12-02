"""The static pages from web/ (Astro): the CSP rules on its output, and how the build and the app serve them."""

import json
import re
import shutil
import subprocess

import pytest
from fastapi.testclient import TestClient

from app import build as b
from app import main

PAGES = sorted(b.WEB.rglob("*.html")) if b.WEB.is_dir() else []
needs_web = pytest.mark.skipif(not PAGES, reason="web/dist not built (uv run task web)")


@needs_web
def test_web_output_has_no_inline_script_or_style():
    for page in PAGES:
        html = page.read_text(encoding="utf-8")
        assert not re.search(r"<script(?![^>]*\bsrc=)", html), f"inline <script> in {page} would break the CSP"
        assert "<style" not in html, f"inline <style> in {page} would break the CSP"


@needs_web
def test_web_pages_have_their_own_title_description_and_canonical():
    titles = set()
    for page in PAGES:
        html = page.read_text(encoding="utf-8")
        assert '<html lang="pt-BR">' in html, page
        title = re.search(r"<title>(.+?) · Grade Livre</title>", html)
        assert title and title.group(1) not in titles, f"missing or repeated title in {page}"
        titles.add(title.group(1))
        assert re.search(r'<meta name="description" content="[^"]+">', html), page
        assert re.search(r'<link rel="canonical" href="https://[^"]+/">', html), page
        assert re.search(r'<link rel="stylesheet" href="/_astro/[^"]+\.css">', html), page


@needs_web
def test_resource_pages_link_their_lessons_to_the_app():
    """A resource page lists only its own lessons (from dist/videos.json), each opening the app's lesson route."""
    listed = 0
    for page in sorted((b.WEB / "resources").glob("*/index.html")):
        rid, html = page.parent.name, page.read_text(encoding="utf-8")
        links = re.findall(r'href="/#lesson-([^"~]+)~[^"]+"', html)
        assert set(links) <= {rid}, page
        listed += bool(links)
    videos = b.ROOT / "dist" / "videos.json"
    if videos.is_file() and json.loads(videos.read_text(encoding="utf-8")):
        assert listed, "dist/videos.json has lessons but no resource page lists them (uv run task web)"


@pytest.fixture()
def site(tmp_path, monkeypatch):
    """A build with a fake web output: one trail page and an index.html that must not replace the app's."""
    web = tmp_path / "web"
    (web / "trails" / "x").mkdir(parents=True)
    (web / "trails" / "x" / "index.html").write_text("<!doctype html><title>x · Grade Livre</title>", encoding="utf-8")
    (web / "index.html").write_text("not the app", encoding="utf-8")
    monkeypatch.setattr(b, "WEB", web)
    dist = tmp_path / "dist"
    dist.mkdir()
    b.build(dist)
    monkeypatch.setattr(main, "DIST", dist)
    monkeypatch.setattr(main, "DEVELOPMENT", False)
    return dist


def test_build_copies_the_static_pages_next_to_the_app(site):
    assert (site / "trails" / "x" / "index.html").is_file()
    assert "not the app" not in (site / "index.html").read_text(encoding="utf-8")


def test_static_page_is_served_with_the_csp(site):
    client = TestClient(main.create_app())
    r = client.get("/trails/x/")
    assert r.status_code == 200 and "<title>x" in r.text
    assert "script-src 'self'" in r.headers["content-security-policy"]
    assert client.get("/trails/x", follow_redirects=False).status_code in (301, 307, 308)


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_anki_export_puts_one_card_per_line():
    """Tabs and line breaks inside a card would split it in Anki: they become spaces."""
    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    fn = re.search(r"function ankiText\(b\) \{.*?\n\}", js, re.S)
    assert fn
    deck = {"id": "d", "title": "Meu baralho", "cards": [{"front": "Uma\tpergunta", "back": "linha 1\nlinha 2", "video": "abc"}]}
    out = subprocess.run(  # noqa: S603
        ["node", "-e", f"{fn.group(0)}\nprocess.stdout.write(ankiText({json.dumps(deck)}))"],  # noqa: S607
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    assert out[3] == "#deck:Grade Livre::Meu baralho"
    assert out[5] == "Uma pergunta\tlinha 1 linha 2\taula-abc"
