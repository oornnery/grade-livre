# Catalog

English · [Português](pt-BR/catalog.md)

Rules for what gets in, how each resource is described and how duplicates show up.

## What gets in

1. Free and published by the author or institution itself. Nothing pirated, nothing re-uploaded by third parties.
2. A complete course or one in progress, not a single video.
3. A known author: a professor, institution or channel with a track record.
4. Audio and image good enough to study with.

Platforms with a paid part get in with `cost: gratuito com parte paga`, and the note says what is paid.

## Groups

| Folder                | What it has                                                                          |
| --------------------- | ------------------------------------------------------------------------------------ |
| `br-universities`     | subjects and channels of Brazilian universities                                      |
| `independent-courses` | courses from independent professors and channels                                     |
| `international`       | foreign universities (MIT, Stanford, Harvard, IITs)                                  |
| `companies`           | free programs from companies (Google, Microsoft, Cisco, IBM)                         |
| `study-repos`         | GitHub repositories with resources or exercises                                      |
| `curricula`           | curricula and study guides (OSSU, Universidade Livre)                                |
| `practice`            | exercises, online judges, CTFs, simulators, games                                    |
| `books`               | open books, documentation and course platforms                                       |
| `social`              | social media profiles that give study tips                                           |
| `certifications`      | certifications with an exam that is free or cheap, with free official study material |
| `documentaries`       | documentaries and talks about languages, tools and hacker culture                    |

## Fields

The accepted fields are in `schema/resource.schema.json`. Keys are in English; the values shown on the site
(name, subject, note) stay in Portuguese. The ones that matter most:

| Field                          | Rule                                                                                                                                                                                              |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                           | the file name, lowercase with hyphens                                                                                                                                                             |
| `area`                         | one of the 13 fixed areas                                                                                                                                                                         |
| `subject`                      | the standardized subject from `scripts/subjects.py`; it is what groups alternatives                                                                                                               |
| `topic`                        | a wider grouping; it groups complements                                                                                                                                                           |
| `language`, `translation`      | the original language and what exists in Portuguese: dubbing, official captions, automatic captions                                                                                               |
| `translation_checked_at`       | date the captions were checked through the API; valid for 30 days                                                                                                                                 |
| `exam_cost`, `exam_checked_at` | for a certification: the exam price as shown on the site ("gratuito", "US$ 99") and the date it was checked on the official page; the site shows both, since prices and free-exam programs change |
| `verified`                     | `true` when someone confirmed that the link opens and is the right resource                                                                                                                       |
| `note`                         | shown on the site: what the resource covers, in one or two sentences                                                                                                                              |
| `curation_note`                | internal: open questions, where the suggestion came from, what is left to check                                                                                                                   |
| `added`                        | date it entered the catalog (YYYY-MM-DD); sorts "Mais recentes" (most recent). Older items do not have it                                                                                         |
| `featured`                     | curation's pick for the featured carousel on the home page                                                                                                                                        |
| `via`                          | ids of the profiles that suggested the resource; the profile lists its own tips                                                                                                                   |
| `skip`                         | YouTube video ids of the playlist that the lesson list hides: intros, trailers, duplicates, off-topic videos                                                                                      |

## Social media profiles

Profiles that give study tips (Instagram, YouTube, TikTok) go into `social/`, with `type: perfil no Instagram` and the
profile link. Instagram does not let anyone read a profile's posts without logging in, so the catalog does not try to
copy the profile: each video someone sends is watched, the resource it suggests enters the catalog with
`via: [<perfil>]`, and the profile page shows those tips. If the video does not show the link ("comente X que eu
mando", comment X and I will send it), the resource only gets in when the official address shows up.

## Documentaries and talks

Documentaries and talks go into `documentaries/`, with `type: documentário` or `type: palestra`, only when a free
copy comes from whoever made it: the producer's channel, the film's own release, the event's site, or the Internet
Archive with the license shown. Films that are only on paid streaming (Netflix, rentals) stay out, even when someone
uploaded them to YouTube. They get no `subject`: a documentary about Python is not another Python course, so it never
shows up as an alternative. `build_data.py` skips the automatic subject for this group.

## Duplicates

Duplicate resources are not deleted. Two courses of the same subject show up as alternatives to each other ("Outras
fontes", other sources); of the same topic area, as complements. This way, someone who does not get along with one
professor finds another.

## Trails and pending steps

A trail covers the whole course, not only what already exists in the catalog. When a step has no resource yet, it
goes in with `pending:` instead of `resource:`, the topic and a comment on what is being looked for:

```yaml
- pending: Interação humano-computador
  module: Software e dados
  comment: Falta uma disciplina de IHC completa, de preferência em português.
```

The site shows the step as pending in the grid, the strip and the list, with a button that opens the suggestion form
already filled in. When a resource turns up, it enters the catalog and the step changes `pending:` to `resource:`.

Each trail cites in `sources` where the sequence of topics comes from: open curricula (OSSU, MIT; Universidade Livre,
MIT; coding-interview-university, CC BY-SA 4.0), the free-programming-books list (CC BY 4.0) and the official
documentation of the language. roadmap.sh is not used: its license does not allow reusing the content outside
personal use. Lists without a license (cs-video-courses, awesome-courses) and the freeCodeCamp curriculum (all rights
reserved) are also left out as sources; the courses they point to can get in one by one, through the official link.

Trail names are short and direct: "Programação do zero", "Ciência da Computação". Trails that reproduce the
Universidade Livre curriculum end with "(UBL)".

## YouTube queue

`scripts/map_youtube.py` lists all playlists of the channels already in the catalog. Those that are not resources yet
show up on the site as "a revisar" (to review) and do not go into trails. To get into the catalog, someone opens the
playlist, checks the criteria above and writes the YAML. A reviewed playlist that does not get in goes into
`curation/rejected-playlists.yaml`, with only its id and the reason (`not_course`, `duplicate`, `low_reach`…), and
leaves the queue.

## Lessons

Each video of a playlist is a lesson on the site, in playlist order, with its own "vista" (watched) checkbox. Titles
and durations come from the API (`scripts/map_videos.py`) and never enter the catalog. Curation only writes which
videos to hide, in `skip`:

```yaml
youtube_playlist: PLxxxxxxxx
skip: [dQw4w9WgXcQ]   # channel trailer at the start of the playlist
```

A review card can point to the lesson it covers with `video` (the 11-character YouTube id). The card stays out of
review until that lesson is watched, then it is due the same day. Cards without `video` work as before.

```yaml
- id: list-comprehension
  video: dQw4w9WgXcQ
  front: O que faz [x * 2 for x in xs]?
  back: Cria uma lista nova com cada elemento de xs multiplicado por 2.
```

## Notes

The note describes the content; it does not praise it. No star counts (they get old), no "excelente" (excellent),
"muito usado" (widely used) or "referência" (a reference). If a piece of information comes from a source, the source
goes in `curation_note`.
