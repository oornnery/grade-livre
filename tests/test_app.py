import json
import re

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


def test_build_writes_the_site(dist):
    for name in ("index.html", "assets/app.css", "assets/app.js", "data.json"):
        assert (dist / name).is_file(), name
    data = json.loads((dist / "data.json").read_text(encoding="utf-8"))
    assert len(data["resources"]) > 100 and data["trails"] and data["decks"]


def test_page_has_no_inline_script_or_style(dist):
    html = (dist / "index.html").read_text(encoding="utf-8")
    assert html.startswith("<!doctype html>")
    assert not re.search(r"<script(?![^>]*\bsrc=)", html), "inline <script> would break the CSP"
    assert "<style" not in html


def test_home_with_security_headers(client):
    r = client.get("/")
    assert r.status_code == 200
    csp = r.headers["content-security-policy"]
    assert "script-src 'self'" in csp
    assert "frame-src https://www.youtube-nocookie.com;" in csp, "only the privacy-enhanced player may be framed"
    assert r.headers["x-content-type-options"] == "nosniff"
    assert "strict-transport-security" in r.headers


def test_assets_and_data(client):
    assert client.get("/assets/app.js").status_code == 200
    assert client.get("/data.json").headers["cache-control"] == "no-cache"


def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200 and r.json()["ok"] is True


def test_healthz_without_build(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DIST", tmp_path)
    monkeypatch.setattr(main, "DEVELOPMENT", False)
    assert TestClient(main.create_app()).get("/healthz").status_code == 503


def test_unknown_path_is_404(client):
    assert client.get("/nada-aqui").status_code == 404


def test_build_if_stale_skips_fresh_build(dist):
    assert b.build_if_stale(dist) is False
