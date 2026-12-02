# Development

English · [Português](pt-BR/development.md)

Needs [uv](https://docs.astral.sh/uv/). uv installs the right Python (3.14) by itself.

```bash
uv sync
uv run task dev        # http://127.0.0.1:8000, rebuilds the site when the interface or the catalog changes
uv run task            # lists the tasks
```

Or with Docker only: `docker compose -f docker/compose.dev.yml up --build`, also at http://localhost:8000.

## Tasks

| Task | What it does |
| --- | --- |
| `task dev` | the site with automatic rebuild |
| `task build` | validates and writes the site to `dist/`, with the static pages of `web/dist/` if they were built |
| `task web` | builds the static pages (`web/`, Astro; needs Node 22 and npm) and adds them to `dist/` |
| `task check` | ruff, ty, bandit, catalog validation and pytest: what CI runs |
| `task validate` | only the catalog, the trails and the decks |
| `task audit` | known vulnerabilities in the dependencies |
| `task anki` | one `.apkg` per deck in `build/anki/` |
| `task obsidian` | the Obsidian vault in `build/obsidian/` |
| `task links` | catalog links that no longer open; `--write` marks the ones that open as checked |
| `task youtube` | maps the channels and checks the playlists (needs the key) |

Run `uv run task check` before opening a pull request.

## YouTube

The scripts use the YouTube Data API v3. Create a key in Google Cloud, restricted to that API, and put it in `.env`:

```bash
uv run --env-file .env task youtube
uv run --env-file .env python scripts/check_captions.py
```

The quota is 10,000 units per day. Listing a channel or playlist costs 1; a search costs 100; captions cost 50 per
video, so `check_captions.py` skips what was checked in the last 30 days. When the quota runs out, the scripts stop
and keep what they already did.

What the API returns stays in `build/youtube/`, outside git: the API terms do not allow storing titles and counts
for more than 30 days. The catalog keeps only what curation wrote.

## Change the interface

The whole interface is in `site/index.html`, with the CSS and the JavaScript inside it. This lets the same page work
as an artifact and as a site. The build splits the two into `dist/assets/` to serve them without inline script.

To check: `uv run task dev`, open the screens on a phone and on a computer, in the light and dark themes.
[design.md](design.md) has the rules for color, type and text.

## Static pages (web/)

`web/` is an Astro project that generates one page per trail (`/trails/<id>/`), subject (`/subjects/<slug>/`) and
resource (`/resources/<id>/`), the `/trails/` and `/subjects/` indexes, `sitemap.xml` and `robots.txt`. It reads
`dist/data.json`, so the Python build runs first; `uv run task web` does the whole sequence:

```bash
uv run task web                         # site, then npm ci + astro build in web/, then the site again with the pages
uv run task dev                         # serves them at /trails/…, /subjects/…, /resources/… next to the app at /
SITE_URL=https://example.org uv run task web   # another domain in canonical URLs, Open Graph and the sitemap
```

Inside `web/`, `npm run build` alone also works once `dist/data.json` exists (`DATA_JSON` points to another file).
Before each build, `scripts/sync-css.mjs` copies the `<style>` block and the font links of `site/index.html` into
`src/generated/`, so a change to the app's CSS reaches the pages on the next build. The pages reuse the app's
classes; the few lines they need beyond that are in `src/styles/pages.css`. No `<script>` and no `<style>` in the
output: the strict CSP would block them, and `tests/test_web.py` checks it whenever `web/dist/` exists.

Versions are pinned exactly in `web/package.json` and `web/package-lock.json`.

## Rename the project

```bash
python scripts/rename.py grade-livre "Grade Livre"
uv lock && uv run task check
```

Changes the name in the site, the compose files, the pyproject and the docs. The catalog YAML files stay as they are.
