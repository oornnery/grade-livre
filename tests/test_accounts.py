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

REAL_CLIENT = httpx.AsyncClient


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


def provider(monkeypatch, email="ana@gmail.com", verified=True, subject="123"):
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

    monkeypatch.setattr(accounts.httpx, "AsyncClient", lambda **kw: REAL_CLIENT(transport=httpx.MockTransport(handle), **kw))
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
    assert me["user"] == {"name": "Ana", "email": "ana@gmail.com", "linked": ["google"]}
    assert me["state"] is None and me["version"] == 0 and me["providers"] == ["google", "github"]
    # each visit moves the end of the session: the cookie is sent again with the new end
    assert "gl_session=" in client.get("/api/me").headers["set-cookie"]
    # state and verifier live in the browser's cookie, never in the database
    with sqlite3.connect(db_file()) as con:
        tables = {r[0] for r in con.execute("select name from sqlite_master where type = 'table'")}
    assert tables == {"users", "identities", "sessions", "states"}
    # the database keeps a hash of the session, never the token itself
    token = client.cookies["gl_session"]
    with sqlite3.connect(db_file()) as con:
        assert con.execute("select token_hash from sessions").fetchall() == [(accounts.digest(token),)]


def test_an_email_joins_an_account_only_through_gmail_or_a_link(client, monkeypatch):
    provider(monkeypatch)
    assert sign_in(client, "github").headers["location"] == "/#mine"
    client.put("/api/state", json={"state": {"saved": ["python"]}, "version": 0})
    client.cookies.clear()
    # Google owns a Gmail address: signing in with it joins the account GitHub made for the same address
    sign_in(client, "google")
    assert client.get("/api/me").json()["state"] == {"saved": ["python"]}


def test_a_verified_email_from_github_does_not_open_someone_elses_account(client, monkeypatch):
    provider(monkeypatch, email="ana@empresa.com.br")
    sign_in(client, "google")
    client.put("/api/state", json={"state": {"notes": "minhas"}, "version": 0})
    client.cookies.clear()
    # a GitHub account with that address verified (maybe years ago, maybe recycled) gets no way in
    res = sign_in(client, "github")
    assert res.headers["location"] == "/#login-link" and "gl_session" not in client.cookies
    # the owner links GitHub from their account, signed in
    sign_in(client, "google")
    assert sign_in(client, "github").headers["location"] == "/#account"
    assert client.get("/api/me").json()["user"]["linked"] == ["github", "google"]
    client.cookies.clear()
    sign_in(client, "github")
    assert client.get("/api/me").json()["state"] == {"notes": "minhas"}


def test_linking_an_identity_of_another_account_is_refused(client, monkeypatch):
    provider(monkeypatch, email="bia@outro.com")
    sign_in(client, "github")
    client.cookies.clear()
    provider(monkeypatch, email="ana@gmail.com", subject="999")
    sign_in(client, "google")
    assert sign_in(client, "github").headers["location"] == "/#login-link"


def test_unverified_email_or_a_foreign_state_does_not_sign_in(client, monkeypatch):
    provider(monkeypatch, verified=False)
    assert sign_in(client).headers["location"] == "/#login-failed"
    provider(monkeypatch)
    start = client.get("/auth/google", follow_redirects=False)
    state = parse_qs(urlparse(start.headers["location"]).query)["state"][0]
    client.cookies.clear()  # the callback comes to a browser that did not start this sign-in (login CSRF)
    res = client.get("/auth/google/callback", params={"state": state, "code": "c"}, follow_redirects=False)
    assert res.headers["location"] == "/#login-failed" and "gl_session" not in client.cookies
    # a state is used once, and only with the provider that started it
    client.cookies.set("gl_oauth", f"github.{state}.v")
    assert (
        client.get("/auth/google/callback", params={"state": state, "code": "c"}, follow_redirects=False).headers["location"]
        == "/#login-failed"
    )
    client.cookies.set("gl_oauth", state)
    assert (
        client.get("/auth/google/callback", params={"state": state, "code": "c"}, follow_redirects=False).headers["location"]
        == "/#login-failed"
    )


def test_providers_off_without_keys_and_dev_only_in_development(client, monkeypatch):
    monkeypatch.delenv("GITHUB_CLIENT_SECRET")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    assert client.get("/api/me").json() == {"user": None, "providers": ["google"], "ai": False, "donate": {}, "contact": ""}
    assert client.get("/auth/github", follow_redirects=False).status_code == 404
    assert client.get("/auth/dev", follow_redirects=False).status_code == 404
    monkeypatch.setenv("ENVIRONMENT", "development")
    assert client.get("/auth/dev", follow_redirects=False).status_code == 303
    assert client.get("/api/me").json()["user"]["email"] == "dev@localhost"


