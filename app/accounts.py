"""Accounts: sign in with Google or GitHub, one account per verified e-mail, the study state saved per account.

Without an account nothing is saved. The state is the same object the site keeps in memory (saved trails, statuses,
lessons watched, notes, cards, checklists), stored whole as JSON with a version number: a save from a device that
missed a newer one gets 409 and the current state back, so two devices never overwrite each other blindly.

SQLite in DATA_DIR (a Docker volume in production). Sessions are random tokens in an HttpOnly cookie; the database
keeps only their SHA-256, so a copy of the database opens no session. Settings (environment): PUBLIC_URL (the site's
address, for the providers' callback), GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET, GITHUB_CLIENT_ID and
GITHUB_CLIENT_SECRET (a provider without both is off), DATA_DIR.
"""

import base64
import hashlib
import io
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from urllib.parse import urlencode

import httpx
import segno
from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse, Response

DAY = 86400
SESSION_DAYS = 30
MAX_STATE = 2_000_000  # bytes: thousands of notes and cards fit
COOKIE, OAUTH_COOKIE = "gl_session", "gl_oauth"

PROVIDERS: dict[str, dict] = {
    "google": {
        "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
        "exchange": "https://oauth2.googleapis.com/token",
        "scope": "openid email profile",
        "extra": {"prompt": "select_account"},
    },
    "github": {
        "authorize": "https://github.com/login/oauth/authorize",
        "exchange": "https://github.com/login/oauth/access_token",
        "scope": "read:user user:email",
        "extra": {},
    },
}

SCHEMA = """
create table if not exists users (id integer primary key, email text unique not null, name text not null,
  created_at integer not null);
create table if not exists identities (provider text not null, subject text not null,
  user_id integer not null references users(id) on delete cascade, primary key (provider, subject));
create table if not exists sessions (token_hash text primary key,
  user_id integer not null references users(id) on delete cascade, expires_at integer not null);
create table if not exists states (user_id integer primary key references users(id) on delete cascade,
  data text not null, version integer not null, updated_at integer not null);
"""


def development() -> bool:
    return os.environ.get("ENVIRONMENT") == "development"


_ready: set[Path] = set()


def connect() -> sqlite3.Connection:
    folder = Path(os.environ.get("DATA_DIR", Path(__file__).resolve().parent.parent / "build" / "data"))
    folder.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(folder / "grade-livre.db", isolation_level=None)
    con.execute("pragma foreign_keys = on")
    if folder not in _ready:
        con.execute("pragma journal_mode = wal")
        con.executescript(SCHEMA)
        _ready.add(folder)
    return con


def offers() -> dict:
    """What this server has on: the sign-in providers (none: progress stays in the browser), the AI assistant, the
    donation channels and the contact e-mail."""
    return {
        "providers": configured(),
        "ai": bool(os.environ.get("OPENROUTER_API_KEY")),
        "donate": donations(),
        "contact": contact(),
    }


def contact() -> str:
    """The contact e-mail from .env, shown on the privacy page and in the footer; only one plain address counts."""
    email = os.environ.get("CONTACT_EMAIL", "").strip()
    return email if len(email) <= 254 and re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email) else ""


PIX_MAX = 77  # the longest Pix key, an e-mail address


def donations() -> dict:
    """Donation channels from .env: the Pix key as text, the Patreon and PicPay pages only as https links."""
    out = {}
    pix = os.environ.get("DONATE_PIX", "").strip()
    if 0 < len(pix) <= PIX_MAX and pix.isascii():
        out["pix"] = pix
    for name in ("patreon", "picpay"):
        url = os.environ.get(f"DONATE_{name.upper()}", "").strip()
        if url.startswith("https://"):
            out[name] = url
    return out


