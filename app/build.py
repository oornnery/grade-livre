"""Builds the site into dist/: the page with its CSS and JavaScript as separate files, plus the data.

site/index.html is a single file (the same one published as the prototype), with its <style> and its
<script> inline. Serving it with a strict Content-Security-Policy needs them as files, so the build
moves each block to dist/assets/ and wraps the page in a full HTML document.

The static pages built by web/ (Astro: /trails/, /subjects/, /resources/, sitemap.xml) are copied in too,
when web/dist/ exists (uv run task web).
"""

import importlib.util
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site" / "index.html"
WEB = ROOT / "web" / "dist"
SOURCES = [SITE, ROOT / "catalog", ROOT / "trails", ROOT / "decks", ROOT / "schema", ROOT / "scripts", WEB]

HEAD = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Aulas abertas de universidades, organizadas por disciplina e em trilhas de estudo.">
{title}
{links}
<link rel="stylesheet" href="assets/app.css">
<script src="assets/app.js" defer></script>
</head>
<body>
"""

STYLE = re.compile(r"<style>(.*?)</style>", re.S)
SCRIPT = re.compile(r"<script>(.*?)</script>", re.S)
TITLE = re.compile(r"<title>.*?</title>", re.S)
LINKS = re.compile(r"<link [^>]*>")
META_CLAUDE = re.compile(r'<meta name="claude:[^"]*"[^>]*>\s*')

# The artifact skeleton's reset, which the published prototype gets from the host.
RESET = (
    ":root { color-scheme: light; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px) }\n"
    "body { margin: 0; font: 14px system-ui, sans-serif }\n"
    "img { max-width: 100% }\n"
    "[hidden] { display: none !important }\n"
)


def build_data():
    """Loads scripts/build_data.py, which also validates the catalog."""
    spec = importlib.util.spec_from_file_location("build_data", ROOT / "scripts" / "build_data.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("scripts/build_data.py not found")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def newest(paths: list[Path]) -> float:
    times = [0.0]
    for p in paths:
        if p.is_file():
            times.append(p.stat().st_mtime)
        elif p.is_dir():
            times.extend(f.stat().st_mtime for f in p.rglob("*") if f.is_file())
    return max(times)


def page(src: str) -> tuple[str, str, str]:
    """Splits the single-file page into (html, css, js)."""
    css = "\n".join(m.group(1) for m in STYLE.finditer(src))
    js = "\n".join(m.group(1) for m in SCRIPT.finditer(src))
    title = TITLE.search(src)
    links = LINKS.findall(src)
    body = SCRIPT.sub("", STYLE.sub("", src))
    body = META_CLAUDE.sub("", LINKS.sub("", TITLE.sub("", body))).strip()
    head = HEAD.format(title=title.group(0) if title else "<title>Grade Livre</title>", links="\n".join(links))
    return head + body + "\n</body>\n</html>\n", RESET + css, js


def build(dist: Path) -> dict:
    """Validates the catalog, generates the data and writes the site to dist/."""
    # empties dist/ but keeps the folder itself: in docker/compose.dev.yml it is a volume
    for old in dist.glob("*"):
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    (dist / "assets").mkdir(parents=True)
    # the static pages first, so the single-page app below always owns / and /assets/
    if WEB.is_dir():
        shutil.copytree(WEB, dist, dirs_exist_ok=True)
    build_data().main(dist)
    html, css, js = page(SITE.read_text(encoding="utf-8"))
    (dist / "index.html").write_text(html, encoding="utf-8")
    (dist / "assets" / "app.css").write_text(css, encoding="utf-8")
    (dist / "assets" / "app.js").write_text(js, encoding="utf-8")
    data = json.loads((dist / "data.json").read_text(encoding="utf-8"))
    return {"resources": len(data["resources"]), "trails": len(data["trails"]), "decks": len(data["decks"])}


def build_if_stale(dist: Path) -> bool:
    """Rebuilds when a source changed after the last build. Used by the development server."""
    index = dist / "index.html"
    if index.exists() and index.stat().st_mtime >= newest(SOURCES):
        return False
    build(dist)
    return True
