"""Accounts: sign-in with Google and GitHub (providers mocked), one account per verified e-mail, the saved state."""

import os
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import accounts


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("PUBLIC_URL", "https://gradelivre.test")
    for p in ("GOOGLE", "GITHUB"):
        monkeypatch.setenv(f"{p}_CLIENT_ID", f"{p.lower()}-id")
        monkeypatch.setenv(f"{p}_CLIENT_SECRET", "test-secret")
    app = FastAPI()
    accounts.routes(app)
    return TestClient(app, base_url="https://testserver")


def provider(monkeypatch, email="ana@example.com", verified=True, subject="123"):
    """Google and GitHub answering as one person; records what the token exchange received."""
    seen = {}

    def handle(request: httpx.Request):
        url = str(request.url)
        if url.endswith("/token") or url.endswith("/access_token"):
            seen["form"] = parse_qs(request.content.decode())
            return httpx.Response(200, json={"access_token": "provider-token"})
        if "openidconnect" in url:
            return httpx.Response(200, json={"sub": subject, "email": email, "email_verified": verified, "name": "Ana"})
        if url.endswith("/user"):
            return httpx.Response(200, json={"id": 987, "login": "ana", "name": None})
        if url.endswith("/user/emails"):
            return httpx.Response(
                200,
                json=[
                    {"email": "old@example.com", "primary": False, "verified": True},
                    {"email": email, "primary": True, "verified": verified},
                ],
            )
        return httpx.Response(404)

    real = httpx.AsyncClient
    monkeypatch.setattr(accounts.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handle), **kw))
    return seen


def db_file():
    return Path(os.environ["DATA_DIR"]) / "grade-livre.db"


def sign_in(client, name="google"):
    start = client.get(f"/auth/{name}", follow_redirects=False)
    assert start.status_code == 303
    q = parse_qs(urlparse(start.headers["location"]).query)
    assert q["redirect_uri"] == [f"https://gradelivre.test/auth/{name}/callback"] and q["code_challenge_method"] == ["S256"]
    return client.get(f"/auth/{name}/callback", params={"state": q["state"][0], "code": "c"}, follow_redirects=False)


def test_google_sign_in_creates_an_account_and_a_secure_session(client, monkeypatch):
    seen = provider(monkeypatch)
    res = sign_in(client)
    assert res.status_code == 303 and res.headers["location"] == "/#mine"
    cookie = next(c for c in res.headers.get_list("set-cookie") if c.startswith("gl_session="))
    assert "HttpOnly" in cookie and "Secure" in cookie and "samesite=lax" in cookie.lower()
    assert seen["form"]["code_verifier"] and seen["form"]["client_secret"] == ["test-secret"]
    me = client.get("/api/me").json()
    assert me["user"] == {"name": "Ana", "email": "ana@example.com"} and me["state"] is None and me["version"] == 0
    # the database keeps a hash of the session, never the token itself
    token = client.cookies["gl_session"]
    with sqlite3.connect(db_file()) as con:
        assert con.execute("select token_hash from sessions").fetchall() == [(accounts.digest(token),)]


def test_github_with_the_same_email_joins_the_same_account(client, monkeypatch):
    provider(monkeypatch)
    sign_in(client, "google")
    client.put("/api/state", json={"state": {"saved": ["python"]}, "version": 0})
    client.cookies.clear()
    sign_in(client, "github")
    assert client.get("/api/me").json()["state"] == {"saved": ["python"]}


def test_unverified_email_or_a_foreign_state_does_not_sign_in(client, monkeypatch):
    provider(monkeypatch, verified=False)
    assert sign_in(client).headers["location"] == "/#login-failed"
    provider(monkeypatch)
    start = client.get("/auth/google", follow_redirects=False)
    state = parse_qs(urlparse(start.headers["location"]).query)["state"][0]
    client.cookies.clear()  # the callback comes to a browser that did not start this sign-in (login CSRF)
    res = client.get("/auth/google/callback", params={"state": state, "code": "c"}, follow_redirects=False)
    assert res.headers["location"] == "/#login-failed" and "gl_session" not in client.cookies
    # a state is used once
    client.cookies.set("gl_oauth", state)
    assert (
        client.get("/auth/google/callback", params={"state": state, "code": "c"}, follow_redirects=False).headers["location"]
        == "/#login-failed"
    )


def test_providers_off_without_keys_and_dev_only_in_development(client, monkeypatch):
    monkeypatch.delenv("GITHUB_CLIENT_SECRET")
    assert client.get("/api/me").json() == {"user": None, "providers": ["google"]}
    assert client.get("/auth/github", follow_redirects=False).status_code == 404
    assert client.get("/auth/dev", follow_redirects=False).status_code == 404
    monkeypatch.setenv("ENVIRONMENT", "development")
    assert client.get("/auth/dev", follow_redirects=False).status_code == 303
    assert client.get("/api/me").json()["user"]["email"] == "dev@localhost"


def test_state_saves_with_versions_and_refuses_a_stale_save(client, monkeypatch):
    provider(monkeypatch)
    assert client.put("/api/state", json={"state": {}, "version": 0}).status_code == 401
    sign_in(client)
    assert client.put("/api/state", json={"state": {"saved": ["a"]}, "version": 0}).json() == {"version": 1}
    stale = client.put("/api/state", json={"state": {"saved": ["b"]}, "version": 0})
    assert stale.status_code == 409 and stale.json()["state"] == {"saved": ["a"]} and stale.json()["version"] == 1
    assert client.put("/api/state", json={"state": {"saved": ["b"]}, "version": 1}).json() == {"version": 2}
    assert client.put("/api/state", json={"state": [], "version": 2}).status_code == 400
    big = {"state": {"notes": "x" * (accounts.MAX_STATE + 1)}, "version": 2}
    assert client.put("/api/state", json=big).status_code == 413
    other = client.put("/api/state", json={"state": {}, "version": 2}, headers={"Sec-Fetch-Site": "cross-site"})
    assert other.status_code == 403


def test_logout_and_delete_account(client, monkeypatch):
    provider(monkeypatch)
    sign_in(client)
    client.put("/api/state", json={"state": {"saved": ["a"]}, "version": 0})
    assert client.post("/api/logout", headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.post("/api/logout").status_code == 200
    assert client.get("/api/me").json()["user"] is None
    sign_in(client)
    assert client.delete("/api/me").status_code == 200
    with sqlite3.connect(db_file()) as con:
        counts = [
            con.execute(q).fetchone()[0]
            for q in (
                "select count(*) from users",
                "select count(*) from identities",
                "select count(*) from sessions",
                "select count(*) from states",
            )
        ]
    assert counts == [0, 0, 0, 0]


def test_ai_limits_count_the_account_when_signed_in(client, monkeypatch):
    from starlette.requests import Request

    from app import ai

    def req(cookie=""):
        return Request({"type": "http", "headers": [(b"cookie", cookie.encode())], "client": ("10.0.0.1", 1)})

    assert ai.asker(req()) == ("10.0.0.1", ai.PER_DAY)
    monkeypatch.setenv("ENVIRONMENT", "development")
    client.get("/auth/dev", follow_redirects=False)
    who, per_day = ai.asker(req(f"gl_session={client.cookies['gl_session']}"))
    assert who.startswith("user:") and per_day == ai.PER_DAY_USER
