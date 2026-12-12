# syntax=docker/dockerfile:1
# Two targets, built from the repository root:
#   prod (default)  the image CI publishes to ghcr.io: the site built from the catalog, served by uvicorn
#   dev             the dependencies only; docker/compose.dev.yml mounts the code and rebuilds the site on change
# prod is assembled from two build stages: site (Python: the single-page app and dist/data.json) and
# web (Node: the static pages of web/, generated from that data.json). Node never reaches the final image.
# The site is static once built; the container writes nothing. The user is not root.

ARG UV_IMAGE=ghcr.io/astral-sh/uv:0.13.7
FROM ${UV_IMAGE} AS uv

FROM python:3.15-slim AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.15-slim AS base
RUN useradd --uid 10001 --home-dir /srv --no-create-home --shell /usr/sbin/nologin app \
    && mkdir /data && chown app /data
# the accounts database (app/accounts.py): a volume, so it outlives the container
ENV DATA_DIR=/data
WORKDIR /srv
COPY --from=build /srv/.venv /srv/.venv
ENV PATH=/srv/.venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOST=0.0.0.0 PORT=8000
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)"]

FROM base AS dev
ENV ENVIRONMENT=development
RUN mkdir -p /srv/dist /srv/build && chown app:app /srv/dist /srv/build
USER app
CMD ["python", "-m", "app", "serve", "--reload"]

FROM base AS site
COPY app ./app
COPY site ./site
COPY catalog ./catalog
COPY trails ./trails
COPY decks ./decks
COPY schema ./schema
COPY scripts ./scripts
# YouTube API data, only when build/youtube/ is in the context (Dockerfile.dockerignore lets in only that part of
# build/): `task videos` and `task youtube` on the machine that builds, or the refresh workflow. It brings the lesson lists, the video
# counts and the "aguardando revisão" queue; without it the image has none of the three and the rest works. The
# pattern matches nothing when the folder is missing, and the build goes on. build_data.py leaves out entries older
# than the 30 days the API terms allow. build/ is removed after: the data stays only in the generated dist/ files.
COPY buil[d]/youtub[e] ./build/youtube/
RUN python -m app build && rm -rf build

# Astro 7 needs Node 22.23.4 or newer
FROM node:26-slim AS web
# the public address in canonical URLs, Open Graph and the sitemap: the repository variable PUBLIC_URL, which CI
# passes on (web/astro.config.mjs). Empty leaves the development address in them.
ARG PUBLIC_URL
ENV ASTRO_TELEMETRY_DISABLED=1
WORKDIR /srv/web
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY web ./
# the build reads the app's CSS from site/index.html and the catalog from ../dist/data.json
COPY site/index.html /srv/site/index.html
COPY --from=site /srv/dist/data.json /srv/dist/data.json
# the lessons of each resource, only when the site stage had YouTube data
COPY --from=site /srv/dist/videos.jso[n] /srv/dist/
RUN npm run build

FROM base AS prod
COPY app ./app
# the static pages first, so the single-page app always owns / and /assets/ (as in app/build.py)
COPY --from=web /srv/web/dist ./dist
COPY --from=site /srv/dist ./dist
ENV ENVIRONMENT=production
USER app
# The proxy reaches the container through the Docker bridge, never from 127.0.0.1 inside it, so its forwarded
# headers are trusted from any address: docker/compose.yml publishes the port on the host's 127.0.0.1 only.
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-server-header", "--proxy-headers", "--forwarded-allow-ips", "*"]
