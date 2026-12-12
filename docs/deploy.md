# Deploy

English · [Português](pt-BR/deploy.md)

Two ways to get the image. With CI, every push to `main` builds it and, if the checks pass, publishes it to
`ghcr.io/oornnery/grade-livre` (tags `latest` and `sha-<commit>`); the VPS only pulls it (sections 1 and 2). Without
CI, the VPS builds it from the repository, with the lessons mapped there ([VPS without CI](#vps-without-ci)).

| Service | Listens on | Writes |
| --- | --- | --- |
| `site` | `127.0.0.1:8003` | only the `data` volume (accounts); the rest is read-only |

## 1. Cloudflare

In the VPS Tunnel, the chosen domain points to `http://localhost:8003`. A rate limiting rule in the WAF
(100 in 10 s per IP) is enough while the site is static. With the assistant on, set `CLIENT_IP_HEADER=cf-connecting-ip`
in `.env`, so its per-person limits count the visitor's address and not one the visitor wrote.

## 2. Start

```bash
git clone https://github.com/oornnery/grade-livre.git && cd grade-livre
docker compose -f docker/compose.yml pull
docker compose -f docker/compose.yml up -d
curl -s http://127.0.0.1:8003/healthz       # {"ok":true,"resources":<count>}
```

The container runs as user 10001, with no capabilities, with `no-new-privileges` and `/tmp` in memory. The health
check calls `/healthz` every 30 s; it fails if the catalog was not generated, or if the static pages were built for
an address other than `PUBLIC_URL`.

## VPS without CI

The image is built on the VPS, with the YouTube data mapped there, behind Caddy with automatic HTTPS. Debian or
Ubuntu, with Docker and the compose plugin; the domain's DNS (A and AAAA records for `gradelivre.dev` and `www`)
points to the VPS, and ports 80 and 443 are open.

1. Code, settings and uv (for the YouTube scripts):

```bash
git clone https://github.com/oornnery/grade-livre.git ~/grade-livre && cd ~/grade-livre
cp .env.example .env && chmod 600 .env
nano .env    # ENVIRONMENT=production, PUBLIC_URL=https://gradelivre.dev, YOUTUBE_API_KEY=<key>; the rest is optional
curl -LsSf https://astral.sh/uv/install.sh | sh && . ~/.local/bin/env
```

2. Lessons (about 1,000 of the 10,000 daily units) and, optionally, the curation queue (`task youtube`), then the image:

```bash
uv run --env-file .env task videos
docker compose --env-file .env -f docker/compose.yml up -d --build
curl -s http://127.0.0.1:8003/healthz
```

`docker/Dockerfile.dockerignore` lets `build/youtube/` into the build; without the folder the image builds the same,
without lessons. The container never gets the YouTube key: `docker/compose.yml` blanks it.

3. Caddy, which gets and renews the certificate by itself:

```bash
sudo apt install -y caddy
sudo tee /etc/caddy/Caddyfile >/dev/null <<'CADDY'
gradelivre.dev {
	reverse_proxy 127.0.0.1:8003
}
www.gradelivre.dev {
	redir https://gradelivre.dev{uri} permanent
}
CADDY
sudo systemctl reload caddy
```

4. Refresh the YouTube data on the 1st and the 15th (`crontab -e`). The API terms allow keeping it for 30 days, and a
monthly run would leave it 31 days old in some months; `scripts/build_data.py` drops anything older anyway:

```cron
23 6 1,15 * * cd ~/grade-livre && ~/.local/bin/uv run --env-file .env task videos >> ~/refresh.log 2>&1 && docker compose --env-file .env -f docker/compose.yml up -d --build >> ~/refresh.log 2>&1
```

5. Update to the latest `main`:

```bash
cd ~/grade-livre && git pull && uv run --env-file .env task videos && docker compose --env-file .env -f docker/compose.yml up -d --build && docker image prune -f
```

The user running these needs to be in the `docker` group. The workflow `.github/workflows/refresh.yml` does the same
in GitHub Actions (on the 1st and the 15th, or by hand), with the `YOUTUBE_API_KEY` secret, and publishes the image
with lessons to GHCR; the data stays in the Actions cache, so the image of each push to `main` keeps the lessons.

## Accounts

Without keys, the site runs as it is: nothing is saved on the server, progress stays in each browser
(`localStorage`, with a download and upload of the progress in "Seus dados"), and the assistant is off. `.env`
needs only `PUBLIC_URL`. Each feature turns on by its key in `.env`: the sign-in providers and the assistant
(`OPENROUTER_API_KEY`, see `.env.example`). `/api/me` tells the page what is on.

Donations show the same way: `DONATE_PIX` (the key; use a random key, not a CPF, since it shows on the page),
`DONATE_PATREON` and `DONATE_PICPAY` (https links). Each one set adds its channel to the "Apoiar" page (`#donate`),
linked in the footer, the More menu and "Sobre"; with none, the page and its links stay hidden.

`CONTACT_EMAIL` is the address people write to: when set, it shows under "Responsável e contato" on the privacy page
and as "Contato" in the footer; when empty, contact stays by GitHub issue or private report.

Sign-in needs an OAuth app at each provider, with the keys in `.env` (`.env.example` lists them):

- Google: Google Cloud console, APIs & Services, Credentials, "OAuth client ID" of type Web application. Authorized
  redirect URI `https://gradelivre.dev/auth/google/callback`. The consent screen asks only for e-mail and profile.
- GitHub: Settings, Developer settings, OAuth Apps. Callback URL `https://gradelivre.dev/auth/github/callback`.
- `PUBLIC_URL=https://gradelivre.dev`, so the callbacks don't depend on the proxy's Host header.

Accounts live in the `data` volume (`/data/grade-livre.db`). A daily copy outside the VPS, with SQLite's own backup,
which is safe while the site runs:

```cron
41 4 * * * docker compose -f ~/grade-livre/docker/compose.yml exec -T site python -c "import sqlite3; sqlite3.connect('/data/grade-livre.db').backup(sqlite3.connect('/data/backup.db'))" && docker cp grade-livre-site-1:/data/backup.db ~/backups/grade-livre-$(date +\%u).db
```

Copy `~/backups/` off the VPS (rclone, another machine) and try restoring one now and then.

## Option: Cloudflare Workers only (not done, to review)

A draft from 2026-12-03 for running everything on Cloudflare, with no server, Tunnel or Docker. Numbers from the
Cloudflare docs on that date; check them again before starting.

- **Static site: fits the free plan.** `dist/` has about 3,000 files and 64 MB, the largest being `videos.json`
  (6 MB). Workers Static Assets allows 20,000 files of up to 25 MiB each on the free plan. The security headers and
  the CSP go in a `_headers` file or in the Worker. The build stays in GitHub Actions and ends with `wrangler deploy`.
- **API: three changes.**
  - Python Workers run FastAPI (generally available since September 2026), so most of `app/` can stay. The runtime is
    new: a package such as `httpx` may need to be swapped for the Worker's `fetch`.
  - SQLite in `DATA_DIR` becomes D1: the same SQL, called asynchronously. D1 keeps its own history, so the backup
    cron goes away.
  - The AI limits live in the process memory today. A Worker runs in many isolates with their own memory, so the
    per-person and per-address counters and `AI_DAILY_CAP` would need a Durable Object.
- **Cost.** The free plan gives 10 ms of CPU per request. The assistant parses `data.json` (2 MB) to resolve ids and
  search the catalog, which alone passes 10 ms; waiting on OpenRouter does not count. With the AI and accounts this
  means the Workers Paid plan (US$ 5 a month: 30 s of CPU, no daily D1 limits). The static site alone fits the free
  plan.
- **Order, if approved.** (1) the static site on a Worker, the API still in the container; (2) accounts and state on
  D1; (3) the AI limits in a Durable Object; (4) tests with `wrangler dev`; (5) this page and `decisions.md` updated.
  The YouTube scripts stay out of the Worker, run locally or in CI as today.

## Update

Each merge into `main` publishes a new image:

```bash
docker compose -f docker/compose.yml pull && docker compose -f docker/compose.yml up -d
```

To go back to a version: `TAG=sha-<commit> docker compose -f docker/compose.yml up -d`.

## The image

`docker/Dockerfile` builds the `prod` image in three stages: `site` (Python: validates the catalog, writes the
single-page app and `dist/data.json`), `web` (Node: the Astro pages from that `data.json`) and `prod`, which copies
only `app/` and the merged `dist/` onto the Python base. Node and the catalog sources stay out of the final image.
The domain is not in the code: `PUBLIC_URL` in `.env` (`https://gradelivre.dev`) is the one place. The static pages
take it at build time for canonical URLs, Open Graph and the sitemap: `docker/compose.yml` passes it as a build
argument (`docker compose --env-file .env -f docker/compose.yml up -d --build`), and CI reads the repository
variable `PUBLIC_URL` (`gh variable set PUBLIC_URL --body https://gradelivre.dev`). An image built without it has
the development address in those places; check with `curl -s http://127.0.0.1:8003/robots.txt`.

The YouTube API data comes in only through `build/youtube/`, the one part of `build/` that
`docker/Dockerfile.dockerignore` lets into the context. With it (`task videos`, `task youtube` on the machine that
builds, or the Actions cache in CI), the site has the lesson lists, the video counts and the curation queue
("aguardando revisão"); without it, none of the three, and the catalog, trails, decks and links work. Entries older
than 30 days are left out by `scripts/build_data.py`, and `build/` is deleted after the site stage, so the data stays
only in the generated `dist/` files.

uvicorn trusts the proxy headers (`X-Forwarded-For`, `X-Forwarded-Proto`) from any address
(`--forwarded-allow-ips '*'`): the proxy reaches the container through the Docker bridge, not from its 127.0.0.1.
That is safe only because `docker/compose.yml` publishes the port on the host's `127.0.0.1`; never publish it on
`0.0.0.0`.

## Test the image locally

```bash
docker build -f docker/Dockerfile --target prod -t grade-livre:local .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL -p 127.0.0.1:8013:8000 grade-livre:local
```

Behind a proxy that intercepts TLS, `uv sync` and `npm ci` inside the build do not trust the certificate: mount the
proxy's certificate as a secret for those two steps only (`SSL_CERT_FILE` for uv, `NODE_EXTRA_CA_CERTS` for npm),
without changing the repository's Dockerfile.
