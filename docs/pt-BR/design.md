# Design

[English](../design.md) · Português

A referência é a grade curricular, desenhada com o visual do shadcn/ui: neutros discretos e uma cor por significado.

## Princípios

- O estilo segue o shadcn/ui: superfícies neutras zinc, bordas de 1px, raio de 8–10px, botões primários quase pretos,
  sombras quase invisíveis. A cor fica reservada para significado: verde para a marca e para o progresso, âmbar para
  pendente, rosa para curtidas.
- A peça que se destaca é a trilha: nos cards, um segmento por etapa; na página da trilha, a grade desenhada como um
  fluxograma de curso. Sólido é obrigatória, tracejado é eletiva, verde é concluída, âmbar é pendente.
- Cards para coisas que abrem (trilhas, destaques, seções do catálogo); listas longas de resultados são linhas.
- A página inicial: busca com filtros, o catálogo em seis linhas, carrossel de destaques, trilhas, disciplinas.

## Cor

| Token         | Claro     | Escuro    | Uso                                        |
| ------------- | --------- | --------- | ------------------------------------------ |
| `--bg`        | `#ffffff` | `#09090b` | fundo, campos, botões outline              |
| `--surface`   | `#ffffff` | `#0f0f11` | cards, painéis                             |
| `--surface-2` | `#f4f4f5` | `#1c1c1f` | hover, badges secundários, blocos apagados |
| `--fg`        | `#09090b` | `#fafafa` | texto, etapas obrigatórias                 |
| `--muted`     | `#71717a` | `#a1a1aa` | texto secundário                           |
| `--line`      | `#e4e4e7` | `#27272a` | bordas                                     |
| `--accent`    | `#18181b` | `#fafafa` | botões primários, chips ativos             |
| `--brand`     | `#16a34a` | `#22c55e` | logo, progresso, concluído                 |
| `--warn`      | `#b45309` | `#f59e0b` | pendente, "não verificado"                 |
| `--like`      | `#e11d48` | `#fb7185` | curtidas                                   |

Os valores ficam em `design/tokens.json` (também as cores de área, sombras, fontes, raio e alturas de controles);
`tests/test_tokens.py` falha se os blocos `:root` de `site/index.html` forem diferentes.

O item atual do menu só muda para `--fg`. As 13 cores de área (`--g1`…`--g13`) são só para o mapa.

## Tipografia

Geist em tudo, pesos 400, 500 e 600. Geist Mono para contagens, códigos (MC202, 6.006), meta das etapas e texto das issues.

| Uso              | Tamanho                             | Peso    |
| ---------------- | ----------------------------------- | ------- |
| Título da home   | 30–46 px, fluido, tracking −0.035em | 600     |
| Título de página | 28–40 px, fluido                    | 600     |
| Seção            | 20 px                               | 600     |
| Título de card   | 15–16 px                            | 500–600 |
| Corpo            | 14 px, altura de linha 1.55         | 400     |

Os controles usam três alturas: 32, 36 e 40 px.

## Componentes

- **Grade** (`trailGrid`), na página de uma trilha com mais de um módulo: uma coluna numerada por módulo; uma caixa por etapa com código, disciplina e instituição.
  No celular as colunas rolam para o lado, uma de cada vez.
- **Mapa** (`viewMap`), duas abas. "Grade" (`gradeView`, a padrão): por área, as sequências da ordem de estudo
  (`SEQ`) da esquerda para a direita com setas, um cartão `.gcard` por disciplina (borda de 1px, nome, número de
  opções e uma etiqueta de estado); uma sequência que chega a uma disciplina já posta termina em "segue em X"; as disciplinas da área ainda
  sem ordem vêm depois, em grade. "Rede" (`drawMap`, d3): a rede, cada área puxada para o seu lugar (a maior no meio),
  setas na ordem de estudo, nomes pelo zoom (os maiores sempre, mais a partir de 0,9x, todos a partir de 1,8x). As
  duas mostram o progresso: na grade, as etiquetas "Concluída" (verde), "Estudando" (neutra, com barra verde) e
  "Próxima" (âmbar: a disciplina depois de uma concluída, ainda não começada); na rede, anéis nas mesmas cores. No celular o filtro de áreas fica recolhido em "Áreas".
  `#map-<trilha>` destaca as disciplinas de uma trilha e apaga o resto; a página da trilha leva até lá pelo bloco
  "No mapa", com as disciplinas que vêm antes e depois da trilha.
- **Faixa** (`trailCard`): um segmento por etapa da trilha, com a mesma convenção da grade. Uma etapa começada aula
  por aula preenche o seu segmento de verde a partir da esquerda, pela fração de aulas vistas. A caixa dessa etapa na
  grade ganha uma linha verde fina embaixo, e a etapa na página da trilha mostra "12/40 aulas", uma barra pequena e
  "Continuar: aula 13".
