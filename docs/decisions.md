# Decisions

English · [Português](pt-BR/decisions.md)

## 2026-12-12

- **Launch without accounts or AI:** the first public version runs with no keys. Each feature turns on by its keys in
  `.env` (sign-in providers, `OPENROUTER_API_KEY`, `DONATE_*`), and `/api/me` tells the page what is on. With no
  sign-in provider, progress stays in the browser (`localStorage`), with download and upload in "Seus dados"; this
  replaces "nothing is kept without an account" for that case only. Once sign-in is on, the rule of 2026-12-02
  holds again, and what the browser kept joins the account on the first sign-in.
- **Domain:** gradelivre.dev, set as `PUBLIC_URL` in `.env`; nothing in the code names it.
- **Donations:** Pix, Patreon and PicPay, each shown only when its `DONATE_*` variable is set; payment happens
  outside the site.
- **Licenses:** MIT for the code and CC BY 4.0 for the catalog, the trails and the decks, held by @oornnery. One
  file only: `LICENSE` is the MIT text, and the README states the data license with a link to its terms. The lists
  the trail sequences follow stay credited in each trail's `sources` and on the "Fontes" page. The indexed
  resources are covered by neither license.
- **Contact:** an e-mail address set as `CONTACT_EMAIL` in `.env`, shown on the privacy page and in the footer;
  nothing in the code names it.

## 2026-12-02

