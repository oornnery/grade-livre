import importlib
import json
import re
import subprocess
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import build as b
from app import main


@pytest.fixture(scope="session")
def dist(tmp_path_factory):
    d = tmp_path_factory.mktemp("dist")
    b.build(d)
    return d


@pytest.fixture()
def client(dist, monkeypatch):
    monkeypatch.setattr(main, "DIST", dist)
    monkeypatch.setattr(main, "DEVELOPMENT", False)
    return TestClient(main.create_app())


def asset(dist, ext):
    [path] = (dist / "assets").glob(f"app.*.{ext}")
    return path


def test_build_writes_the_site(dist):
    for name in ("index.html", "data.json"):
        assert (dist / name).is_file(), name
    html = (dist / "index.html").read_text(encoding="utf-8")
    for ext in ("css", "js"):
        path = asset(dist, ext)
        assert re.fullmatch(rf"app\.[0-9a-f]{{10}}\.{ext}", path.name)
        assert f'"assets/{path.name}"' in html, "index.html links the hashed name"
    assert not list(dist.glob(".build-*")), "the temporary folder is removed"
    data = json.loads((dist / "data.json").read_text(encoding="utf-8"))
    assert len(data["resources"]) > 100 and data["trails"] and data["decks"]


def test_page_has_no_inline_script_or_style(dist):
    html = (dist / "index.html").read_text(encoding="utf-8")
    assert html.startswith("<!doctype html>")
    assert not re.search(r"<script(?![^>]*\bsrc=)", html), "inline <script> would break the CSP"
    assert "<style" not in html


def test_home_link_preview_image_is_at_the_public_address(client, monkeypatch):
    """Link previews need the image at an absolute address, and the page is built without the domain."""
    monkeypatch.setenv("PUBLIC_URL", "https://gradelivre.test/")
    assert '<meta property="og:image" content="https://gradelivre.test/link-preview.png">' in client.get("/").text


def test_home_with_security_headers(client):
    r = client.get("/")
    assert r.status_code == 200
    csp = r.headers["content-security-policy"]
    script_src = next(d for d in csp.split("; ") if d.startswith("script-src "))
    assert script_src == (
        "script-src 'self' https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js https://www.youtube.com/iframe_api"
        " https://www.youtube.com/s/player/"
    ), "external scripts only by exact URL or path"
    assert "frame-src https://www.youtube-nocookie.com;" in csp, "only the privacy-enhanced player may be framed"
    assert r.headers["x-content-type-options"] == "nosniff"
    assert "strict-transport-security" in r.headers


def test_assets_and_data(client, dist):
    r = client.get(f"/assets/{asset(dist, 'js').name}")
    assert r.status_code == 200
    assert r.headers["cache-control"] == "public, max-age=31536000, immutable"
    assert client.get("/data.json").headers["cache-control"] == "no-cache"
    assert client.get("/").headers["cache-control"] == "no-cache"


def test_astro_assets_are_cached_for_long(client, dist):
    (dist / "_astro").mkdir(exist_ok=True)
    (dist / "_astro" / "site.Ab12Cd34.css").write_text("a{}", encoding="utf-8")
    r = client.get("/_astro/site.Ab12Cd34.css")
    assert r.status_code == 200
    assert r.headers["cache-control"] == "public, max-age=31536000, immutable"


@pytest.mark.parametrize(("environment", "hsts"), [(None, True), ("production", True), ("development", False)])
def test_hsts_unless_development(environment, hsts, dist, monkeypatch):
    if environment is None:
        monkeypatch.delenv("ENVIRONMENT", raising=False)
    else:
        monkeypatch.setenv("ENVIRONMENT", environment)
    monkeypatch.setenv("DIST_DIR", str(dist))
    monkeypatch.setattr(b, "build_if_stale", lambda dist: False)
    try:
        importlib.reload(main)
        assert main.DEVELOPMENT is not hsts
        r = TestClient(main.create_app()).get("/healthz")
        assert ("strict-transport-security" in r.headers) is hsts
    finally:
        monkeypatch.undo()
        importlib.reload(main)


