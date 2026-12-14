"""Builds the site into dist/: the page with its CSS and JavaScript as separate files, plus the data.

site/index.html is a single file (the same one published as the prototype), with its <style> and its
<script> inline. Serving it with a strict Content-Security-Policy needs them as files, so the build
moves each block to dist/assets/ (app.<hash>.css and app.<hash>.js, so they can be cached for good)
and wraps the page in a full HTML document.

The build writes into a temporary folder inside dist/ and moves the result in only when everything worked,
so an invalid catalog leaves the working site in place. It replaces only what a build writes (the names it
lists in dist/.build), never other files in the folder.

The static pages built by web/ (Astro: /trails/, /subjects/, /resources/, sitemap.xml) are copied in too,
when web/dist/ exists (uv run task web).
"""

import hashlib
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site" / "index.html"
WEB = ROOT / "web" / "dist"
SOURCES = [SITE, ROOT / "catalog", ROOT / "trails", ROOT / "decks", ROOT / "schema", ROOT / "scripts", WEB]

DESCRIPTION = "Curadoria de cursos livres do YouTube, de universidades e professores, em trilhas de estudo."

# The Open Graph tags are the title, the text and the image that other sites show with a link to the page. The image is
# relative here, since the build does not know the public address; the app makes it absolute when serving (app/main.py).
HEAD = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Grade Livre">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="Grade Livre">
<meta property="og:description" content="{description}">
<meta property="og:image" content="/link-preview.png">
<meta property="og:image:alt" content="Página inicial do Grade Livre">
<meta name="twitter:card" content="summary_large_image">
{title}
{links}
<link rel="stylesheet" href="assets/{css}">
<script src="assets/{js}" defer></script>
</head>
<body>
"""

STYLE = re.compile(r"<style>(.*?)</style>", re.S)
SCRIPT = re.compile(r"<script>(.*?)</script>", re.S)
TITLE = re.compile(r"<title>.*?</title>", re.S)
LINKS = re.compile(r"<link [^>]*>")
META_CLAUDE = re.compile(r'<meta name="claude:[^"]*"[^>]*>\s*')
MANIFEST = ".build"  # the top-level names the last build wrote in dist/

# The artifact skeleton's reset, which the published prototype gets from the host.
RESET = (
    ":root { color-scheme: light; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px) }\n"
    "body { margin: 0; font: 14px system-ui, sans-serif }\n"
    "img { max-width: 100% }\n"
    "[hidden] { display: none !important }\n"
)


def build_data():
    """Loads scripts/build_data.py, which also validates the catalog."""
    # a fresh copy of the scripts it imports, so the development server sees their changes
    sys.modules.pop("subjects", None)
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


def hashed(name: str, text: str) -> str:
    """app.css -> app.<first 10 hex of its sha256>.css"""
    stem, ext = name.rsplit(".", 1)
    return f"{stem}.{hashlib.sha256(text.encode()).hexdigest()[:10]}.{ext}"


def page(src: str) -> tuple[str, dict[str, str]]:
    """Splits the single-file page into its html and {asset file name: content}."""
    css = RESET + "\n".join(m.group(1) for m in STYLE.finditer(src))
    js = "\n".join(m.group(1) for m in SCRIPT.finditer(src))
    assets = {hashed("app.css", css): css, hashed("app.js", js): js}
    css_name, js_name = assets
    title = TITLE.search(src)
    links = LINKS.findall(src)
    body = SCRIPT.sub("", STYLE.sub("", src))
    body = META_CLAUDE.sub("", LINKS.sub("", TITLE.sub("", body))).strip()
    title_tag = title.group(0) if title else "<title>Grade Livre</title>"
    head = HEAD.format(description=DESCRIPTION, title=title_tag, links="\n".join(links), css=css_name, js=js_name)
    return head + body + "\n</body>\n</html>\n", assets


def remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def build(dist: Path) -> dict:
    """Validates the catalog, generates the data and writes the site to dist/."""
    # the temporary folder lives inside dist/: same file system for the moves, and in docker/compose.dev.yml
    # dist/ is a volume, which cannot be renamed and whose parent the app user cannot write to
    dist.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".build-", dir=dist))
    try:
        (tmp / "assets").mkdir()
        # the static pages first, so the single-page app below always owns / and /assets/
        if WEB.is_dir():
            shutil.copytree(WEB, tmp, dirs_exist_ok=True)
        build_data().main(tmp)
        html, assets = page(SITE.read_text(encoding="utf-8"))
        (tmp / "index.html").write_text(html, encoding="utf-8")
        for name, text in assets.items():
            (tmp / "assets" / name).write_text(text, encoding="utf-8")
        data = json.loads((tmp / "data.json").read_text(encoding="utf-8"))
        names = sorted(p.name for p in tmp.iterdir())
        manifest = dist / MANIFEST
        previous = manifest.read_text(encoding="utf-8").split() if manifest.is_file() else []
        for name in {*previous, *names} - {MANIFEST, tmp.name, ".", ".."}:
            if "/" not in name:
                remove(dist / name)
        for name in names:
            (tmp / name).rename(dist / name)
        manifest.write_text("\n".join(names) + "\n", encoding="utf-8")
        return {"resources": len(data["resources"]), "trails": len(data["trails"]), "decks": len(data["decks"])}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def build_if_stale(dist: Path) -> bool:
    """Rebuilds when a source changed after the last build. Used by the development server."""
    index = dist / "index.html"
    if index.exists() and index.stat().st_mtime >= newest(SOURCES):
        return False
    build(dist)
    return True
