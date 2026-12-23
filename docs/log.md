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
- Checked: `task web`, `task check`, `npm audit` and `actionlint` pass.
- Left: `image` and the new `refresh` only run for real with the release `v0.35.1`; `refresh` also needs the
  `YOUTUBE_API_KEY` secret. The protection of `main` comes after the merge.
