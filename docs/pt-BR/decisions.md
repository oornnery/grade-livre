# Decisões

[English](../decisions.md) · Português

## 23/12/2026

- **CI:** um workflow por tarefa, e o arquivo, o workflow e a verificação no pull request têm o mesmo nome: `lint`,
  `test`, `image`. `lint` e `test` rodam nos pull requests para o `main` e nos pushes para `main` e `dev`; o `test`
  também gera a imagem sem publicar, então um Dockerfile quebrado aparece antes do merge.
- **Releases:** a versão é da release, é sempre o próximo patch e tem notas no GitHub; a tag dela publica a imagem.
  Isso substitui uma versão e uma tag por commit; as tags antigas ficam como estão.
- **Formatação:** o `task check` falha quando o Python ou o Markdown está fora do formato (`ruff format`, `rumdl`).
- **Comparado com o layout habitual dos projetos do mantenedor e mantido como está:** `main` como branch padrão;
  `compose.yml` e o `.dockerignore` em `docker/`; imagens da documentação em `docs/screenshots/`; configurações lidas
  de `os.environ`; httpx; as regras atuais do ruff; SQLite, Astro e o CSS próprio do site; Actions fixadas pelo hash do
  commit; pendências no `TODO.md`, não em issues; `site/index.html` em um arquivo só até as telas passarem para o Astro.

## 12/12/2026

- **Lançamento sem contas nem IA:** a primeira versão pública roda sem chaves. Cada recurso liga pelas suas chaves no
  `.env` (provedores de login, `OPENROUTER_API_KEY`, `DONATE_*`), e o `/api/me` diz à página o que está ligado. Sem
  provedor de login, o progresso fica no navegador (`localStorage`), com baixar e carregar em "Seus dados"; isso
  substitui "sem conta, nada fica guardado" só nesse caso. Com o login ligado, volta a valer a regra de 02/12/2026,
  e o que o navegador guardou entra na conta no primeiro login.
- **Domínio:** gradelivre.dev, definido como `PUBLIC_URL` no `.env`; nada no código cita o domínio.
- **Doações:** Pix, Patreon e PicPay, cada um só aparece quando a sua variável `DONATE_*` está definida; o pagamento
  acontece fora do site. A chave Pix também aparece como QR code desenhado pelo servidor (`/api/pix.svg`, com `segno`),
  então a página não precisa de biblioteca de QR. O código leva o nome do projeto, não o de uma pessoa: o banco de quem
  paga mostra quem é o titular da chave.
- **Licenças:** MIT para o código e CC BY 4.0 para o catálogo, as trilhas e os decks, em nome de @oornnery. Um
  arquivo só: o `LICENSE` é o texto da MIT, e o README declara a licença dos dados com o link para os termos. As
  listas que as sequências das trilhas seguem continuam creditadas no campo `sources` de cada trilha e na página
  "Fontes". Os materiais indexados não são cobertos por nenhuma das duas.
- **Contato:** um endereço de e-mail definido como `CONTACT_EMAIL` no `.env`, mostrado na página de privacidade e
  no rodapé; nada no código cita o endereço.

## 02/12/2026

- **Contas:** o progresso só fica salvo com conta, por Google ou GitHub; sem conta, nada fica guardado, nem no
  navegador. Google e GitHub levam ao mesmo progresso depois de ligados em "Conta"; um Gmail entra sozinho
  na conta com esse e-mail, outros e-mails nunca (um endereço antigo ou reaproveitado não pode abrir a conta de
  outra pessoa). O estado é um JSON por conta com número de versão; o salvamento de um aparelho que perdeu um mais
  novo é recusado (409), e o navegador junta as duas cópias e salva de novo, então nenhum aparelho perde trabalho. SQLite num volume do Docker. A IA continua aberta sem conta, com limite diário maior por conta. A
  prévia no claude.ai guarda o progresso no navegador, porque não tem servidor.
- **Visual:** estilo shadcn/ui (neutros zinc, Geist, bordas de 1px), aprovado a partir de um mock da página inicial. O
  verde fica só na marca e no progresso. Ele substitui o tema verde com Atkinson, que parecia genérico.
- **Nome:** Grade Livre. "Grade" é a grade curricular; o nome diz o que o site é: uma grade universitária aberta e
  gratuita. Antes o projeto se chamava Trilha Aberta.
- **Stack:** o Astro gera uma página estática por disciplina, trilha e curso a partir dos arquivos YAML. O FastAPI fica
  só com o que precisa de servidor: login com Google/GitHub, progresso, curtidas e o assistente de IA. SQLite no
  começo. Tudo em um único contêiner.
