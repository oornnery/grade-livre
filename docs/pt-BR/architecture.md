# Arquitetura

[English](../architecture.md) · Português

O catálogo é dado versionado no git; o site é gerado a partir dele. Hoje o site é uma página única mais páginas
estáticas e indexáveis geradas pelo Astro (uma por trilha, disciplina e material, com sitemap), todas servidas por um
app FastAPI mínimo. A migração leva as telas da página única para o Astro, uma a uma ([decisões](decisions.md)).

## Hoje

```text
YAML (catalog/, trails/, decks/)                  YouTube Data API
        │                                                 │
        │ scripts/validate.py  (schema/, ids, links)      │ scripts/map_youtube.py, map_videos.py, check_*.py
        ▼                                                 ▼
scripts/build_data.py ───────────────► dist/data.json      build/youtube/  (fora do git: termos da API, 30 dias)
        │                              dist/mapped.json ◄─┤
        │                              dist/videos.json ◄─┘  (aulas: videos.json sem o `skip`; vn, vs no data.json)
        ▼
app/build.py: site/index.html ──► dist/index.html + dist/assets/app.<hash>.css, app.<hash>.js   (separados pela CSP)
        │     + web/dist/ ──────► dist/trails/, subjects/, resources/, sitemap.xml, robots.txt, _astro/
        │           ▲
        │           │ astro build em web/ (uv run task web): lê dist/data.json e o <style> de site/index.html
        ▼
visitante → proxy reverso (TLS) → contêiner (127.0.0.1:8003) → app/main.py
                                                                ├─ cabeçalhos: CSP, HSTS, nosniff, COOP
                                                                ├─ /healthz
                                                                ├─ POST /api/ask ──► OpenRouter (modelo do env), em streaming
                                                                ├─ /auth/google, /auth/github ──► login (OAuth com PKCE)
                                                                ├─ /api/me, PUT /api/state ──► SQLite em DATA_DIR (volume)
                                                                └─ dist/  (o app em /, as páginas estáticas, assets, JSON)
```

- O build escreve numa pasta temporária dentro de `dist/` e só move o resultado quando a validação e os dados deram
  certo, então um YAML inválido mantém o último site bom. Ele substitui só os nomes que um build escreve (listados em
  `dist/.build`). Os nomes do CSS e do JS levam um hash do conteúdo e são servidos com `Cache-Control: immutable`;
  HTML e JSON com `no-cache`.
- O navegador baixa o `data.json` uma vez e faz tudo no cliente: busca, filtros, mapa (d3), trilhas, revisão.
- A busca (`qWords`, `hits` em `site/index.html`, usada no explorar e em todas as páginas de lista) ignora acentos e
  maiúsculas. Uma palavra da busca vale como foi digitada, em qualquer parte do texto. Uma palavra de 4+ letras que não
  aparece em nenhum lugar do catálogo vale pelas palavras inteiras do catálogo a 1 edição dela (2 a partir de 8 letras;
  trocar duas vizinhas conta como uma), então `calclo` acha Cálculo e `pyton` acha Python; o explorar põe as palavras
  mais próximas primeiro. As palavras distintas (~7.000) são indexadas quando uma caixa de busca recebe o foco, sem
  biblioteca; cada tecla leva menos de 25 ms no catálogo inteiro.
- Progresso, trilhas salvas, revisões e dias de estudo ficam salvos na conta (`app/accounts.py`), um JSON por
  conta; sem conta, nada fica salvo. Quando o servidor não tem provedor de login configurado (o `/api/me` informa),
  e na prévia no claude.ai, a página guarda no `localStorage`; um primeiro login depois leva essa cópia para a
  conta.
