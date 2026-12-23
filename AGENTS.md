# AGENTS.md

Notes for coding agents in this repository. People: start with [README.md](README.md).

## The project

Open catalog of free university lectures, repositories, platforms and books, organized by subject and into trails,
with spaced-repetition cards. The catalog is versioned YAML; the site is a static page generated from it (`dist/`)
and served by a FastAPI app that adds the security headers, the AI assistant and accounts (Google/GitHub sign-in,
SQLite). Sign-in, the assistant and the donation channels each turn on by their keys in `.env`; with no sign-in
configured, progress stays in the browser (`localStorage`); with sign-in on, it is saved only in an account.

## Commands

```bash
uv sync                    # dependencies
uv run task dev            # http://127.0.0.1:8000, rebuilds the site when the interface or the catalog changes
uv run task check          # ruff, ty, bandit, catalog validation and pytest: what CI runs
uv run task build          # only generates dist/
uv run task web            # the static pages (web/, Astro; needs Node 22) and dist/ with them
```

Run `uv run task check` before saying a change is done. CI runs `uv run task web`, `npm audit` on `web/` and the same
check, plus `pip-audit` and the image build; a weekly job checks links and the `tags` workflow tags every version on
`main`.

## Where things are

| Path                                                    | What                                                                                                                                                               |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `catalog/<group>/*.yaml`                                | one resource per file; fields in `schema/resource.schema.json`                                                                                                     |
| `trails/*.yaml`                                         | trails with modules and steps in order                                                                                                                             |
| `decks/*.yaml`                                          | review decks, linked to subjects                                                                                                                                   |
| `schema/`                                               | the JSON schemas; `scripts/validate.py` applies them and checks for duplicate ids and links                                                                        |
| `scripts/subjects.py`                                   | the standardized subjects (regex) and the sequence between them                                                                                                    |
| `scripts/build_data.py`                                 | `dist/data.json` (catalog), `dist/mapped.json` (YouTube queue) and `dist/videos.json` (lessons)                                                                    |
| `scripts/map_youtube.py`, `map_videos.py`, `check_*.py` | YouTube Data API; output in `build/youtube/`, outside git                                                                                                          |
| `scripts/export_anki.py`, `export_obsidian.py`          | exports to `build/`                                                                                                                                                |
| `site/index.html`                                       | the whole interface (HTML, CSS and JS in one file); also published as an artifact                                                                                  |
| `web/`                                                  | Astro: static pages per trail, subject and resource, sitemap; reads `dist/data.json`, reuses the app's CSS; `public/` holds the image shown with links to the site |
| `app/build.py`                                          | splits the CSS and JS of `site/index.html` into `dist/assets/` for the strict CSP; copies `web/dist/` in                                                           |
| `app/main.py`                                           | `create_app`: files from `dist/`, CSP and headers, `/healthz`                                                                                                      |
| `app/ai.py`, `app/accounts.py`                          | the AI assistant (OpenRouter); sign-in, sessions and the saved state (SQLite in `DATA_DIR`)                                                                        |
| `design/tokens.json`                                    | design tokens: colors, fonts, radius, control heights (`tests/test_tokens.py`)                                                                                     |
| `docker/`, `.github/`                                   | Dockerfile (dev/prod targets), compose; CI that publishes the image to GHCR                                                                                        |
| `docs/`                                                 | architecture, catalog, development, design, security, decisions; `docs/pt-BR/` mirrors them                                                                        |
| `TODO.md`                                               | what was left for later                                                                                                                                            |
| `LICENSE`                                               | MIT, for the code; the catalog, trails and decks are CC BY 4.0, stated in the README                                                                               |

## Rules

- **Everything in the repository is in English.** Folders, file names, code, ids, routes, YAML keys, variables,
  functions, comments, commit messages and docs are in English. Only text shown to people on the site stays in
  Portuguese: UI strings, catalog display values (names, notes, subjects) and issue form text.
- **Less code.** Reuse what exists, prefer the standard library, no speculative options or layers.
- **We only index.** Never download or copy videos, books or pages into the repository; each item points to its source.
- **YouTube API data** (titles, counts) stays only in `build/` and in the generated files: the terms limit storage to
  30 days. The catalog keeps only what curation wrote.
- **Secrets.** No keys in the code, the catalog, the browser or the chat. `YOUTUBE_API_KEY` comes from the environment.
  A test fails if something that looks like a key shows up in the catalog.
- **Strict CSP.** No inline script or style in the served HTML: the build extracts the blocks from `site/index.html`.
  New external origins go into the CSP in `app/main.py` only with a reason.
- **Curation.** `note` shows on the site; `curation_note` is internal. Duplicates of the same subject become
  alternatives; of the same topic, complements. Short, direct text, no stock phrases; rules in `docs/design.md`.
- **Docs:** if behavior, layout or a decision changed, update the doc in `docs/` and `TODO.md`. They cover the project
  itself (catalog, code, design); the hosting details of one deployment and business planning stay out of the repository.
- **Tests:** new logic (a branch, a parser, security) gets a focused test.

## Design

- The look follows shadcn/ui: zinc neutrals, 1px borders, 8–10px radius, Geist and Geist Mono, near-black primary.
  Color only carries meaning: green = brand and progress, amber = pending, rose = likes.
- **Tokens:** `design/tokens.json` is the reference for colors (light and dark), area colors, shadows, fonts, radius and
  control heights. The `:root` blocks in `site/index.html` must use the same values; `tests/test_tokens.py` fails
  otherwise. Change both together. `web/` takes the CSS from `site/index.html`, so it follows.
- Reuse the existing classes (`.btn`, `.chip`, `.tag`, `.card`, `.trow`, `.strip`, `.item`, `.finder`…) before adding
  CSS. New colors become tokens first.
- UI text in Portuguese: short, direct, no slogans; rules in `docs/design.md`.

## Docs

- English is the default; `README.pt-BR.md`, `CONTRIBUTING.pt-BR.md`, `SECURITY.pt-BR.md` and `docs/pt-BR/` mirror it.
  When you change an English doc, change its Portuguese mirror in the same commit.
- Each doc starts with the language switch line under the title.

## Artifacts

The interface is also published as a claude.ai artifact for previews (`site/index.html` with `dist/data.json`,
`dist/mapped.json` and, when present, `dist/videos.json` as files). It declares the `db` capability (collections
`likes` and `opens`: everyone reads, each person writes only their own document), `user`, `downloads` and `sample`
(questions about a lesson; the AI sees the lesson title, the course and the notes, never the video). The app
detects the artifact through `window.claude` and falls back to links where iframes or downloads are blocked. There
is no server there, so progress stays in `localStorage` and the account link is hidden.

## Versioning and commits

- Semantic versions starting at `0.0.1`. A small commit bumps the patch (`0.0.1` → `0.0.2` … up to `0.0.100`); a
  feature or a large change bumps the minor and resets the patch (`0.1.0`); `1.0.0` is the public launch.
- Conventional commits (`feat:`, `fix:`, `docs:`, `test:`, `build:`, `ci:`, `chore:`, `refactor:`, `style:`, and
  `data:` for the catalog, trails and decks), in English, one topic each.
- Each commit bumps `version` in `pyproject.toml`, runs `uv lock` and gets an annotated tag `vX.Y.Z`
  (`git tag -a vX.Y.Z -m "<commit subject>"`). Push the branch and the tags together. Where tags can't be pushed
  (cloud sessions push only working branches), `.github/workflows/tags.yml` creates them once the commits reach `main`
  (or `bash scripts/tag_versions.sh && git push origin --tags` from any clone).
- Commit or push only when asked.
