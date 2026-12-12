# Deploy

[English](../deploy.md) · Português

Há dois jeitos de ter a imagem. Com CI, cada push em `main` gera a imagem e, se as verificações passam, publica em
`ghcr.io/oornnery/grade-livre` (tags `latest` e `sha-<commit>`); a VPS só baixa (seções 1 e 2). Sem CI, a VPS gera a
imagem a partir do repositório, com as aulas mapeadas ali ([VPS sem CI](#vps-sem-ci)).

| Serviço | Escuta em | Escreve |
| --- | --- | --- |
| `site` | `127.0.0.1:8003` | só o volume `data` (contas); o resto é só de leitura |

## 1. Cloudflare

No Tunnel da VPS, o domínio escolhido aponta para `http://localhost:8003`. Uma regra de rate limiting no WAF
(100 em 10 s por IP) basta enquanto o site for estático. Com o assistente ligado, ponha `CLIENT_IP_HEADER=cf-connecting-ip`
no `.env`, para os limites por pessoa contarem o endereço do visitante e não um que ele escreveu.

## 2. Subir

```bash
git clone https://github.com/oornnery/grade-livre.git && cd grade-livre
docker compose -f docker/compose.yml pull
docker compose -f docker/compose.yml up -d
curl -s http://127.0.0.1:8003/healthz       # {"ok":true,"resources":<count>}
```

O contêiner roda como usuário 10001, sem capabilities, com `no-new-privileges` e `/tmp` em memória. O health check
chama `/healthz` a cada 30 s; ele falha se o catálogo não foi gerado, ou se as páginas estáticas foram geradas para
um endereço diferente do `PUBLIC_URL`.

## VPS sem CI

A imagem é gerada na VPS, com os dados do YouTube mapeados ali, atrás do Caddy com HTTPS automático. Debian ou
Ubuntu, com Docker e o plugin compose; o DNS do domínio (registros A e AAAA de `gradelivre.dev` e `www`) aponta
para a VPS, e as portas 80 e 443 estão abertas.

1. Código, configuração e uv (para os scripts do YouTube):

```bash
git clone https://github.com/oornnery/grade-livre.git ~/grade-livre && cd ~/grade-livre
cp .env.example .env && chmod 600 .env
nano .env    # ENVIRONMENT=production, PUBLIC_URL=https://gradelivre.dev, YOUTUBE_API_KEY=<chave>; o resto é opcional
curl -LsSf https://astral.sh/uv/install.sh | sh && . ~/.local/bin/env
```

2. Aulas (cerca de 1.000 das 10.000 unidades diárias) e, se quiser, a fila de curadoria (`task youtube`); depois a
imagem:

```bash
uv run --env-file .env task videos
docker compose --env-file .env -f docker/compose.yml up -d --build
curl -s http://127.0.0.1:8003/healthz
```

O `docker/Dockerfile.dockerignore` deixa o `build/youtube/` entrar no build; sem a pasta, a imagem sai igual, sem
aulas. O contêiner nunca recebe a chave do YouTube: o `docker/compose.yml` a deixa vazia.

3. Caddy, que obtém e renova o certificado sozinho:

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

4. Renovar os dados do YouTube nos dias 1 e 15 (`crontab -e`). Os termos da API permitem guardá-los por 30 dias, e
uma execução mensal os deixaria com 31 dias em alguns meses; o `scripts/build_data.py` descarta o que for mais antigo
de qualquer forma:

```cron
23 6 1,15 * * cd ~/grade-livre && ~/.local/bin/uv run --env-file .env task videos >> ~/refresh.log 2>&1 && docker compose --env-file .env -f docker/compose.yml up -d --build >> ~/refresh.log 2>&1
```

5. Atualizar para o `main` mais recente:

```bash
cd ~/grade-livre && git pull && uv run --env-file .env task videos && docker compose --env-file .env -f docker/compose.yml up -d --build && docker image prune -f
```

O usuário que roda esses comandos precisa estar no grupo `docker`. O workflow `.github/workflows/refresh.yml` faz o
mesmo no GitHub Actions (nos dias 1 e 15, ou à mão), com o secret `YOUTUBE_API_KEY`, e publica a imagem com aulas no
GHCR; os dados ficam no cache do Actions, então a imagem de cada push em `main` mantém as aulas.

## Contas

Sem chaves, o site roda como está: nada é salvo no servidor, o progresso fica em cada navegador
(`localStorage`, com baixar e carregar o progresso em "Seus dados") e o assistente fica desligado. O `.env`
só precisa do `PUBLIC_URL`. Cada recurso liga pela sua chave no `.env`: os provedores de login e o assistente
(`OPENROUTER_API_KEY`, veja o `.env.example`). O `/api/me` diz à página o que está ligado.

As doações aparecem do mesmo jeito: `DONATE_PIX` (a chave; use uma chave aleatória, não o CPF, porque ela aparece na
página), `DONATE_PATREON` e `DONATE_PICPAY` (links https). Cada uma preenchida põe o seu canal na página "Apoiar"
(`#donate`), com link no rodapé, no menu Mais e no "Sobre"; sem nenhuma, a página e os links ficam ocultos.

`CONTACT_EMAIL` é o endereço para onde as pessoas escrevem: preenchido, aparece em "Responsável e contato" na página
de privacidade e como "Contato" no rodapé; vazio, o contato continua por issue no GitHub ou relato privado.

O login precisa de um app OAuth em cada provedor, com as chaves no `.env` (o `.env.example` lista quais):

- Google: console do Google Cloud, APIs e serviços, Credenciais, "ID do cliente OAuth" do tipo Aplicativo da Web. URI
  de redirecionamento autorizado `https://gradelivre.dev/auth/google/callback`. A tela de consentimento pede só
  e-mail e perfil.
- GitHub: Settings, Developer settings, OAuth Apps. Callback URL `https://gradelivre.dev/auth/github/callback`.
- `PUBLIC_URL=https://gradelivre.dev`, para os callbacks não dependerem do cabeçalho Host do proxy.

As contas ficam no volume `data` (`/data/grade-livre.db`). Uma cópia diária fora da VPS, com o backup do próprio
SQLite, que é seguro com o site no ar:

```cron
41 4 * * * docker compose -f ~/grade-livre/docker/compose.yml exec -T site python -c "import sqlite3; sqlite3.connect('/data/grade-livre.db').backup(sqlite3.connect('/data/backup.db'))" && docker cp grade-livre-site-1:/data/backup.db ~/backups/grade-livre-$(date +\%u).db
```

Copie `~/backups/` para fora da VPS (rclone, outra máquina) e teste restaurar uma de vez em quando.

## Opção: só Cloudflare Workers (não feito, para revisar)

Um rascunho de 2026-12-03 para rodar tudo no Cloudflare, sem servidor, Tunnel nem Docker. Os números são da
documentação do Cloudflare nessa data; confira de novo antes de começar.

- **Site estático: cabe no plano grátis.** O `dist/` tem cerca de 3.000 arquivos e 64 MB, o maior é o `videos.json`
  (6 MB). O Workers Static Assets aceita 20.000 arquivos de até 25 MiB cada no plano grátis. Os cabeçalhos de
  segurança e a CSP vão num arquivo `_headers` ou no Worker. O build continua no GitHub Actions e termina com
  `wrangler deploy`.
- **API: três mudanças.**
  - Python Workers rodam FastAPI (disponível para todos desde setembro de 2026), então a maior parte do `app/` fica. O
    ambiente é novo: um pacote como o `httpx` pode precisar dar lugar ao `fetch` do Worker.
  - O SQLite em `DATA_DIR` vira D1: o mesmo SQL, chamado de forma assíncrona. O D1 guarda o próprio histórico, então
    o cron de backup sai.
  - Os limites da IA ficam hoje na memória do processo. Um Worker roda em várias cópias, cada uma com a sua memória,
    então os contadores por pessoa e por endereço e o `AI_DAILY_CAP` precisariam de um Durable Object.
- **Custo.** O plano grátis dá 10 ms de CPU por pedido. O assistente lê o `data.json` (2 MB) para resolver ids e
  buscar no catálogo, e só isso passa de 10 ms; esperar o OpenRouter não conta. Com IA e contas, isso pede o plano
  Workers Paid (US$ 5 por mês: 30 s de CPU, sem os limites diários do D1). Só o site estático cabe no grátis.
- **Ordem, se aprovado.** (1) o site estático num Worker, a API ainda no container; (2) contas e estado no D1; (3) os
  limites da IA num Durable Object; (4) testes com `wrangler dev`; (5) esta página e `decisions.md` atualizadas. Os
  scripts do YouTube ficam fora do Worker, rodando local ou no CI como hoje.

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
O domínio não está no código: `PUBLIC_URL` no `.env` (`https://gradelivre.dev`) é o único lugar. As páginas
estáticas usam esse valor no build para as URLs canônicas, o Open Graph e o sitemap: o `docker/compose.yml` passa
como argumento de build (`docker compose --env-file .env -f docker/compose.yml up -d --build`), e o CI lê a variável
`PUBLIC_URL` do repositório (`gh variable set PUBLIC_URL --body https://gradelivre.dev`). Uma imagem gerada sem ele
fica com o endereço de desenvolvimento nesses lugares; confira com `curl -s http://127.0.0.1:8003/robots.txt`.

Os dados da API do YouTube só entram pelo `build/youtube/`, a única parte de `build/` que o
`docker/Dockerfile.dockerignore` deixa entrar no contexto. Com eles (`task videos`, `task youtube` na máquina que gera
a imagem, ou o cache do Actions na CI), o site tem as listas de aulas, as contagens de vídeos e a fila de curadoria
("aguardando revisão"); sem eles, nenhum dos três, e catálogo, trilhas, baralhos e links funcionam. O
`scripts/build_data.py` deixa de fora o que tiver mais de 30 dias, e `build/` é apagado depois do estágio `site`; os
dados ficam só nos arquivos gerados em `dist/`.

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