def pix_code(key: str, name: str = "Grade Livre", city: str = "Brasil") -> str:
    """The Pix "copia e cola" code for a key, with no amount. The format demands a name and a city; the payer's bank
    looks the key up and shows who holds it, so the project's name stands here."""

    def field(tag: str, value: str) -> str:
        return f"{tag}{len(value):02d}{value}"

    code = (
        field("00", "01")
        + field("26", field("00", "br.gov.bcb.pix") + field("01", key))
        + field("52", "0000")
        + field("53", "986")
        + field("58", "BR")
        + field("59", name[:25])
        + field("60", city[:15])
        + field("62", field("05", "***"))
        + "6304"
    )
    crc = 0xFFFF  # CRC-16/CCITT-FALSE over everything, the checksum's own tag and length included
    for byte in code.encode("ascii"):
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1 ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return f"{code}{crc:04X}"


async def pix_qr() -> Response:
    """The Pix key as a QR code for the support page; black on white, so it also reads on the dark theme."""
    key = donations().get("pix")
    if not key:
        return Response(status_code=404)
    out = io.BytesIO()
    segno.make(pix_code(key), error="m").save(out, kind="svg", light="white", omitsize=True, xmldecl=False)
    return Response(out.getvalue(), media_type="image/svg+xml")


def configured() -> list[str]:
    on = [p for p in PROVIDERS if os.environ.get(f"{p.upper()}_CLIENT_ID") and os.environ.get(f"{p.upper()}_CLIENT_SECRET")]
    return on + (["dev"] if development() else [])


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def user_of(request: Request) -> dict | None:
    """The signed-in person, from the session cookie; None when there is no valid session."""
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    with closing(connect()) as con:
        row = con.execute(
            "select u.id, u.email, u.name from sessions s join users u on u.id = s.user_id where s.token_hash = ? and s.expires_at > ?",
            (digest(token), int(time.time())),
        ).fetchone()
    return {"id": row[0], "email": row[1], "name": row[2]} if row else None


def other_site(request: Request) -> bool:
    """A request another site's page made from the visitor's browser: never let it change an account."""
    return request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none")


def callback_url(request: Request, provider: str) -> str:
    base = os.environ.get("PUBLIC_URL", "").rstrip("/") or str(request.base_url).rstrip("/")
    return f"{base}/auth/{provider}/callback"


def set_cookie(response, name: str, value: str, max_age: int) -> None:
    # Lax, not Strict: the provider sends the browser back here with a top-level redirect, which must carry it
    response.set_cookie(name, value, max_age=max_age, httponly=True, secure=not development(), samesite="lax", path="/")


def sign_in(
    con: sqlite3.Connection, provider: str, subject: str, email: str, name: str, current: int | None = None, trusted: bool = False
) -> str | None:
    """The account for this identity: the one already linked; else the signed-in one (`current`, linking); else the
    one with the same e-mail, only when the provider vouches the address belongs to this person now (`trusted`);
    else a new one. None when this sign-in may not join that account. Returns a new session token."""
    email = email.strip().lower()
    con.execute("begin immediate")
    row = con.execute("select user_id from identities where provider = ? and subject = ?", (provider, subject)).fetchone()
    if row and current and row[0] != current:  # linking an identity another account already has
        con.execute("rollback")
        return None
    if row:
        uid = row[0]
    else:
        found = con.execute("select id from users where email = ?", (email,)).fetchone()
        if current:
            uid = current
        elif found and trusted:
            uid = found[0]
        elif found:
            con.execute("rollback")
            return None
        else:
            uid = con.execute(
                "insert into users (email, name, created_at) values (?, ?, ?)", (email, name[:120] or email, int(time.time()))
            ).lastrowid
        con.execute("insert into identities (provider, subject, user_id) values (?, ?, ?)", (provider, subject, uid))
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    con.execute("delete from sessions where expires_at <= ?", (now,))
    con.execute("insert into sessions values (?, ?, ?)", (digest(token), uid, now + SESSION_DAYS * DAY))
    con.execute("commit")
    return token


def signed_in(token: str, to: str = "/#mine") -> RedirectResponse:
    response = RedirectResponse(to, status_code=303)
    set_cookie(response, COOKIE, token, SESSION_DAYS * DAY)
    response.delete_cookie(OAUTH_COOKIE, path="/")
    return response


