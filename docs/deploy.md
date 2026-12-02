# Deploy

English · [Português](pt-BR/deploy.md)

CI builds the image on every push to `main` and, if the checks pass, publishes it to
`ghcr.io/oornnery/grade-livre` (tags `latest` and `sha-<commit>`). The VPS compiles nothing: it needs the
`docker/compose.yml` from this repository and, to change something, a `.env` at the root.

| Service | Listens on | Writes |
| --- | --- | --- |
| `site` | `127.0.0.1:8003` | nothing: read-only file system |

## 1. Cloudflare

In the VPS Tunnel, the chosen domain points to `http://localhost:8003`. A rate limiting rule in the WAF
(100 in 10 s per IP) is enough while the site is static.

## 2. Start

```bash
git clone https://github.com/oornnery/grade-livre.git && cd grade-livre
docker compose -f docker/compose.yml pull
docker compose -f docker/compose.yml up -d
curl -s http://127.0.0.1:8003/healthz       # {"ok":true,"resources":<count>}
```

The container runs as user 10001, with no capabilities, with `no-new-privileges` and `/tmp` in memory. The health
check calls `/healthz` every 30 s; it fails if the catalog was not generated.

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
`SITE_URL` (the domain in canonical URLs and the sitemap) defaults to `https://gradelivre.com.br`; for another
domain, `docker build --build-arg SITE_URL=https://example.org …`.

The image is built without YouTube API data. `build/` is excluded from the build context
(`docker/Dockerfile.dockerignore`) and CI has no API key, so the published site has no curation queue
("aguardando revisão"), no video counts and no lesson lists; the catalog, trails, decks and links work. Those three
need `build/youtube/` at build time (`task youtube`, `task videos`), younger than 30 days; serving them from the
image would mean refreshing that data in CI and letting `build/youtube/` into the context.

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
