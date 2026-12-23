# Log

One entry per work session, newest first. Decisions are in [decisions.md](decisions.md), what is left in
[TODO.md](../TODO.md).

## 2026-12-23

- Did: `ci.yml` became `lint`, `test` and `image`; the image is published from the tag of a release, no longer on every
  push to `main`. Why: one version with notes per release, instead of a tag per commit.
- Did: `refresh` runs `image` on the last release instead of building `main`. Why: `latest` must not carry unreleased
  code.
- Did: `task check` covers the format of the Python and the Markdown; ten Python files and the tables of the docs were
  reformatted.
- Did: npm override for `css-select` 7. Why: `npm audit` failed on `domutils` 3.2.2, which `svgo` 4.1.0 brings in.
- Did: `main` only takes pull requests with `lint` and `test` passing, and `v0.35.1` is the first release with notes.
- Checked: `task web`, `task check`, `npm audit` and `actionlint` pass; `image` published `0.35.1` and `latest`.
- Left: the new `refresh` has not run yet; it needs the `YOUTUBE_API_KEY` secret, and the site has no lesson lists
  until then.