def failed(page: str = "login-failed") -> RedirectResponse:
    response = RedirectResponse("/#" + page, status_code=303)
    response.delete_cookie(OAUTH_COOKIE, path="/")
    return response


async def start(request: Request) -> RedirectResponse | JSONResponse:
    provider = request.path_params["provider"]
    if provider == "dev" and development():
        with closing(connect()) as con:
            token = sign_in(con, "dev", "dev", "dev@localhost", "Pessoa de teste", current=(user_of(request) or {}).get("id"))
        return signed_in(token) if token else failed("login-link")
    if provider not in configured() or provider not in PROVIDERS:
        return JSONResponse({"error": "provider off"}, status_code=404)
    p = PROVIDERS[provider]
    state, verifier = secrets.token_urlsafe(24), secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    query = {
        "client_id": os.environ[f"{provider.upper()}_CLIENT_ID"],
        "redirect_uri": callback_url(request, provider),
        "response_type": "code",
        "scope": p["scope"],
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        **p["extra"],
    }
    response = RedirectResponse(p["authorize"] + "?" + urlencode(query), status_code=303)
    # state and verifier stay in this browser, in a cookie, not in the database (nothing to fill with bogus starts):
    # a callback whose state this browser did not start is refused (login CSRF), and the cookie lives 10 minutes
    set_cookie(response, OAUTH_COOKIE, f"{provider}.{state}.{verifier}", 600)
    return response


async def identity(provider: str, client: httpx.AsyncClient, token: str) -> tuple[str, str, str, bool] | None:
    """(subject, verified e-mail, name, trusted) from the provider, or None when it has no verified e-mail. Trusted:
    a Gmail address through Google, which owns it and never hands it to someone else, so whoever signs in with it is
    its owner. A verified e-mail elsewhere only says it was confirmed once: an old employer's address, recycled since,
    can still sit verified on someone's GitHub."""
    auth = {"Authorization": f"Bearer {token}"}
    if provider == "google":
        info = (await client.get("https://openidconnect.googleapis.com/v1/userinfo", headers=auth)).json()
        if not info.get("email_verified") or not info.get("email"):
            return None
        trusted = info["email"].lower().endswith("@gmail.com")
        return str(info["sub"]), info["email"], info.get("name") or "", trusted
    gh = {**auth, "Accept": "application/vnd.github+json"}
    info = (await client.get("https://api.github.com/user", headers=gh)).json()
    emails = (await client.get("https://api.github.com/user/emails", headers=gh)).json()
    email = next((e["email"] for e in emails if e.get("primary") and e.get("verified")), None)
    return (str(info["id"]), email, info.get("name") or info.get("login") or "", False) if email else None


async def callback(request: Request):
    provider = request.path_params["provider"]
    state, code = request.query_params.get("state", ""), request.query_params.get("code", "")
    if provider not in PROVIDERS or provider not in configured() or not state or not code:
        return failed()
    started = request.cookies.get(OAUTH_COOKIE, "").split(".")
    if len(started) != 3 or started[0] != provider or not secrets.compare_digest(state.encode(), started[1].encode()):
        return failed()
    form = {
        "client_id": os.environ[f"{provider.upper()}_CLIENT_ID"],
        "client_secret": os.environ[f"{provider.upper()}_CLIENT_SECRET"],
        "code": code,
        "redirect_uri": callback_url(request, provider),
        "grant_type": "authorization_code",
        "code_verifier": started[2],
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(15, connect=5)) as client:
            res = await client.post(PROVIDERS[provider]["exchange"], data=form, headers={"Accept": "application/json"})
            token = res.json().get("access_token") if res.status_code == 200 else None
            who = await identity(provider, client, token) if token else None
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
        who = None
    if not who:
        return failed()
    current = user_of(request)
    with closing(connect()) as con:
        token = sign_in(con, provider, *who[:3], current=current["id"] if current else None, trusted=who[3])
    if not token:
        return failed("login-link")
    return signed_in(token, "/#account" if current else "/#mine")