- **Primeiro passo do Astro:** páginas estáticas e indexáveis ao lado da página única, em `web/`: uma por trilha,
  disciplina e material, os índices `/trails/` e `/subjects/`, `sitemap.xml` e `robots.txt`. O Astro lê o `data.json`
  que o `scripts/build_data.py` grava; assim o YAML é lido e validado só em Python. Ele reaproveita o CSS do
  `site/index.html`, então as duas têm a mesma aparência. A página única mantém as funções interativas (busca, mapa,
  progresso, revisão, curtidas, sugestões) até cada tela migrar; as páginas estáticas apontam para ela ("Abrir no app").
- **Prioridade:** depois do nome e do repositório vêm as páginas indexáveis (uma URL por disciplina, trilha e curso,
  sitemap, título e descrição por página). Login e progresso salvo vêm em seguida.
- **Fontes do assistente de IA:** o modelo nunca recebe transcrições do YouTube extraídas de páginas. As fontes são
  canais parceiros (OAuth nas legendas deles), material aberto de cursos e as anotações e PDFs do próprio estudante.
  Cartões e mapas gerados para um vídeo só são compartilhados com todos depois da revisão da curadoria.
- **A YouTube Data API fica na cota gratuita:** 10.000 unidades/dia; mapear o catálogo inteiro custa ~1.000 unidades,
  e a atualização semanal custa o mesmo. Um aumento de cota, se um dia for preciso, é um pedido de auditoria gratuito.
- **Idioma do código:** pastas, arquivos, chaves YAML, ids, rotas, variáveis e comentários em inglês. Tudo o que aparece
  para as pessoas no site fica em português.
- **Idioma do repositório:** a documentação também fica em inglês, não só o código. O inglês é o padrão;
  `README.pt-BR.md` e `docs/pt-BR/` são o espelho em português e mudam no mesmo commit.
- **Fontes das trilhas:** OSSU e Universidade Livre (MIT), coding-interview-university (CC BY-SA 4.0),
  free-programming-books (CC BY 4.0), Exercism (MIT) e a documentação oficial de cada linguagem. O roadmap.sh ficou de
  fora: a licença dele proíbe reutilizar o conteúdo fora do uso pessoal.
- **Perfis de redes sociais:** entram no grupo `social` do catálogo. Cada vídeo sugerido vira um material ligado ao
  perfil (`via`); o catálogo não tenta copiar os perfis.
- **Página inicial:** um carrossel de cartões pequenos com as escolhas da curadoria (`featured`), seguido de "Mais
  curtidos" e "Mais acessados" (pessoas distintas que abriram o link), como listas simples que só aparecem quando têm
  dados. Abas de destaques foram testadas e removidas.
- **Nomes:** "Disciplinas" em vez de "Matérias". Menu: Trilhas, Disciplinas, Explorar, Mapa, Mais (Livros,
  Repositórios, Plataformas, Perfis, Minhas trilhas, Revisar cards) e Indicar.
- **Busca e filtros:** Trilhas, Disciplinas, Livros, Repositórios, Plataformas, Perfis e a página Explorar têm o mesmo
  bloco: um campo de busca e um botão "Filtros" que abre tema, área, idioma e ordenação (relevância, mais curtidos, mais
  acessados, mais recentes pelo campo `added`, A a Z). Os filtros começam fechados; o número no botão diz quantos estão
  ativos. Abas e fileiras de chips de filtro foram testadas e removidas.
- **Nomes das disciplinas:** curtos e diretos ("Python", "Redes", "Algoritmos", "Estatística").
- **Livros piratas:** sites e repositórios que distribuem cópias de livros pagos (WeLib, Libgen, Z-Library, Anna's
  Archive, BibliotecaDev) não entram, mesmo quando sugeridos.
- **Progresso por vídeo:** cada vídeo de uma playlist é uma aula com a sua marca "vista", e o progresso da trilha
  cresce por aula, pesado pela duração; um card pode esperar a sua aula (`video`). Títulos e durações vêm da API e
  ficam só nos arquivos gerados (`build/youtube/videos.json`, `dist/videos.json`), dentro da regra dos 30 dias; o
  catálogo guarda só a lista `skip` da curadoria. O vídeo é incorporado (player de privacidade aprimorada, IFrame API
  para marcar como visto no fim) só no site servido; o artifact bloqueia iframes, então lá ele abre no YouTube.
- **Tokens de design:** `design/tokens.json` guarda cores, fontes, raio e alturas de controles; um teste mantém o
  `site/index.html` igual.
- **Páginas legais:** "Privacidade" (`#privacy`) e "Termos de uso" (`#terms`) na página única, com links no rodapé,
  na página "Mais" e no rodapé das páginas estáticas. Elas descrevem só o que o site faz hoje: sem conta, progresso no
  localStorage do navegador, sem cookies, estatísticas nem anúncios, os terceiros que o navegador acessa (Google
  Fonts, cdnjs no mapa, player de privacidade aprimorada do YouTube) e o que uma pergunta à IA envia. Elas mudam antes
  de mudar o que descrevem. Não é parecer jurídico.
