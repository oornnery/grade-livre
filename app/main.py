"""The web app: serves the built site from dist/ with strict security headers."""

import json
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from app.build import ROOT, build_if_stale

DIST = Path(os.environ.get("DIST_DIR", ROOT / "dist"))
DEVELOPMENT = os.environ.get("ENVIRONMENT", "development") == "development"

# Scripts and styles only from the site itself, d3 (the map) from cdnjs and fonts from Google Fonts.
# style-src-attr allows the inline style attributes the interface sets (bar widths, colours); never <style> or <script>.
# Lessons play in YouTube's privacy-enhanced player (frame-src), and its IFrame API (script-src www.youtube.com, which
# also serves the widget script it loads) tells the page when a video ends, to mark it as watched.
CSP = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self' https://cdnjs.cloudflare.com https://www.youtube.com",
        "frame-src https://www.youtube-nocookie.com",
        "style-src 'self' https://fonts.googleapis.com",
        "style-src-attr 'unsafe-inline'",
        "font-src https://fonts.gstatic.com",
        "img-src 'self' data:",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
)
HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), interest-cohort=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}


class Security(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if DEVELOPMENT and request.url.path in ("/", "/index.html"):
            build_if_stale(DIST)
        response = await call_next(request)
        response.headers.update(HEADERS)
        if not DEVELOPMENT:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        path = request.url.path
        if path.endswith(".json") or path in ("/", "/index.html"):
            response.headers["Cache-Control"] = "no-cache"
        elif path.startswith("/assets/"):
            response.headers["Cache-Control"] = "public, max-age=3600"
        return response


async def healthz() -> JSONResponse:
    data = DIST / "data.json"
    if not data.exists():
        return JSONResponse({"ok": False, "error": "site not built"}, status_code=503)
    resources = len(json.loads(data.read_text(encoding="utf-8"))["resources"])
    return JSONResponse({"ok": True, "resources": resources})


def create_app() -> FastAPI:
    if DEVELOPMENT:
        build_if_stale(DIST)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(Security)
    app.add_api_route("/healthz", healthz, methods=["GET"])
    app.mount("/", StaticFiles(directory=DIST, html=True, check_dir=False), name="site")
    return app