def fake_data(out):
    (out / "data.json").write_text('{"resources": [], "trails": [], "decks": []}', encoding="utf-8")


def test_build_replaces_only_what_it_wrote(tmp_path, monkeypatch):
    monkeypatch.setattr(b, "WEB", tmp_path / "no-web")
    monkeypatch.setattr(b, "build_data", lambda: SimpleNamespace(main=fake_data))
    dist = tmp_path / "dist"
    (dist / "old-page").mkdir(parents=True)
    (dist / "notes.txt").write_text("not from the build", encoding="utf-8")
    (dist / b.MANIFEST).write_text("old-page\nindex.html\n", encoding="utf-8")
    b.build(dist)
    assert (dist / "notes.txt").read_text(encoding="utf-8") == "not from the build"
    assert not (dist / "old-page").exists(), "what the last build wrote and this one did not is removed"
    assert (dist / "index.html").is_file() and "data.json" in (dist / b.MANIFEST).read_text(encoding="utf-8")


def test_failed_build_keeps_the_working_site(tmp_path, monkeypatch):
    def invalid(out):
        raise subprocess.CalledProcessError(1, "validate.py")

    monkeypatch.setattr(b, "WEB", tmp_path / "no-web")
    monkeypatch.setattr(b, "build_data", lambda: SimpleNamespace(main=fake_data))
    dist = tmp_path / "dist"
    b.build(dist)
    before = sorted(p.relative_to(dist) for p in dist.rglob("*"))
    monkeypatch.setattr(b, "build_data", lambda: SimpleNamespace(main=invalid))
    with pytest.raises(subprocess.CalledProcessError):
        b.build(dist)
    assert sorted(p.relative_to(dist) for p in dist.rglob("*")) == before


def test_build_data_reloads_the_subjects_module():
    first = b.build_data().subject_of
    assert b.build_data().subject_of is not first, "a fresh scripts/subjects.py on every build"


def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200 and r.json()["ok"] is True


def test_healthz_fails_when_the_pages_were_built_for_another_address(dist, tmp_path, monkeypatch):
    (tmp_path / "data.json").write_text((dist / "data.json").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: http://localhost:8000/sitemap.xml\n", encoding="utf-8")
    monkeypatch.setattr(main, "DIST", tmp_path)
    monkeypatch.setattr(main, "DEVELOPMENT", False)
    health = TestClient(main.create_app())
    monkeypatch.delenv("PUBLIC_URL", raising=False)
    assert health.get("/healthz").status_code == 200
    monkeypatch.setenv("PUBLIC_URL", "https://gradelivre.test/")
    r = health.get("/healthz")
    assert r.status_code == 503 and "http://localhost:8000" in r.json()["error"]
    monkeypatch.setenv("PUBLIC_URL", "http://localhost:8000")
    assert health.get("/healthz").status_code == 200


def test_healthz_without_build(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DIST", tmp_path)
    monkeypatch.setattr(main, "DEVELOPMENT", False)
    assert TestClient(main.create_app()).get("/healthz").status_code == 503


def test_unknown_path_is_404(client):
    assert client.get("/nada-aqui").status_code == 404


def test_build_if_stale_skips_fresh_build(dist):
    assert b.build_if_stale(dist) is False


def test_account_routes_are_served_and_never_cached(client, tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.delenv("GOOGLE_CLIENT_ID", raising=False)
    monkeypatch.delenv("GITHUB_CLIENT_ID", raising=False)
    res = client.get("/api/me")
    assert res.json()["user"] is None and res.headers["cache-control"] == "no-store"
    assert "content-security-policy" in res.headers
    assert client.get("/auth/google", follow_redirects=False).status_code == 404  # no keys: provider off
