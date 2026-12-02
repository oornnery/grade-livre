# Segurança

[English](../security.md) · Português

O que está implementado hoje.

- **Nenhum segredo no repositório.** A única chave é a da YouTube Data API, usada só pelos scripts e lida de
  `YOUTUBE_API_KEY`. Ela nunca vai para o site, o catálogo, a imagem ou o navegador. `.env` está no `.gitignore` e no
  `.dockerignore`, e um teste falha se algo com cara de chave aparecer no catálogo.
- **CSP estrita.** Nenhum script ou estilo inline no HTML servido: o build separa os blocos em arquivos, e as páginas
  estáticas de `web/` não têm script e linkam o CSS (`tests/test_web.py` confere). Scripts só do próprio site e de
  três fontes externas exatas: o d3 7.8.5 no cdnjs, a IFrame API do YouTube (`/iframe_api`) e o script do widget que
  ela carrega (`/s/player/`); frames só de www.youtube-nocookie.com; estilos e fontes do Google Fonts.
  `frame-ancestors 'none'`, `object-src 'none'`, `base-uri 'none'`.
- **Cabeçalhos:** `nosniff`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`; HSTS sempre que
  `ENVIRONMENT` não é `development`, que só o `task dev` e o `docker/compose.dev.yml` definem. Sem cabeçalho `server`.
- **Contêiner:** usuário não root (10001), sistema de arquivos só de leitura, sem capabilities, `no-new-privileges`,
  porta só em `127.0.0.1`.
- **Dependências:** `pip-audit`, `bandit` e `npm audit` (web/) na CI; Dependabot para pip, npm (web/), Actions e
  Docker.
- **Conteúdo de terceiros:** nomes, notas e links do catálogo são escapados antes de virar HTML; links externos só
  `http(s)`, com `rel="noopener noreferrer"`.
- **Nada baixado:** o projeto só indexa. Os vídeos tocam no player oficial; livros e cursos abrem na fonte.

## Regras

As regras do projeto (segredos, chaves, Actions, conteúdo da comunidade, login, assistente de IA) estão em
[SECURITY.pt-BR.md](../../SECURITY.pt-BR.md). Este documento diz o que já está feito; o que falta está em
[TODO.md](../../TODO.md).
