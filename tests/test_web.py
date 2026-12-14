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
        # absolute: PUBLIC_URL when the build had it, the development address otherwise
        assert re.search(r'<link rel="canonical" href="https?://[^"]+/">', html), page
        assert re.search(r'<link rel="stylesheet" href="/_astro/[^"]+\.css">', html), page
        assert re.search(r'<meta property="og:image" content="https?://[^"]+/link-preview\.png">', html), page
    assert (b.WEB / "link-preview.png").is_file(), "web/public/ goes into the build as it is"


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


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_search_tolerates_accents_and_typos():
    """A word found in the catalog matches only as typed; a typo matches whole catalog words within 1 or 2 edits."""
    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    parts = [
        re.search(r"^const norm = .*$", js, re.M),
        re.search(r"^function edits\(a, b, k\) \{.*?\n\}", js, re.S | re.M),
        re.search(r"^function fuzzy\(w, words\) \{.*?\n\}", js, re.S | re.M),
        re.search(r"^const hayOf = .*$", js, re.M),
        re.search(r"^const nearest = .*$", js, re.M),
    ]
    assert all(parts)
    words = ["calculo", "algoritmos", "python", "fisica", "quantica", "redes", "computadores", "online", "line"]
    queries = ["calculo", "calc", "calclo", "calclu", "algortimos", "algirtmos", "pyton", "pyt", "fisca", "lyne"]
    script = (
        "\n".join(p.group(0) for p in parts if p)
        + f"""
const W = {json.dumps(words)}, words = () => W;
const out = Object.fromEntries({json.dumps(queries)}.map(q => [q, fuzzy(q, words)]));
out.hay = hayOf("Física Quântica", ["Cálculo-II"]);
out.online = nearest(fuzzy("lyne", words), hayOf("Curso online"));
out.accents = nearest(fuzzy("quantica", words), hayOf("Física Quântica"));
process.stdout.write(JSON.stringify(out));"""
    )
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)  # noqa: S603, S607
    assert out["calculo"] == [["calculo", 0]]
    assert out["calc"] == [["calc", 0]]
    assert out["calclo"] == [["calclo", 0], [" calculo ", 1]]
    assert out["calclu"] == [["calclu", 0]]
    assert out["algortimos"] == [["algortimos", 0], [" algoritmos ", 1]]
    assert out["algirtmos"] == [["algirtmos", 0], [" algoritmos ", 2]]
    assert out["pyton"] == [["pyton", 0], [" python ", 1]]
    assert out["pyt"] == [["pyt", 0]]
    assert out["fisca"] == [["fisca", 0], [" fisica ", 1]]
    assert out["hay"] == " fisica quantica calculo ii "
    assert out["online"] == -1
    assert out["accents"] == 0


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_map_grid_chains_keep_a_shared_tail_with_the_longest_chain():
    """Two starts meet: the longer chain keeps the tail, the shorter points to where it joins; missing subjects drop."""
    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    fn = re.search(r"^function gradeChains\(next, has\) \{.*?\n\}", js, re.S | re.M)
    assert fn
    nxt = {"A": "B", "B": "D", "C": "D", "D": "E", "E": "F", "X": "Y", "Y": "Z"}
    script = fn.group(0) + f"\nprocess.stdout.write(JSON.stringify(gradeChains({json.dumps(nxt)}, s => s !== 'Y')))"
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)  # noqa: S603, S607
    assert out == [
        {"items": ["A", "B", "D", "E", "F"], "join": ""},
        {"items": ["C"], "join": "D"},
        {"items": ["X", "Z"], "join": ""},
    ]
