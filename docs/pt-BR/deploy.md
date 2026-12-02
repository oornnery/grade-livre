# Deploy

[English](../deploy.md) · Português

A CI gera a imagem a cada push em `main` e, se as verificações passam, publica em
`ghcr.io/oornnery/grade-livre` (tags `latest` e `sha-<commit>`). A VPS não compila nada: precisa do
`docker/compose.yml` deste repositório e, para mudar alguma coisa, de um `.env` na raiz.

| Serviço | Escuta em | Escreve |
| --- | --- | --- |
| `site` | `127.0.0.1:8003` | nada: sistema de arquivos só de leitura |

## 1. Cloudflare

No Tunnel da VPS, o domínio escolhido aponta para `http://localhost:8003`. Uma regra de rate limiting no WAF
(100 em 10 s por IP) basta enquanto o site for estático.

## 2. Subir

```bash
git clone https://github.com/oornnery/grade-livre.git && cd grade-livre
docker compose -f docker/compose.yml pull
docker compose -f docker/compose.yml up -d
curl -s http://127.0.0.1:8003/healthz       # {"ok":true,"resources":<count>}
```

O contêiner roda como usuário 10001, sem capabilities, com `no-new-privileges` e `/tmp` em memória. O health check
chama `/healthz` a cada 30 s; ele falha se o catálogo não foi gerado.

## Atualizar

Cada merge em `main` publica uma imagem nova:

```bash
docker compose -f docker/compose.yml pull && docker compose -f docker/compose.yml up -d
```

Para voltar a uma versão: `TAG=sha-<commit> docker compose -f docker/compose.yml up -d`.

## A imagem

`docker/Dockerfile` gera a imagem `prod` em três estágios: `site` (Python: valida o catálogo, escreve o app de página
única e o `dist/data.json`), `web` (Node: as páginas do Astro a partir desse `data.json`) e `prod`, que copia só
`app/` e o `dist/` combinado para a base Python. O Node e os fontes do catálogo ficam fora da imagem final.
`SITE_URL` (o domínio nas URLs canônicas e no sitemap) tem como padrão `https://gradelivre.com.br`; para outro
domínio, `docker build --build-arg SITE_URL=https://example.org …`.

A imagem é gerada sem dados da API do YouTube. `build/` fica fora do contexto do build
(`docker/Dockerfile.dockerignore`) e o CI não tem chave da API, então o site publicado não tem a fila de curadoria
("aguardando revisão"), as contagens de vídeos nem as listas de aulas; catálogo, trilhas, baralhos e links funcionam.
Esses três precisam de `build/youtube/` na hora do build (`task youtube`, `task videos`), com menos de 30 dias;
servi-los pela imagem exigiria atualizar esses dados no CI e deixar `build/youtube/` entrar no contexto.

O uvicorn confia nos cabeçalhos do proxy (`X-Forwarded-For`, `X-Forwarded-Proto`) vindos de qualquer endereço
(`--forwarded-allow-ips '*'`): o proxy chega ao contêiner pela bridge do Docker, não pelo 127.0.0.1 dele. Isso só é
seguro porque o `docker/compose.yml` publica a porta no `127.0.0.1` do host; nunca a publique em `0.0.0.0`.

## Testar a imagem localmente

```bash
docker build -f docker/Dockerfile --target prod -t grade-livre:local .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL -p 127.0.0.1:8013:8000 grade-livre:local
```

Atrás de um proxy que intercepta TLS, `uv sync` e `npm ci` dentro do build não confiam no certificado: monte o
certificado do proxy como secret só nesses dois passos (`SSL_CERT_FILE` para o uv, `NODE_EXTRA_CA_CERTS` para o
npm), sem mudar o Dockerfile do repositório.