- Aulas: o `videos.json` (`{resource_id: [[video_id, título, segundos, incorporável], ...]}`) carrega uma vez, na
  primeira página de material ou de trilha, ou nas páginas com cards de trilha depois de alguma aula vista. As aulas
  vistas ficam em `S.watched = {video_id: "AAAA-MM-DD"}`. A fração de uma etapa é aulas vistas sobre o total (1 quando
  o material está marcado como concluído); o percentual da trilha pesa cada etapa pelo total de segundos (`vs` no
  `data.json`), e uma etapa sem aulas pela mediana da trilha, ou uma hora. Sem o `videos.json` o site funciona como
  antes, pelo status de cada curso.
- Na prévia publicada como artifact, curtidas e acessos (quantas pessoas abriram cada material) usam o banco do
  artifact, em `likes` e `opens`: cada pessoa escreve só a própria lista. No site servido, as curtidas ficam no
  navegador.
- Em desenvolvimento, `app/main.py` refaz o site quando a interface ou o catálogo mudam. Ele copia as páginas
  estáticas de `web/dist/` como estão; `uv run task web` as refaz.
- O app de página única cuida de `/` e das suas rotas com hash (`#trail-<id>`, `#res-<id>`, `#explore`…). As páginas
  estáticas ficam em `/trails/<id>/`, `/subjects/<slug>/` (kebab case ASCII do nome da disciplina) e
  `/resources/<id>/`, com `/trails/` e `/subjects/` como índices. Elas não têm script: os links para o app
  (`/#trail-<id>`, "Abrir no app") levam aonde ficam o progresso, as curtidas e o salvamento. No outro sentido, o
  app liga cada material, trilha e disciplina à sua página estática ("Página pública"), o rodapé liga `/trails/`,
  `/subjects/` e `/sitemap.xml`, e um bloco `<noscript>` faz o mesmo, para que os buscadores cheguem às páginas a
  partir de `/`. `slugOf` no app e `slug` em `web/src/lib/catalog.ts` precisam continuar sendo a mesma função.
  Dentro da prévia no artifact esses links ficam escondidos.
- O Astro lê o JSON que `scripts/build_data.py` escreve; o YAML só é lido e validado em Python.
  `web/scripts/sync-css.mjs` copia o bloco `<style>` e os links de fontes de `site/index.html` antes de cada build,
  para que os dois fiquem iguais. O Astro junta esse CSS num único arquivo linkado (`/_astro/site.<hash>.css`), nunca
  inline.
- Cada página tem título próprio ("<name> · Grade Livre"), meta description, URL canônica e tags Open Graph, com o
  domínio de `PUBLIC_URL` no `.env` (sem ele, o endereço de desenvolvimento).
- Um link para qualquer página, a página inicial também, mostra a mesma imagem: `web/public/link-preview.png`, um print
  da página inicial na proporção 1.91:1 que as prévias pedem, que o README também mostra. As páginas estáticas recebem o
  endereço absoluto dela de `PUBLIC_URL` no build; a página inicial é construída sem o endereço, então o app o acrescenta
  ao servi-la.

## Código