- **Aulas** (`lessonsBlock`), na página de um material com playlist mapeada: o bloco "Aulas" abaixo do player, com
  "12 de 40 aulas · 3 h 20 de 14 h", uma barra, o botão "Próxima aula" e a lista: número, título, duração em Geist
  Mono (1:02:05, 25:00), um selo com o número de cards quando há cards da aula, e a caixa "vista". A lista rola
  dentro do bloco depois de uns 34 rem. No site a aula toca no player de privacidade aprimorada do bloco "Assistir";
  no artifact ela abre no YouTube, em outra aba. A página estática do material (`web/`) tem a mesma lista, sem
  progresso nem caixas: número, título e duração, cada aula com link para a página da aula no app.
- **Lista de entradas**: link + uma linha de descrição, separados por uma linha fina.
- **Busca com filtros** (`finder`): campo de busca e botão "Filtros" lado a lado; o painel abre embaixo, fechado por
  padrão, com o número de filtros ativos no botão. Igual em todas as listas e na página Explorar.
- **Busca da home**: o mesmo bloco com os filtros do Explorar (tipo, área, nível, tradução, ordem, só verificados).
  Os filtros escolhidos ali são aplicados quando a busca é enviada e seguem para o Explorar. Os chips de área embaixo
  da busca foram removidos.
- **Rodapé**: nome e uma frase, links do catálogo, links do projeto (com o repositório no GitHub, "Privacidade" e "Termos de uso"), mantenedor (com pedido
  de remoção) e a linha dizendo que os materiais pertencem aos seus autores. Duas colunas no celular, quatro no computador.
- **Carrossel** (`carousel`): quatro cards por linha no computador, dois no tablet, um e uma ponta do próximo no
  celular, com botões de anterior/próximo; badge de disciplina, nome em uma linha, instituição, nota em duas linhas,
  badges de idioma e "Conferido".
- **Página da aula** (`#lesson-<material>~<vídeo>`): player no topo (o player do YouTube sem cookies no site; um card
  "Assistir no YouTube" dentro do artifact, que bloqueia iframes), título, anterior / "Marcar como vista" / próxima,
  anotações salvas enquanto você digita, "Gerar com IA" (anotações, resumo, folha
  de comandos (tabela de comando, o que faz e exemplo, com fluxo e dicas), folha de revisão desenhada em cartões com ideia central, blocos, comandos, lista de verificação e dica, mapa mental desenhado em árvore, exercícios, glossário e, nos cursos de inglês, uma lista de pronúncia com links do YouGlish; aparecem na página e vão para as anotações se a pessoa quiser; "Me
  teste" e "Perguntar" abrem o assistente), os cards da aula (a IA pode
  rascunhar alguns; a pessoa tira o que estiver errado e salva em "Meus cards", um baralho guardado na conta) e as aulas do curso ao lado
  (embaixo no celular). A página do curso abre com um card "Continuar: aula N"; a playlist vira só um link.
- **Página da trilha, "Gerar com IA"**: mapa de habilidades (objetivo, grupos, áreas e habilidades, desenhado em
  árvore), checklist de 15 a 20 itens para dominar (salvo na conta e marcado item a item) e plano de estudos por semana com links para as etapas da própria trilha. Os textos gerados podem citar um
  ícone de uma lista fixa (`[cloud]`, `[terminal]`…); o site desenha o próprio SVG, o modelo nunca escreve SVG.
- **Página do curso, "Gerar com IA"** (cursos com aulas mapeadas): resumo do curso em partes, com as faixas de aulas, e
  plano por semana com link para cada aula.
- **Página do baralho**: revisão, todos os cards e "Baixar para o Anki": um arquivo de texto que o Anki importa direto
  (separado por tabulação, com o nome do baralho), para qualquer baralho, inclusive "Meus cards".
- **Painel do assistente** (`aipanel`): "Perguntar" na barra do topo, um botão redondo acima da barra de abas no
  celular. Abre à direita (tela cheia no celular; em telas largas a página abre espaço para ele), mostra de qual
  página está falando ("Nesta página: …"), sugestões para aquela página quando vazio, a conversa e um campo em que
  Enter envia. As respostas chegam aos poucos; os links do catálogo nelas abrem o material. Numa aula, a resposta
  pode ser copiada para as anotações.

## Texto

Curto, direto, sem slogans. Cada frase afirma um fato. Títulos com uma ou duas palavras simples ("Certificações", não
"Certificações gratuitas e baratas"). Sem palavras de exagero (incrível, completo, melhor, imperdível) e sem jargão como
"com curadoria". Nada de rótulo em negrito no meio da frase, nada de caixa alta
em rótulos, nada de "Do X ao Y" em série. Um botão diz o que acontece ("Salvar trilha", "Abrir plataforma"). Um erro
diz o que aconteceu e o que fazer.