- **Accounts:** progress is saved only with an account, through Google or GitHub; without one, nothing is kept, not
  even in the browser. Google and GitHub lead to the same progress once linked from "Conta"; a Gmail address joins
  the account with that e-mail on its own, other e-mails never do (an old or recycled address must not open someone
  else's account). The state is one JSON per account with a version number; a save from a device that missed a newer
  one is refused (409), and the browser joins both copies and saves again, so neither device loses work. SQLite on a Docker volume. The AI stays open without an account, with a larger daily
  limit per account. The claude.ai preview keeps progress in the browser, since it has no server.
- **Look:** shadcn/ui style (zinc neutrals, Geist, 1px borders), approved from a mock of the home page. Green
  stays only for brand and progress. It replaces the green Atkinson theme, which read as generic.
- **Name:** Grade Livre. "Grade" is the curriculum grid (grade curricular); the name says what the site is: an open,
  free university curriculum. The project was called Trilha Aberta before.
- **Stack:** Astro generates one static page per subject, trail and course from the YAML files. FastAPI keeps only
  what needs a server: Google/GitHub login, progress, likes, payment and, later, the AI agent. SQLite at first.
  Everything in one container on the VPS, as today.
- **First Astro step:** static, indexable pages next to the single page, in `web/`: one per trail, subject and
  resource, the `/trails/` and `/subjects/` indexes, `sitemap.xml` and `robots.txt`. Astro reads the `data.json`
  that `scripts/build_data.py` writes, so the YAML is parsed and validated only in Python, and it reuses the CSS of
  `site/index.html`, so both look the same. The single page keeps the interactive features (search, map, progress,
  review, likes, suggestions) until each view moves over; the static pages link to it ("Abrir no app").
- **Priority:** after the name and the repository come the indexable pages (one URL per subject, trail and course,
  sitemap, title and description per page). Login and saved progress come next.
- **Ads:** only once there is search traffic. One discreet block per catalog page, never in review or near the
  video, with a cookie notice (LGPD).
- **Support:** free donations from launch (Pix, GitHub Sponsors or Apoia.se). With login, a supporter plan of
  R$ 5/month or R$ 50/year, which removes the ads.
- **Estudo+ plan:** R$ 20/month or R$ 200/year, with an AI assistant on the Claude API: questions about the lesson
  and the trail (Haiku 5.5), web research with cited sources and generation of cards, mind maps and study guides per
  video (Sonnet 5.5, batch for shared generation), occasional deep research (Opus 5.5). Quotas per month; target AI
  cost ≤ US$ 1.50 per subscriber. Cards and maps generated for a video are shared with everyone after curation review.
  No ads, priority on suggestions. The model never receives YouTube transcripts scraped from pages: sources are
  partner channels (OAuth on their own captions), open course material (not "NC" licenses for paid features) and
  the student's own notes and PDFs, NotebookLM-style.
- **YouTube Data API stays on the free quota:** 10,000 units/day; the whole catalog costs ~1,000 units to map and
  the same to refresh weekly. A quota increase, if ever needed, is a free audit request.
- **Code language:** folders, files, YAML keys, ids, routes, variables and comments in English. Everything shown to
  people on the site stays in Portuguese.
- **Repository language:** docs are in English too, not only code. English is the default; `README.pt-BR.md` and
  `docs/pt-BR/` mirror it in Portuguese and change in the same commit.
- **Trail sources:** OSSU and Universidade Livre (MIT), coding-interview-university (CC BY-SA 4.0),
  free-programming-books (CC BY 4.0), Exercism (MIT) and the official documentation of each language. roadmap.sh was
  left out: its license forbids reusing the content outside personal use.
- **Social media profiles:** they go into the catalog's `social` group. Each suggested video becomes a resource linked
  to the profile (`via`); the catalog does not try to copy the profiles.
- **Home page:** a carousel of small cards with curation's picks (`featured`), followed by "Mais curtidos" (most liked) and "Mais acessados" (most opened: distinct people who opened the link), as plain lists
  that only show up when they have data. Featured tabs were tested and removed.
- **Names:** "Disciplinas" instead of "Matérias" (both mean subjects). Menu: Trilhas, Disciplinas, Explorar, Mapa,
  Mais (Livros, Repositórios, Plataformas, Perfis, Minhas trilhas, Revisar cards) and Indicar.
- **Search and filters:** Trilhas, Disciplinas, Livros, Repositórios, Plataformas, Perfis and the Explore page have
  the same block: a search field and a "Filtros" (filters) button that opens topic, area, language and sorting
  (relevance, most liked, most opened, most recent by the `added` field, A to Z). Filters start closed; the number on
  the button says how many are active. Tabs and rows of filter chips were tested and removed.
- **Subject names:** short and direct ("Python", "Redes", "Algoritmos", "Estatística").
- **Pirated books:** sites and repositories that distribute copies of paid books (WeLib, Libgen, Z-Library, Anna's
  Archive, BibliotecaDev) do not get in, even when suggested.
- **Per-video progress:** each video of a playlist is a lesson with its own "vista" (watched) mark, and trail progress
  grows by lesson, weighted by duration; a card can wait for its lesson (`video`). Titles and durations come from the
  API and live only in generated files (`build/youtube/videos.json`, `dist/videos.json`) under the 30-day rule; the
  catalog keeps only curation's `skip` list. The video is embedded (privacy-enhanced player, IFrame API to mark it
  watched at the end) only on the served site; the artifact blocks iframes, so there it opens on YouTube.
- **Design tokens:** `design/tokens.json` holds colors, fonts, radius and control heights; a test keeps
  `site/index.html` in sync.
- **Legal pages:** "Privacidade" (`#privacy`) and "Termos de uso" (`#terms`) in the single page, linked from the
  footer, the "Mais" page and the static pages' footer. They describe only what the site does today: no account,
  progress in the browser's localStorage, no cookies, analytics or ads, the third parties the browser reaches (Google
  Fonts, cdnjs on the map, YouTube's privacy-enhanced player) and what an AI question sends. They change before login,
  ads or plans exist. Not a legal opinion: reviewed by a lawyer before charging.
- **Deploy without CI:** while GitHub Actions has no credits, the VPS builds the image itself
  (`docker compose -f docker/compose.yml up -d --build`) with the lessons it mapped (`task videos`), behind Caddy, and
  cron refreshes them on the 1st and the 15th to stay inside the 30 days of the API terms. `build/youtube/` is the
  only part of `build/` the Docker build sees. `.github/workflows/refresh.yml` does the same in CI when there are
  credits, keeping the data in the Actions cache, never in git.
