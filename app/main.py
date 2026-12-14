"""The web app: serves the built site from dist/ with strict security headers."""

import json
import os
import re
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from app import accounts, ai
from app.build import ROOT, build_if_stale

DIST = Path(os.environ.get("DIST_DIR", ROOT / "dist"))
# Development (rebuild on change, no HSTS) is opt-in: `uv run task dev` and docker/compose.dev.yml set it.
DEVELOPMENT = os.environ.get("ENVIRONMENT") == "development"

# Scripts only from the site itself and three exact external sources: d3 7.8.5 (the map) from cdnjs, YouTube's IFrame
# API and the widget script it loads from /s/player/, which tell the page when a video ends, to mark it as watched.
# Styles from the site and Google Fonts. style-src-attr allows the inline style attributes the interface sets (bar
# widths, colours); never <style> or <script>. Lessons play in YouTube's privacy-enhanced player (frame-src).
CSP = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self' https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js https://www.youtube.com/iframe_api"
        " https://www.youtube.com/s/player/",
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
        if path.startswith(("/api/", "/auth/")):
            response.headers["Cache-Control"] = "no-store"
        elif path.endswith(".json") or path in ("/", "/index.html"):
            response.headers["Cache-Control"] = "no-cache"
        elif path.startswith(("/assets/", "/_astro/")):
            # both builds put a content hash in these file names (app.<hash>.js), so a new build is a new URL
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response


async def healthz() -> JSONResponse:
    data = DIST / "data.json"
    if not data.exists():
        return JSONResponse({"ok": False, "error": "site not built"}, status_code=503)
    # The static pages carry the public address from build time (canonical URLs, the sitemap). An image built
    # without PUBLIC_URL, or for another address, must not go live unnoticed.
    public, robots = os.environ.get("PUBLIC_URL", "").rstrip("/"), DIST / "robots.txt"
    built = re.search(r"^Sitemap: (https?://[^/\s]+)", robots.read_text(encoding="utf-8"), re.M) if robots.exists() else None
    if public and built and built.group(1) != public and not DEVELOPMENT:
        error = f"static pages built for {built.group(1)}, PUBLIC_URL is {public}: rebuild the image with PUBLIC_URL set"
        return JSONResponse({"ok": False, "error": error}, status_code=503)
    resources = len(json.loads(data.read_text(encoding="utf-8"))["resources"])
    return JSONResponse({"ok": True, "resources": resources})


async def home(request: Request) -> HTMLResponse:
    """The home page with the link preview's image at an absolute address, which previews require and only the
    environment knows (PUBLIC_URL, as for the sign-in callbacks): the page is built without the public address."""
    base = os.environ.get("PUBLIC_URL", "").rstrip("/") or str(request.base_url).rstrip("/")
    relative, absolute = 'content="/link-preview.png"', f'content="{base}/link-preview.png"'
    return HTMLResponse((DIST / "index.html").read_text(encoding="utf-8").replace(relative, absolute))


def create_app() -> FastAPI:
    if DEVELOPMENT:
        build_if_stale(DIST)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(Security)
    app.add_api_route("/healthz", healthz, methods=["GET"])
    app.add_api_route("/", home, methods=["GET"], response_model=None)
    app.add_api_route("/api/ask", ai.endpoint(DIST), methods=["POST"])
    app.add_api_route("/api/cards", ai.cards_endpoint(DIST), methods=["POST"])
    accounts.routes(app)
    app.mount("/", StaticFiles(directory=DIST, html=True, check_dir=False), name="site")
    return app