```text
app/
  build.py       gera dist/: valida, roda scripts/build_data.py, separa CSS e JS de site/index.html,
                 copia as páginas estáticas de web/dist/
  main.py        create_app(): arquivos de dist/, cabeçalhos de segurança, /healthz, /api/ask, /api/cards, rebuild em dev
  accounts.py    login com Google ou GitHub (ligados em "Conta"; um Gmail entra na sua conta), sessões, o estado de estudo salvo
                 (um JSON por conta com versão: um salvamento atrasado recebe 409), sair e excluir a conta; SQLite
  ai.py          o assistente de estudos: resolve os ids da página em dist/data.json, junta materiais do catálogo
                 que combinam, pergunta ao OpenRouter (OPENROUTER_API_KEY, OPENROUTER_MODEL) e devolve o texto em
                 streaming; ferramentas só de leitura (search_catalog, get_trail, get_resource) rodam aqui, até 3
                 rodadas; tarefas fixas da aula (TASKS: anotações, resumo, folha de revisão, mapa mental e, para uma trilha,
                 TRAIL_TASKS: mapa de habilidades, checklist e plano por semana, e para um curso COURSE_TASKS:
                 resumo e plano por semana com a lista de aulas; ICONS lista os ícones que o site desenha; exercícios, glossário;
                 o navegador manda só a chave, sem ferramentas nem raciocínio); cards da aula em JSON (/api/cards, conferidos por clean_cards); limites por endereço
  __main__.py    python -m app serve [--reload] | build
site/index.html  a interface inteira; também publicada como artifact
web/             Astro: as páginas estáticas (src/pages/), o layout delas e o índice do catálogo (src/lib/catalog.ts)
  scripts/sync-css.mjs   copia o CSS e os links de fontes de site/index.html para src/generated/
scripts/
  validate.py           schemas, ids duplicados e links; --export <arquivo> grava o catálogo unificado em JSON (usado pelo build_data.py)
  subjects.py          as disciplinas padronizadas (regex) e a sequência entre elas
  build_data.py        data.json, mapped.json e videos.json
  map_youtube.py    lista as playlists dos canais do catálogo
  map_videos.py     lista os vídeos de cada playlist do catálogo (título, duração, incorporável)
  check_playlists.py, check_captions.py   confirmam playlists e legendas em português
  check_links.py    links do catálogo que não abrem mais (toda semana na CI)
  export_anki.py, export_obsidian.py        um .apkg por baralho e um vault do Obsidian
schema/          material, trilha e baralho (JSON Schema)
design/tokens.json   cores, fontes, raio e alturas de controles (tests/test_tokens.py mantém site/index.html igual)
catalog/<group>/<id>.yaml, trails/<id>.yaml, decks/<id>.yaml
docker/          Dockerfile (dev, prod), compose.yml, compose.dev.yml
.github/         CI (lint, test, image), aulas duas vezes por mês, checagem semanal de links, Dependabot, formulários de issue
```

## Dados

| Arquivo                     | O que tem                                                                                                       | Quem escreve                |
| --------------------------- | --------------------------------------------------------------------------------------------------------------- | --------------------------- |
| `catalog/<group>/<id>.yaml` | um material: nome, instituição, disciplina, idioma, tradução, licença, link, nota                               | curadoria, por pull request |
| `trails/<id>.yaml`          | módulos e etapas em ordem, obrigatória ou eletiva, comentário                                                   | curadoria                   |
| `decks/<id>.yaml`           | perguntas e respostas, ligadas a materiais                                                                      | curadoria                   |
| `build/youtube/`            | `channels/<id do canal>.json` (as playlists de cada canal), `playlists.json` (contagens), `videos.json` (aulas) | scripts, com a chave da API |
| `dist/data.json`            | catálogo + disciplinas + sequências, pronto para o site                                                         | `build_data.py`             |
| `dist/mapped.json`          | playlists encontradas e ainda não revisadas                                                                     | `build_data.py`             |
| `dist/videos.json`          | as aulas de cada playlist: id, título, segundos, incorporável; só quando `build/youtube/videos.json` existe     | `build_data.py`             |
| `web/dist/`                 | as páginas estáticas, copiadas para `dist/`                                                                     | `npm run build` em `web/`   |

Duplicatas não são apagadas: materiais da mesma disciplina (`subject`) aparecem como alternativas; do mesmo tema,
como complementos ([catálogo](catalog.md)).

## Próxima versão

As páginas estáticas acima são o primeiro passo. Depois, as telas da página única (explorar com busca, mapa,
revisão, a grade da trilha, formulário de sugestão) passam para o Astro, e as rotas com hash dão lugar a URLs reais.

```text
YAML ──► Astro (build) ──► uma página por disciplina, trilha e curso + sitemap + índice de busca
                               │
visitante → proxy reverso (TLS) → contêiner ─┬─ páginas estáticas
                                             └─ /api  FastAPI: login Google/GitHub, progresso, curtidas,
                                                      o assistente de IA
                                                      SQLite no volume do contêiner
```

O catálogo continua no git; o banco guarda só contas, progresso e curtidas.
