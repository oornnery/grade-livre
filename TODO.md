# TODO

What was left for later. The RFxx codes are the requirements in the
[product document](https://claude.ai/artifact/RAL6qeLByB6NgDtJ3sBCeb); decisions are in [docs/decisions.md](docs/decisions.md).

## Name and repository

- [x] Choose the name: Grade Livre (was Trilha Aberta)
  - Domains on 2026-12-02: gradelivre and ementaaberta available in .com.br, .org.br, .com, .org and .dev;
    campusaberto.com.br and trilhaaberta.com.br already registered (the second since 2026-10-18)
- [x] Register the domain: gradelivre.dev (HTTPS only: .dev is on the HSTS preload list)
- [x] Create the GitHub repository (oornnery/grade-livre)

## Launch (day 0)

Without login or AI at first (progress in the browser; both turn on later by their keys in `.env`), without payments
or ads; donations only. In order:

- [ ] Put the DNS of gradelivre.dev on Cloudflare; the Tunnel points it to `http://localhost:8003`, with the WAF
  rate limiting rule ([deploy](docs/deploy.md))
- [ ] OAuth apps at Google and GitHub with the callback URLs, keys and `PUBLIC_URL` in `.env` ([deploy](docs/deploy.md#accounts))
- [ ] Daily backup of the `data` volume off the VPS, and one restore test
- [ ] Decide the minimum age (LGPD art. 14; 13, 16 or 18) and say it in the terms
- [ ] Say in `#privacy` where the server is (Brazil or abroad: LGPD art. 33)
- [ ] `.env` on the VPS: `ENVIRONMENT=production`, the OpenRouter key with a monthly spending limit set at OpenRouter,
  `AI_PER_MINUTE`, `AI_PER_DAY`, `AI_DAILY_CAP`, and `CLIENT_IP_HEADER=cf-connecting-ip` (without it, behind
  Cloudflare, the per-person limits can be dodged)
- [ ] `#privacy`: name Cloudflare among the services that receive the IP, if the site goes through it
- [ ] Map the lessons again (`task videos`) less than 30 days before going live
- [x] Repository licenses (MIT for the code in `LICENSE`, CC BY 4.0 for the data stated in the README), below
- [ ] Donations: set `DONATE_PIX` (a random key, not the CPF), `DONATE_PATREON` and `DONATE_PICPAY` in `.env`
- [ ] GitHub: secret scanning, Dependabot alerts and protection for `main`
- [ ] After going live: `/healthz`, the response headers (CSP, HSTS), a question to the assistant and the 429 when the
  limit runs out; then the sitemap in Google Search Console

## Next version: indexable pages (Astro + FastAPI)

- [x] First step (`web/`, Astro): one static page per resource (RF04), trail and subject, `/trails/` and
  `/subjects/` indexes, title, description, canonical and Open Graph per page, `sitemap.xml` and `robots.txt` (RF24),
  built from `dist/data.json` and served next to the single page
- [x] Upgrade Astro to 7.4.14 (every 5.x release had open advisories); CI runs `npm audit` on `web/`
- [x] Long cache for `/_astro/` in `app/main.py` (the file names carry a hash), as `/assets/` already has
- [x] YouTube data in the published image: `build/youtube/` is let into the build context; the VPS maps it itself
  (`task videos`, cron on the 1st and 15th) and `.github/workflows/refresh.yml` does it in CI with the key as a
  secret, keeping it in the Actions cache ([deploy](docs/deploy.md))
- [ ] Turn on `.github/workflows/refresh.yml` once Actions has credits: add the `YOUTUBE_API_KEY` secret and run it
  once by hand
- [x] Link the single page to the static pages (trail, subject, resource), so crawlers also reach them from `/`
- [ ] The curriculum grid (`trailGrid`) on the static trail page; today it has the strip and the steps
- [ ] Send the sitemap to Google Search Console once the domain is live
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
  download and upload) and the assistant is hidden; `/api/me` says what is on (`providers`, `ai`) ([deploy](docs/deploy.md#accounts))
- [x] FastAPI with Google and GitHub login, linked from "Conta"; a Gmail joins the account with its e-mail (RF10)
- [x] Progress, lists, saved trails and reviews on the server (RF11–RF13, RF15): one JSON per account, with versions
- [x] Mark lectures as watched one by one (RF11): `S.watched`, in the browser; trail progress weighted by duration
- [x] Import progress from the browser on first login (joined with the account, removed only once saved)
- [ ] Public like counts on the server; today each account keeps its own likes, and only the artifact counts everyone
- [x] Export data and delete the account from the profile itself (RF23, LGPD art. 18): "Conta" page

## Legal, privacy and security

A survey of what the law and the services' terms require, by phase. Not a legal opinion: review with a lawyer
before charging or adding ads.

### Before launch
- [x] A contact e-mail on the privacy page and in the footer, from `CONTACT_EMAIL` in `.env`
- [ ] The controller's name and, once selling, the CNPJ on the privacy page and in the footer; today they say
  "Mantido por @oornnery". registro.br requires a CPF or CNPJ for a .br domain
- [x] Privacy policy (LGPD, Lei 13.709/2018, the Brazilian data protection law): `#privacy` in the single page, with
  what stays in the browser, no cookies or analytics, the third parties, the AI questions, legal basis, the art. 18
  rights and how to exercise them
- [ ] In the privacy policy: data protection officer contact (art. 41) and how long the server's access logs are
  kept (`docker/compose.yml` rotates them at 3 × 10 MB)
- [ ] Keep `#privacy` true as the AI assistant changes (provider, what is sent, limits) and before login, ads or plans
- [x] Terms of use: `#terms`, free service that only indexes, rights belong to the authors, takedown through
  "Reportar problema", no warranty for third-party content or AI answers, acceptable use, Brazilian law
- [ ] Takedown channel for anyone who holds rights over a resource (Lei 9.610/1998, the Brazilian Copyright Act):
  "Reportar problema" exists; a response deadline is still to be set and stated in `#terms`
- [x] The privacy policy cites Google's and the YouTube Terms of Service, because the site uses the YouTube Data API
  and the YouTube player (required by the API terms)
- [ ] Cloudflare Web Analytics without cookies: no banner needed; `#privacy` says there are no analytics, so update it
  first
- [x] Repository licenses: MIT for the code (`LICENSE`), CC BY 4.0 for the data (stated in the README, one license
  file only); attribution to the lists used (free-programming-books CC BY 4.0, coding-interview-university
  CC BY-SA 4.0) in each trail's `sources` and on the "Fontes" (Sources) page
- [ ] Accessibility: the Lei Brasileira de Inclusão (Brazilian Inclusion Law, Lei 13.146/2015, art. 63) requires accessible sites; audit against
  WCAG 2.1 AA (contrast, keyboard, screen reader)
- [ ] Trademarks: names and logos of universities and companies only as references, without suggesting a partnership

### With login
- [x] Update the policy: email and name from Google or GitHub, progress, likes
- [ ] Minimum age and rule for minors (LGPD art. 14; decide 13, 16 or 18)
- [ ] Keep access logs for 6 months if the site belongs to a legal entity with economic purposes (Marco Civil
  da Internet, the Brazilian Internet Civil Framework, Lei 12.965/2014, art. 15); with restricted access
- [ ] Where the data lives: VPS in Brazil or abroad (international transfer, LGPD art. 33)
- [ ] Incident response plan: notify the ANPD and the data subjects within 3 business days when there is relevant
  risk (Resolução CD/ANPD 15/2024)
- [x] HttpOnly, Secure, SameSite session cookie; the cookie banner is only needed for non-essential cookies

### With payment (supporter plan)
- [ ] CNPJ (does MEI cover an internet service? check the activity code) and issuing invoices (nota fiscal)
- [ ] Código de Defesa do Consumidor (CDC, the Consumer Protection Code): 7-day right of withdrawal (art. 49), cancellation as easy as
  subscribing, clear price and renewal
- [ ] Decreto 7.962/2013 (e-commerce decree): name, CNPJ, address and contact visible on the site
- [ ] Card data only at the provider (Mercado Pago or Stripe), never on the server

### With ads
- [ ] Cookie consent banner before loading the ad script (LGPD)
- [ ] AdSense policies: enough original content per page, nothing near the player or the review
- [ ] Adjust the CSP only for the ad domain

### Ongoing security
- [ ] Enable secret scanning, Dependabot alerts and protection for `main` on GitHub
- [x] Pin the Actions by SHA (Dependabot keeps them current)
- [ ] Database backup (once there is one) outside the VPS, with a restore test

## Support and ads

- [x] Donations: Pix, Patreon and PicPay from `.env` (`DONATE_*`); page `#donate` ("Apoiar"), linked in the footer, the
  More menu and "Sobre" only when a channel is set; `#privacy` says payment happens outside the site
- [ ] Paid tiers for more AI and no ads (draft in [docs/plans.md](docs/plans.md)): R$ 5 without ads, R$ 15–20 with a
  larger AI budget and a choice of model; Mercado Pago or Stripe, with Pix
- [ ] AI budget per account, metered on the server from the cost OpenRouter returns (docs/plans.md, "How to meter")
- [ ] Admin panel: `ADMIN_EMAILS` / `ADMIN_GOOGLE_DOMAIN`, totals only, sessions and AI controls, runtime limits in a
  `settings` table, secrets only in `.env`, an audit log (docs/plans.md, "Admin panel")
- [x] Count free AI per account and per address together, so extra accounts on one connection share the limit
- [ ] Confirm in the YouTube Developer Policies the rules on ads next to YouTube content and on subscriptions
- [ ] Ads only once there is search traffic: one block per catalog page, cookie notice, CSP adjusted only for that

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
- [ ] Rerun `uv run --env-file .env task videos` at least every 30 days before publishing (API terms)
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

## Estudo+ plan (R$ 20/month): AI assistant (V2)

Order: per-video lessons and progress (free) → login and synced progress → payment and supporter plan → Estudo+ →
web research and deep research.

- [x] Chat with tools in FastAPI (OpenRouter, DeepSeek): catalog search, open trail, open resource with its lessons;
  the same tools in the artifact through `sample`
- [ ] The user's progress as a tool (sent by the browser, only on request); Haiku 5.5 for questions, Sonnet 5.5 for research and generation, Opus 5.5 only for deep research
- [ ] Web search and fetch with cited sources; pirate domains blocked; fetched text is data, never instructions
- [x] Generated on the lesson page: notes, summary, mind map (drawn as a tree), exercises, glossary; pronunciation with YouGlish links on English courses
- [x] The same for a trail (skills map, checklist, weekly plan)
- [x] Any deck, "Meus cards" included, downloads as a text file Anki imports as is
- [x] The same for a course page (course outline, weekly plan with the lessons)
- [x] Cards generated per lesson, checked by the person and kept in "Meus cards" in the browser
- [ ] Per-video generation shared with everyone after curation review; generated in batch (50% off)
- [ ] Notebook: the student's own notes and PDFs as sources, private to them
- [ ] Caption sources: partner channels authorizing their own captions (OAuth); open course material (no "NC" in paid
  features); never scraped YouTube transcripts
- [ ] Quotas per plan (≈30 web research/month, ≈40 video generations/month), per-minute limits, daily spending cap
- [ ] Priority queue for Estudo+ suggestions and trail requests
- [ ] Privacy policy: text sent to an AI provider; CDC art. 49 seven-day withdrawal for subscriptions

## To decide

- [ ] For-profit or non-profit project (association, company or mixed)
- [ ] Minimum age to create an account: 16 or 18
- [ ] Hosting, to review at the computer: only Cloudflare Workers (static assets, D1, a Durable Object for the AI
  limits, US$ 5 a month with AI and accounts) instead of the container behind the Tunnel (docs/deploy.md, "Option:
  Cloudflare Workers only")
- [ ] Plans, to review at the computer (docs/plans.md): the R$ 5 tier's AI budget (US$ 1 loses money; US$ 0.50, or
  R$ 7–10), one OpenRouter key with metering on our server instead of one key per account, the free budget for
  signed-in accounts (small, released after a few days of use), no device fingerprinting, and the admin panel
- [ ] Time and money per month, which set the MVP timeline
