# Segurança

[English](../security.md) · Português

O que está implementado hoje.

- **Nenhum segredo no repositório.** A única chave é a da YouTube Data API, usada só pelos scripts e lida de
  `YOUTUBE_API_KEY`. Ela nunca vai para o site, o catálogo, a imagem ou o navegador. `.env` está no `.gitignore` e no
  `.dockerignore`, e um teste falha se algo com cara de chave aparecer no catálogo.
- **Chave do provedor de IA.** `OPENROUTER_API_KEY` fica no servidor; o navegador só chama `/api/ask` no próprio site
  (`connect-src 'self'`). O servidor resolve sozinho os ids de material, aula e trilha, limita o tamanho da pergunta,
  das anotações e do histórico, lê no máximo 64 KB de corpo, recusa pedidos feitos pela página de outro site
  (`Sec-Fetch-Site`) e limita cada endereço a 8 perguntas por minuto e 60 por dia (`AI_PER_MINUTE`, `AI_PER_DAY`; IPv6
  por /64) e todo mundo junto a 3.000 por dia (`AI_DAILY_CAP`). Com
  login, o dia vai a 150 (`AI_PER_DAY_USER`), contado na conta e no endereço ao mesmo tempo, então uma segunda conta na
  mesma conexão não dobra o limite. O endereço vem da conexão ou do cabeçalho que o proxy
  escreve (`CLIENT_IP_HEADER=cf-connecting-ip` atrás do Cloudflare: lá o começo do `X-Forwarded-For` é o que o
  visitante mandou). Sem chave, o endpoint responde 503. Defina um limite de gasto mensal na chave do OpenRouter.
- **Contas.** Login com Google ou GitHub, por OAuth com PKCE. O `state` e o verificador do PKCE ficam só num cookie
  de 10 minutos do navegador que começou o login (sem login CSRF, e sem tabela que alguém possa encher com inícios
  falsos). Só entra quem tem e-mail confirmado. Um login novo entra numa conta que já tem o mesmo e-mail só por um
  Gmail no Google, que o Google nunca passa para outra pessoa; qualquer outro caso é recusado, e a pessoa liga o
  segundo provedor em "Conta", já logada. Um e-mail confirmado no GitHub (ou de um Workspace) pode ser antigo ou
  reaproveitado, então nunca abre a conta de outra pessoa. A sessão é um token aleatório num cookie `HttpOnly`,
  `Secure`, `SameSite=Lax`, válido por 30 dias desde o último uso (cada visita manda o cookie de novo com o novo
  fim); o banco guarda só o SHA-256 dele. Salvar, sair e excluir recusam pedidos feitos pela página de outro site
  (`Sec-Fetch-Site`); o estado salvo tem no máximo 2 MB. Excluir a conta apaga a conta, os logins, as sessões e o
  estado na hora.
- **CSP estrita.** Nenhum script ou estilo inline no HTML servido: o build separa os blocos em arquivos, e as páginas
  estáticas de `web/` não têm script e linkam o CSS (`tests/test_web.py` confere). Scripts só do próprio site e de
  três fontes externas exatas: o d3 7.8.5 no cdnjs, a IFrame API do YouTube (`/iframe_api`) e o script do widget que
  ela carrega (`/s/player/`); frames só de `www.youtube-nocookie.com`; estilos e fontes do Google Fonts.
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