async def me(request: Request) -> JSONResponse:
    """Who is signed in and their saved state; without a session, which providers the site offers."""
    user = user_of(request)
    if not user:
        return JSONResponse({"user": None, **offers()}, headers={"Cache-Control": "no-store"})
    with closing(connect()) as con:
        row = con.execute("select data, version from states where user_id = ?", (user["id"],)).fetchone()
        linked = [r[0] for r in con.execute("select provider from identities where user_id = ?", (user["id"],))]
        con.execute(
            "update sessions set expires_at = ? where token_hash = ?",
            (int(time.time()) + SESSION_DAYS * DAY, digest(request.cookies[COOKIE])),
        )
    body = {
        "user": {"name": user["name"], "email": user["email"], "linked": sorted(linked)},
        **offers(),
        "state": json.loads(row[0]) if row else None,
        "version": row[1] if row else 0,
    }
    response = JSONResponse(body, headers={"Cache-Control": "no-store"})
    # the session lasts 30 days from the last use: the server moved its end, so the cookie moves with it
    set_cookie(response, COOKIE, request.cookies[COOKIE], SESSION_DAYS * DAY)
    return response


async def save_state(request: Request) -> JSONResponse:
    if other_site(request):
        return JSONResponse({"error": "other origin"}, status_code=403)
    user = user_of(request)
    if not user:
        return JSONResponse({"error": "not signed in"}, status_code=401)
    data = b""
    async for chunk in request.stream():
        data += chunk
        if len(data) > MAX_STATE:
            return JSONResponse({"error": "state too large"}, status_code=413)
    try:
        body = json.loads(data)
    except (ValueError, RecursionError):
        return JSONResponse({"error": "invalid body"}, status_code=400)
    if not isinstance(body, dict) or not isinstance(body.get("state"), dict) or not isinstance(body.get("version"), int):
        return JSONResponse({"error": "invalid body"}, status_code=400)
    with closing(connect()) as con:
        con.execute("begin immediate")
        row = con.execute("select data, version from states where user_id = ?", (user["id"],)).fetchone()
        current = row[1] if row else 0
        if body["version"] != current:
            con.execute("rollback")
            return JSONResponse({"error": "stale", "state": json.loads(row[0]) if row else None, "version": current}, status_code=409)
        con.execute(
            "insert or replace into states values (?, ?, ?, ?)",
            (user["id"], json.dumps(body["state"], ensure_ascii=False), current + 1, int(time.time())),
        )
        con.execute("commit")
    return JSONResponse({"version": current + 1})


async def logout(request: Request) -> JSONResponse:
    if other_site(request):
        return JSONResponse({"error": "other origin"}, status_code=403)
    token = request.cookies.get(COOKIE)
    if token:
        with closing(connect()) as con:
            con.execute("delete from sessions where token_hash = ?", (digest(token),))
    response = JSONResponse({"ok": True})
    response.delete_cookie(COOKIE, path="/")
    return response


async def delete_account(request: Request) -> JSONResponse:
    """Deletes the account, its sign-ins, sessions and saved state at once (LGPD art. 18)."""
    if other_site(request):
        return JSONResponse({"error": "other origin"}, status_code=403)
    user = user_of(request)
    if not user:
        return JSONResponse({"error": "not signed in"}, status_code=401)
    with closing(connect()) as con:
        con.execute("delete from users where id = ?", (user["id"],))
    response = JSONResponse({"ok": True})
    response.delete_cookie(COOKIE, path="/")
    return response


def routes(app) -> None:
    app.add_api_route("/auth/{provider}", start, methods=["GET"], response_model=None)
    app.add_api_route("/auth/{provider}/callback", callback, methods=["GET"], response_model=None)
    app.add_api_route("/api/me", me, methods=["GET"], response_model=None)
    app.add_api_route("/api/pix.svg", pix_qr, methods=["GET"], response_model=None)
    app.add_api_route("/api/me", delete_account, methods=["DELETE"], response_model=None)
    app.add_api_route("/api/state", save_state, methods=["PUT"], response_model=None)
    app.add_api_route("/api/logout", logout, methods=["POST"], response_model=None)
