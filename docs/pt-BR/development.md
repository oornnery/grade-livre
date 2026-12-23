# Desenvolvimento

[English](../development.md) · Português

Precisa do [uv](https://docs.astral.sh/uv/). O uv instala o Python certo (3.15) sozinho.

```bash
uv sync
uv run task dev        # http://127.0.0.1:8000, refaz o site quando a interface ou o catálogo mudam
uv run task            # lista as tarefas
```

Ou só com Docker: `docker compose -f docker/compose.dev.yml up --build`, também em <http://localhost:8000>.

## Tarefas

| Tarefa                                 | O que faz                                                                                                 |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `task dev`                             | o site com rebuild automático                                                                             |
| `task build`                           | valida e escreve o site em `dist/`, com as páginas estáticas de `web/dist/` se tiverem sido geradas       |
| `task web`                             | gera as páginas estáticas (`web/`, Astro; precisa de Node 22 e npm) e as adiciona a `dist/`               |
| `task check`                           | ruff, rumdl, ty, bandit, validação do catálogo e pytest: o que a CI roda                                  |
| `task lint` / `types` / `sec` / `test` | os passos do `check`, um a um                                                                             |
| `task format`                          | formata o código e o Markdown, que o `lint` só confere                                                    |
| `task validate`                        | só o catálogo, as trilhas e os baralhos                                                                   |
| `task audit`                           | vulnerabilidades conhecidas nas dependências                                                              |
| `task anki`                            | um `.apkg` por baralho em `build/anki/`                                                                   |
| `task obsidian`                        | o vault do Obsidian em `build/obsidian/`                                                                  |
| `task links`                           | links do catálogo que não abrem mais; `--write` marca como conferidos os que abrem                        |
| `task youtube`                         | mapeia os canais e confere as playlists (precisa da chave)                                                |
| `task videos`                          | lista os vídeos de cada playlist do catálogo: título, duração, se pode ser incorporado (precisa da chave) |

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
por mais de 30 dias. O catálogo guarda só o que a curadoria escreveu. `map_youtube.py` escreve um arquivo por canal,
`build/youtube/channels/<id do canal>.json`; `check_playlists.py` escreve `build/youtube/playlists.json`, marca uma
playlist sumida como `verified: false` com uma linha em `curation_note` (removida quando ela volta) e mostra o canal
como sugestão para recursos sem `institution`, sem nunca escrevê-lo. `scripts/build_data.py` deixa de fora, com um
aviso, arquivos de canal, `playlists.json` e entradas de `videos.json` com mais de 30 dias ou sem data.

### Aulas (vídeos)

`task videos` (`scripts/map_videos.py`) lista todos os vídeos de cada playlist do catálogo em
`build/youtube/videos.json`: título, duração em segundos, se pode ser incorporado, na ordem da playlist, sem vídeos
privados e apagados. As playlists usadas em trilhas vêm primeiro; `--trails-only` para nelas, e ids de recursos como
argumentos buscam só esses:

```bash
uv run --env-file .env task videos                                   # catálogo inteiro
uv run --env-file .env task videos --trails-only
uv run --env-file .env python scripts/map_videos.py --refresh curso-em-video-python-mundo-1
```

Cada chamada custa 1 unidade: `playlistItems` lista 50 vídeos por chamada e `videos.list` dá 50 durações por chamada,
então cerca de 1 unidade a cada 50 vídeos para a lista e mais 1 a cada 50 para as durações. Os ~18.300 vídeos de 509 das 511
playlists custam cerca de 900 a 1.000 unidades; os ~10.400 das trilhas, cerca de 550. Entradas buscadas nos últimos 7
dias são mantidas, a não ser com `--refresh`, e entradas com mais de 30 dias são descartadas. Quando a cota acaba, o
script salva o que tem e sai com 0; a próxima execução continua dali. Ele mostra as unidades gastas.

`scripts/build_data.py` transforma esse arquivo em `dist/videos.json` (sem os ids do `skip` de cada recurso) e
acrescenta `vn` e `vs` a cada recurso em `data.json`. Sem o arquivo, o site funciona como antes, sem lista de aulas.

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
uv run --env-file .env task web         # com o PUBLIC_URL do .env nas URLs canônicas, no Open Graph e no sitemap
```

Dentro de `web/`, `npm run build` sozinho também funciona quando `dist/data.json` existe (`DATA_JSON` aponta para
outro arquivo). Antes de cada build, `scripts/sync-css.mjs` copia o bloco `<style>` e os links de fontes de
`site/index.html` para `src/generated/`, então uma mudança no CSS do app chega às páginas no próximo build. As
páginas reaproveitam as classes do app; as poucas linhas a mais de que precisam estão em `src/styles/pages.css`.
Nenhum `<script>` e nenhum `<style>` na saída: a CSP estrita os bloquearia, e `tests/test_web.py` confere isso sempre
que `web/dist/` existe.

As versões estão fixadas exatamente em `web/package.json` e `web/package-lock.json`.

## A imagem de produção

O `docker/Dockerfile` gera a imagem `prod` em três estágios: `site` (Python: valida o catálogo, escreve o app de
página única e o `dist/data.json`), `web` (Node: as páginas do Astro a partir desse `data.json`) e `prod`, que copia
só `app/` e o `dist/` combinado para a base Python. O workflow `test` gera a imagem em todo pull request; a tag de uma
release publica no GHCR; o `docker/compose.yml` roda essa imagem e não gera nada. O endereço do site não está
no código: as páginas estáticas recebem o endereço no build, pela variável `PUBLIC_URL` do repositório, e o app lê
o `PUBLIC_URL` do `.env` ao rodar; o `/healthz` responde 503 quando os dois diferem. Os dados do YouTube só entram
no build pelo `build/youtube/` (o workflow de atualização os guarda no cache do Actions); sem eles a imagem fica sem
as listas de aulas, e o resto funciona.

Para testar a imagem localmente:

```bash
docker build -f docker/Dockerfile --target prod -t grade-livre:local .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL -p 127.0.0.1:8013:8000 grade-livre:local
```

## Versões e releases

Cada release é o próximo patch (`0.35.1` → `0.35.2`), seja qual for o tamanho. O pull request dela sobe a `version` do
`pyproject.toml` e roda `uv lock`. Depois do merge, a release cria a tag, com notas sobre o que mudou para quem usa o
site:

```bash
gh release create v0.35.1 --target main --title v0.35.1 --notes "O que mudou"
```

A tag inicia o workflow `image`, que publica a imagem como `0.35.1` e `latest`; ele para se a tag não for a versão do
`pyproject.toml` ou se o commit dela não estiver no `main`. O merge sozinho não publica nada. Nos dias 1 e 15, o
workflow `refresh` publica de novo a última release, com as aulas novas.

Até a `v0.35.0` há uma tag por commit, sem notas.
