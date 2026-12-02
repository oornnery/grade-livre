# Desenvolvimento

[English](../development.md) · Português

Precisa do [uv](https://docs.astral.sh/uv/). O uv instala o Python certo (3.14) sozinho.

```bash
uv sync
uv run task dev        # http://127.0.0.1:8000, refaz o site quando a interface ou o catálogo mudam
uv run task            # lista as tarefas
```

Ou só com Docker: `docker compose -f docker/compose.dev.yml up --build`, também em http://localhost:8000.

## Tarefas

| Tarefa | O que faz |
| --- | --- |
| `task dev` | o site com rebuild automático |
| `task build` | valida e escreve o site em `dist/`, com as páginas estáticas de `web/dist/` se tiverem sido geradas |
| `task web` | gera as páginas estáticas (`web/`, Astro; precisa de Node 22 e npm) e as adiciona a `dist/` |
| `task check` | ruff, ty, bandit, validação do catálogo e pytest: o que a CI roda |
| `task validate` | só o catálogo, as trilhas e os baralhos |
| `task audit` | vulnerabilidades conhecidas nas dependências |
| `task anki` | um `.apkg` por baralho em `build/anki/` |
| `task obsidian` | o vault do Obsidian em `build/obsidian/` |
| `task links` | links do catálogo que não abrem mais; `--write` marca como conferidos os que abrem |
| `task youtube` | mapeia os canais e confere as playlists (precisa da chave) |

Rode `uv run task check` antes de abrir um pull request.

## YouTube

Os scripts usam a YouTube Data API v3. Crie uma chave no Google Cloud, restrita a essa API, e coloque no `.env`:

```bash
uv run --env-file .env task youtube
uv run --env-file .env python scripts/check_captions.py
```

A cota é de 10.000 unidades por dia. Listar um canal ou playlist custa 1; uma busca custa 100; legendas custam 50 por
vídeo, então `check_captions.py` pula o que foi conferido nos últimos 30 dias. Quando a cota acaba, os scripts param
e guardam o que já fizeram.

O que a API devolve fica em `build/youtube/`, fora do git: os termos da API não permitem guardar títulos e contagens
por mais de 30 dias. O catálogo guarda só o que a curadoria escreveu.

## Mudar a interface

A interface inteira está em `site/index.html`, com o CSS e o JavaScript dentro. Assim a mesma página funciona como
artifact e como site. O build separa os dois em `dist/assets/` para servi-los sem script inline.

Para conferir: `uv run task dev`, abra as telas no celular e no computador, nos temas claro e escuro.
[design.md](design.md) tem as regras de cor, tipografia e texto.

## Páginas estáticas (web/)

`web/` é um projeto Astro que gera uma página por trilha (`/trails/<id>/`), disciplina (`/subjects/<slug>/`) e
material (`/resources/<id>/`), os índices `/trails/` e `/subjects/`, `sitemap.xml` e `robots.txt`. Ele lê
`dist/data.json`, então o build em Python roda antes; `uv run task web` faz a sequência inteira:

```bash
uv run task web                         # site, depois npm ci + astro build em web/, depois o site de novo com as páginas
uv run task dev                         # serve em /trails/…, /subjects/…, /resources/… ao lado do app em /
SITE_URL=https://example.org uv run task web   # outro domínio nas URLs canônicas, no Open Graph e no sitemap
```

Dentro de `web/`, `npm run build` sozinho também funciona quando `dist/data.json` existe (`DATA_JSON` aponta para
outro arquivo). Antes de cada build, `scripts/sync-css.mjs` copia o bloco `<style>` e os links de fontes de
`site/index.html` para `src/generated/`, então uma mudança no CSS do app chega às páginas no próximo build. As
páginas reaproveitam as classes do app; as poucas linhas a mais de que precisam estão em `src/styles/pages.css`.
Nenhum `<script>` e nenhum `<style>` na saída: a CSP estrita os bloquearia, e `tests/test_web.py` confere isso sempre
que `web/dist/` existe.

As versões estão fixadas exatamente em `web/package.json` e `web/package-lock.json`.

## Renomear o projeto

```bash
python scripts/rename.py grade-livre "Grade Livre"
uv lock && uv run task check
```

Muda o nome no site, nos arquivos compose, no pyproject e na documentação. Os YAML do catálogo ficam como estão.
