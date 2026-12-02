# How to contribute

English · [Português](CONTRIBUTING.pt-BR.md)

## Suggest a resource

Open an issue with the **Indicar material** (suggest a resource) form. A catalog maintainer checks it and creates the file.

A resource gets in when:

1. it is free and was published by the author or institution itself;
2. it is a complete course, or clearly in progress, and not a single video;
3. it has an identifiable source (a professor, institution or author with a track record);
4. it is easy to watch or read: clear audio, readable board.

## Adjust a trail

Open an issue with the **Ajustar ou propor trilha** (adjust or propose a trail) form, or send a pull request that edits the file in `trails/`.

## Propose review cards

Open an issue with the **Propor cards de revisão** (propose review cards) form, or edit the deck in `decks/`. Each card has a short question and answer, written in your own words and checked. Do not copy passages from lectures or books.

## Send a pull request directly

1. Create a file at `catalog/<group>/<id>.yaml`. The `id` is the file name, in lowercase, with hyphens.
2. Fill in the fields defined in `schema/resource.schema.json`. The required ones are `id`, `name`, `type` and `verified`.
3. Run `uv run task validate` (or `python scripts/validate.py` with `pyyaml` and `jsonschema` installed).
4. Open the pull request. CI validates the catalog and runs the tests.

Example:

```yaml
id: ufmg-matematica-discreta
name: Matemática Discreta
type: curso/playlist
institution: UFMG
area: Matemática
subject: Matemática discreta
level: graduação
url: https://www.youtube.com/playlist?list=...
youtube_playlist: ...
verified: true
note: Disciplina completa do segundo semestre de 2024.
added: 2026-12-02
```

## What does not go into the repository

- Video files, book PDFs or any copy of third-party resources.
- Titles, descriptions and thumbnails taken from the YouTube API. The API rules limit how long this data can be stored, so the site fetches it when it generates the pages. Only the link, the id and the data written by curation stay here.
- Personal data of learners.
- Keys, tokens and passwords. See [SECURITY.md](SECURITY.md).

## Takedown

Authors and institutions can ask for an item to be taken down through the **Reportar problema** (report a problem) form.
