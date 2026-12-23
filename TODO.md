# TODO

What was left for later. The RFxx codes number the requirements the project started from; decisions are in
[docs/decisions.md](docs/decisions.md).

## Next version: indexable pages (Astro + FastAPI)

- [x] First step (`web/`, Astro): one static page per resource (RF04), trail and subject, `/trails/` and
  `/subjects/` indexes, title, description, canonical and Open Graph per page, `sitemap.xml` and `robots.txt` (RF24),
  built from `dist/data.json` and served next to the single page
- [x] Upgrade Astro to 7.4.14 (every 5.x release had open advisories); CI runs `npm audit` on `web/`
- [x] Long cache for `/_astro/` in `app/main.py` (the file names carry a hash), as `/assets/` already has
- [x] Link the single page to the static pages (trail, subject, resource), so crawlers also reach them from `/`
- [ ] The curriculum grid (`trailGrid`) on the static trail page; today it has the strip and the steps
- [ ] Institution, professor and area pages (RF09)
- [ ] Share image and structured course data per page (RF24)
- [x] Search tolerant of accents and typos (RF02): hand-written, against an index of the catalog's words, in explore
  and the list pages ([architecture](docs/architecture.md))
- [ ] Filter by institution and duration (RF03); today there are area, topic, level, translation and group
- [x] Official YouTube player on the course page, with the list of lectures in playlist order (RF05, RF06): the
  privacy-enhanced player on the served site; in the artifact each lesson opens on YouTube
- [x] The lesson list on the static resource pages (`web/`), read from `dist/videos.json`; each lesson opens the
  app's lesson page
- [ ] Move the single page's views to Astro one by one (home, explore with search and filters, map, review, my trails,
  suggestion form), then retire `site/index.html` and make the hash routes redirect to the real URLs
- [ ] Suggest and report button opening the GitHub issue form (RF16, RF20); today it generates text to copy
- [x] Warn when the suggested URL is already in the catalog (RF18): the form says the link is already in the catalog

## Account and progress

- [x] Run without sign-in or AI keys: no keys in `.env` means progress stays in the browser ("Seus dados", with
  download and upload) and the assistant is hidden; `/api/me` says what is on (`providers`, `ai`)
- [x] FastAPI with Google and GitHub login, linked from "Conta"; a Gmail joins the account with its e-mail (RF10)
- [x] Progress, lists, saved trails and reviews on the server (RF11–RF13, RF15): one JSON per account, with versions
- [x] Mark lectures as watched one by one (RF11): `S.watched`, in the browser; trail progress weighted by duration
- [x] Import progress from the browser on first login (joined with the account, removed only once saved)
- [ ] Public like counts on the server; today each account keeps its own likes, and only the artifact counts everyone
- [x] Export data and delete the account from the profile itself (RF23, LGPD art. 18): "Conta" page

## Privacy, accessibility and security

Not a legal opinion.

- [x] Privacy policy (LGPD, Lei 13.709/2018, the Brazilian data protection law): `#privacy` in the single page, with
  what stays in the browser, no cookies or analytics, the third parties, the AI questions, legal basis, the art. 18
  rights and how to exercise them
- [x] Terms of use: `#terms`, free service that only indexes, rights belong to the authors, takedown through
  "Reportar problema", no warranty for third-party content or AI answers, acceptable use, Brazilian law
- [ ] Takedown channel for anyone who holds rights over a resource (Lei 9.610/1998, the Brazilian Copyright Act):
  "Reportar problema" exists; a response deadline is still to be set and stated in `#terms`
- [x] The privacy policy cites Google's and the YouTube Terms of Service, because the site uses the YouTube Data API
  and the YouTube player (required by the API terms)
- [x] Repository licenses: MIT for the code (`LICENSE`), CC BY 4.0 for the data (stated in the README, one license
  file only); attribution to the lists used (free-programming-books CC BY 4.0, coding-interview-university
  CC BY-SA 4.0) in each trail's `sources` and on the "Fontes" (Sources) page
- [ ] Accessibility: the Lei Brasileira de Inclusão (Brazilian Inclusion Law, Lei 13.146/2015, art. 63) requires accessible sites; audit against
  WCAG 2.1 AA (contrast, keyboard, screen reader)
- [ ] Trademarks: names and logos of universities and companies only as references, without suggesting a partnership
- [x] HttpOnly, Secure, SameSite session cookie; the cookie banner is only needed for non-essential cookies
- [x] On GitHub: secret scanning with push protection, Dependabot alerts and security updates, and private
  vulnerability reporting, which `SECURITY.md` points to
- [x] Protection for `main` on GitHub: only by pull request, with `lint` and `test` passing
- [ ] Drop the `css-what` and `css-select` overrides in `web/package.json` once `svgo` asks for `css-what` 8.x and
  `css-select` 7.x (`svgo` 4.1.0 still asks for 7.x and 6.x, with open advisories in `css-what` and `domutils`)
- [x] Pin the Actions by SHA (Dependabot keeps them current)

## Pending steps in the trails

Steps the trail needs and for which there is no resource in the catalog yet (30). On the site they show as a dashed
amber box, with the "Indicar material" (Suggest a resource) button. Found a good resource: create the YAML in `catalog/` and replace
`pending:` with `resource:` in the trail.

The current list: `uv run task validate` (prints every pending step with its trail).

## Catalog