def test_a_server_without_keys_offers_no_sign_in_and_no_ai(client, monkeypatch):
    # the page then keeps progress in the browser and hides the assistant
    for name in ("GOOGLE_CLIENT_ID", "GITHUB_CLIENT_ID", "OPENROUTER_API_KEY", "DONATE_PIX", "DONATE_PATREON", "DONATE_PICPAY"):
        monkeypatch.delenv(name, raising=False)
    assert client.get("/api/me").json() == {"user": None, "providers": [], "ai": False, "donate": {}, "contact": ""}
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    assert client.get("/api/me").json()["ai"] is True


def test_donation_channels_come_from_env_and_links_only_over_https(client, monkeypatch):
    monkeypatch.setenv("DONATE_PIX", " 123e4567-e89b-12d3-a456-426614174000 ")
    monkeypatch.setenv("DONATE_PATREON", "https://www.patreon.com/gradelivre")
    monkeypatch.setenv("DONATE_PICPAY", "javascript:alert(1)")
    assert client.get("/api/me").json()["donate"] == {
        "pix": "123e4567-e89b-12d3-a456-426614174000",
        "patreon": "https://www.patreon.com/gradelivre",
    }
    monkeypatch.setenv("DONATE_PIX", "x" * (accounts.PIX_MAX + 1))
    monkeypatch.setenv("DONATE_PATREON", "http://www.patreon.com/gradelivre")
    assert client.get("/api/me").json()["donate"] == {}


def test_pix_code_matches_the_central_bank_example():
    # the static code in the Central Bank's BR Code manual, checksum included
    assert accounts.pix_code("123e4567-e12b-12d1-a456-426655440000", "Fulano de Tal", "BRASILIA") == (
        "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
        "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
    )


def test_pix_qr_code_is_served_only_for_a_key_that_is_set(client, monkeypatch):
    monkeypatch.delenv("DONATE_PIX", raising=False)
    assert client.get("/api/pix.svg").status_code == 404
    monkeypatch.setenv("DONATE_PIX", "chave-com-acento-é")
    assert client.get("/api/pix.svg").status_code == 404 and client.get("/api/me").json()["donate"] == {}
    monkeypatch.setenv("DONATE_PIX", "123e4567-e89b-12d3-a456-426614174000")
    answer = client.get("/api/pix.svg")
    assert answer.status_code == 200 and answer.headers["content-type"] == "image/svg+xml"
    assert answer.text.startswith("<svg") and "viewBox" in answer.text


def test_contact_email_comes_from_env_and_must_be_one_plain_address(client, monkeypatch):
    monkeypatch.setenv("CONTACT_EMAIL", " contact@example.org ")
    assert client.get("/api/me").json()["contact"] == "contact@example.org"
    for bad in ("not an address", "a@b", 'x"><script>@example.org', "a@example.org, b@example.org", "a@example.org?subject=x"):
        monkeypatch.setenv("CONTACT_EMAIL", bad)
        assert client.get("/api/me").json()["contact"] == "", bad


def test_state_saves_with_versions_and_refuses_a_stale_save(client, monkeypatch):
    provider(monkeypatch)
    assert client.put("/api/state", json={"state": {}, "version": 0}).status_code == 401
    sign_in(client)
    assert client.put("/api/state", json={"state": {"saved": ["a"]}, "version": 0}).json() == {"version": 1}
    stale = client.put("/api/state", json={"state": {"saved": ["b"]}, "version": 0})
    assert stale.status_code == 409 and stale.json()["state"] == {"saved": ["a"]} and stale.json()["version"] == 1
    assert client.put("/api/state", json={"state": {"saved": ["b"]}, "version": 1}).json() == {"version": 2}
    assert client.put("/api/state", json={"state": [], "version": 2}).status_code == 400
    deep = '{"state": ' + "[" * 100_000 + "]" * 100_000 + ', "version": 2}'
    assert client.put("/api/state", content=deep, headers={"Content-Type": "application/json"}).status_code == 400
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

    assert ai.asker(req()) == [("10.0.0.1", ai.PER_DAY)]
    monkeypatch.setenv("ENVIRONMENT", "development")
    client.get("/auth/dev", follow_redirects=False)
    # counted by the account and by the address: a second account on the same connection shares the address limit
    (who, per_day), address = ai.asker(req(f"gl_session={client.cookies['gl_session']}"))
    assert who.startswith("user:") and per_day == ai.PER_DAY_USER and address == ("10.0.0.1", ai.PER_DAY_USER)
