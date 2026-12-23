# Development

English · [Português](pt-BR/development.md)

Needs [uv](https://docs.astral.sh/uv/). uv installs the right Python (3.15) by itself.

```bash
uv sync
uv run task dev        # http://127.0.0.1:8000, rebuilds the site when the interface or the catalog changes
uv run task            # lists the tasks
```

Or with Docker only: `docker compose -f docker/compose.dev.yml up --build`, also at <http://localhost:8000>.

## Tasks

| Task                                   | What it does                                                                                      |
| -------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `task dev`                             | the site with automatic rebuild                                                                   |
| `task build`                           | validates and writes the site to `dist/`, with the static pages of `web/dist/` if they were built |
| `task web`                             | builds the static pages (`web/`, Astro; needs Node 22 and npm) and adds them to `dist/`           |
| `task check`                           | ruff, rumdl, ty, bandit, catalog validation and pytest: what CI runs                              |
| `task lint` / `types` / `sec` / `test` | the single steps of `check`                                                                       |
| `task format`                          | formats the code and the Markdown, which `lint` only checks                                       |
| `task validate`                        | only the catalog, the trails and the decks                                                        |
| `task audit`                           | known vulnerabilities in the dependencies                                                         |
| `task anki`                            | one `.apkg` per deck in `build/anki/`                                                             |
| `task obsidian`                        | the Obsidian vault in `build/obsidian/`                                                           |
| `task links`                           | catalog links that no longer open; `--write` marks the ones that open as checked                  |
| `task youtube`                         | maps the channels and checks the playlists (needs the key)                                        |
| `task videos`                          | lists the videos of each catalog playlist: title, duration, embeddable (needs the key)            |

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
for more than 30 days. The catalog keeps only what curation wrote. `map_youtube.py` writes one file per channel,
`build/youtube/channels/<channel id>.json`; `check_playlists.py` writes `build/youtube/playlists.json`, marks a
missing playlist `verified: false` with a line in `curation_note` (removed when it comes back) and prints the
channel as a suggestion for resources without `institution`, never writing it. `scripts/build_data.py` leaves out,
with a warning, channel files, `playlists.json` and `videos.json` entries older than 30 days or without a date.

### Lessons (videos)

`task videos` (`scripts/map_videos.py`) lists every video of each catalog playlist into
`build/youtube/videos.json`: title, duration in seconds, whether it can be embedded, in playlist order, without
private and deleted videos. The playlists used in trails go first; `--trails-only` stops there, and resource ids as
arguments fetch only those:

```bash
uv run --env-file .env task videos                                   # whole catalog
uv run --env-file .env task videos --trails-only
uv run --env-file .env python scripts/map_videos.py --refresh curso-em-video-python-mundo-1
```

Each call costs 1 unit: `playlistItems` lists 50 videos per call and `videos.list` gives 50 durations per call, so
about 1 unit per 50 videos for the list plus 1 per 50 for the durations. The ~18,300 videos in 509 of the 511
playlists cost about 900 to 1,000 units; the ~10,400 of the trails, about 550. Entries fetched in the last 7 days are
kept unless `--refresh`, and entries older than 30 days are dropped. When the quota runs out the script saves what it has and
exits 0; the next run continues from there. It prints the units it spent.

`scripts/build_data.py` turns that file into `dist/videos.json` (without the ids in each resource's `skip`) and adds
`vn` and `vs` to each resource in `data.json`. Without the file the site works as before, with no lesson lists.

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
uv run --env-file .env task web         # with PUBLIC_URL from .env in canonical URLs, Open Graph and the sitemap
```

Inside `web/`, `npm run build` alone also works once `dist/data.json` exists (`DATA_JSON` points to another file).
Before each build, `scripts/sync-css.mjs` copies the `<style>` block and the font links of `site/index.html` into
`src/generated/`, so a change to the app's CSS reaches the pages on the next build. The pages reuse the app's
classes; the few lines they need beyond that are in `src/styles/pages.css`. No `<script>` and no `<style>` in the
output: the strict CSP would block them, and `tests/test_web.py` checks it whenever `web/dist/` exists.

Versions are pinned exactly in `web/package.json` and `web/package-lock.json`.

## The production image

`docker/Dockerfile` builds the `prod` image in three stages: `site` (Python: validates the catalog, writes the
single-page app and `dist/data.json`), `web` (Node: the Astro pages from that `data.json`) and `prod`, which copies
only `app/` and the merged `dist/` onto the Python base. The `test` workflow builds it on every pull request; the tag
of a release publishes it to GHCR; `docker/compose.yml` runs that image and builds nothing. The site's address is not in
the code: the static pages take it at build time from the repository variable `PUBLIC_URL`, and the app reads
`PUBLIC_URL` from `.env` at run time; `/healthz` answers 503 when the two differ. The YouTube data enters the build
only through `build/youtube/` (the refresh workflow keeps it in the Actions cache); without it the image has no
lesson lists and everything else works.

To try the image locally:

```bash
docker build -f docker/Dockerfile --target prod -t grade-livre:local .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL -p 127.0.0.1:8013:8000 grade-livre:local
```

## Versions and releases

Each release is the next patch (`0.35.1` → `0.35.2`), whatever its size. Its pull request bumps `version` in
`pyproject.toml` and runs `uv lock`. After the merge, the release creates the tag, with notes on what changed for who
uses the site:

```bash
gh release create v0.35.1 --target main --title v0.35.1 --notes "What changed"
```

The tag starts the `image` workflow, which publishes the image as `0.35.1` and `latest`; it stops if the tag is not the
version in `pyproject.toml` or its commit is not on `main`. A merge alone publishes nothing. On the 1st and the 15th,
the `refresh` workflow publishes the last release again, with new lessons.

Up to `v0.35.0` there is one tag per commit, without notes.