- [ ] Review the 5 resources still marked "não verificado" (unverified). Four do not open from a cloud session:
  flaws.cloud (HTTP only), eaulas.usp.br and ccsl.ime.usp.br (connection refused; check from a network in Brazil) and
  the Grace Hopper lecture at nsa.gov (403). The Sérgio Mergen channel exists but has only parts of two courses and
  does not mention UFSM. @teachergiuliasartori was confirmed on 2026-12-03 from screenshots of the app
- [x] Empty the curation queue (`mapped.json`): the 3,179 playlists queued on 2026-12-02 were decided (1,377 entered the
  catalog, the rest are in `curation/rejected-playlists.yaml`) and `dist/mapped.json` had no items on 2026-12-02. New
  playlists from the channels show up there again after `scripts/map_youtube.py`
- [ ] `build/pending-links.txt`: find the right handles of 5 channels (@TVUFPB, @AGEADUFMS, @UTFPRCuritiba1909,
  @CanalCeadIfes, @comunicacaoifmg) and the official CS162 (Berkeley) page
- [ ] Check the free-programming-books resource still unverified (`ime-usp-introducao-computacao-com-java`)
- [x] Check the @localhostvicky profile: topic, language and whether it points to free resources
- [ ] Malmons Lab (malware analysis labs in game form; 4 of 10 free): find the official address
  and confirm what is free before cataloging
- [x] VoIP, SIP, Asterisk and telecom channels in Portuguese; a "VoIP e telecom" module in the networking trail
- [ ] Confirm the free tier of OffSec Proving Grounds Play and Cybrary
- [x] Documentaries and talks (`catalog/documentaries/`, page `#docs`): the CultRepo films (Python, C++, Java, Node.js,
  React, Vue, Angular, Vite, Kubernetes and more), The Internet's Own Boy and DEF CON: The Documentary, and three talks
- [ ] Documentaries left out because they are only on paid streaming: Citizenfour, Zero Days, Cyberbunker, Deep Web
  (2015) and We Are Legion. Add one if its makers release a free official copy
- [ ] Confirm the Grace Hopper lecture page at nsa.gov (403 from a cloud session) and the YouTube copy NSA posted
- [ ] More talks: official uploads of classic conference talks (Strange Loop, PyCon, Python Brasil, BSides)
- [ ] Find the current address of the book "Kali Linux Revealed"
- [ ] Review the 258 cards (they are drafts) and create decks for the trails that have none
- [ ] Weekly CI job: resync playlists and flag removed or private videos (RF21)
- [ ] Rerun `uv run --env-file .env task videos` at least every 30 days (API terms)
- [ ] Curate `skip` for the trail playlists: intros, trailers, duplicates and off-topic videos
  (e.g. the "Seja APOIADOR" promo in Curso em Vídeo playlists). Mapped on 2026-12-02: 18,290 videos in 509 of 511
  playlists (~14,900 h); `devaria-kotlin-2021` and `curso-python-para-pentesters` no longer exist on YouTube
- [ ] Write per-lesson cards (`video` on each card), starting with the trail decks
- [ ] Partnerships with channels for captions and lesson lists, where the playlist order or the automatic captions are
  not good enough
- [x] Weekly CI job: check for broken links (`.github/workflows/links.yml`)

## V1

- [ ] User-created trails, publish and unpublish (RF25); copy a trail with credit (RF26)
- [x] Prerequisite map per trail (RF27): "No mapa" on the trail page (subjects before and after) and `#map-<trail>`
- [x] Map in two tabs: "Grade" (study-order chains per area, with progress and next subject) and "Rede" (network
  grouped by area, with arrows and names by zoom); "Tudo do catálogo" left the network, it only drew noise
- [ ] Study order for the subjects with none yet (89 of 137 show under "ainda sem ordem" on the map;
  `scripts/subjects.py`)
- [ ] Rating from 1 to 5 and a short review (RF28)
- [ ] User confirms or corrects the translation status (RF29)
- [ ] Notes per lecture with video timestamp (RF30)
- [ ] Weekly goal and email reminder (RF31)
- [ ] Optional public profile (RF32)
- [ ] Import a trail from a Markdown file in a public repository (RF33)
- [ ] Read-only public API and JSON export (RF34)

## AI assistant

- [x] Chat with tools in FastAPI (OpenRouter, DeepSeek): catalog search, open trail, open resource with its lessons;
  the same tools in the artifact through `sample`
- [ ] The user's progress as a tool (sent by the browser, only on request); Haiku 5.5 for questions, Sonnet 5.5 for research and generation, Opus 5.5 only for deep research
- [ ] Web search and fetch with cited sources; pirate domains blocked; fetched text is data, never instructions
- [x] Generated on the lesson page: notes, summary, mind map (drawn as a tree), exercises, glossary; pronunciation with YouGlish links on English courses
- [x] The same for a trail (skills map, checklist, weekly plan)
- [x] Any deck, "Meus cards" included, downloads as a text file Anki imports as is
- [x] The same for a course page (course outline, weekly plan with the lessons)
- [x] Cards generated per lesson, checked by the person and kept in "Meus cards" in the browser
- [ ] Per-video generation shared with everyone after curation review
- [ ] Notebook: the student's own notes and PDFs as sources, private to them
- [ ] Caption sources: partner channels authorizing their own captions (OAuth) and open course material; never
  scraped YouTube transcripts
