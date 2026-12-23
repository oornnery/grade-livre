# Catálogo

[English](../catalog.md) · Português

Regras para o que entra, como cada material é descrito e como as duplicatas aparecem.

## O que entra

1. Gratuito e publicado pelo próprio autor ou instituição. Nada pirata, nada reenviado por terceiros.
2. Um curso completo ou em andamento, não um vídeo solto.
3. Um autor conhecido: professor, instituição ou canal com histórico.
4. Áudio e imagem bons o bastante para estudar.

Plataformas com parte paga entram com `cost: gratuito com parte paga`, e a nota diz o que é pago.

## Grupos

| Pasta                 | O que tem                                                                        |
| --------------------- | -------------------------------------------------------------------------------- |
| `br-universities`     | disciplinas e canais de universidades brasileiras                                |
| `independent-courses` | cursos de professores e canais independentes                                     |
| `international`       | universidades estrangeiras (MIT, Stanford, Harvard, IITs)                        |
| `companies`           | programas gratuitos de empresas (Google, Microsoft, Cisco, IBM)                  |
| `study-repos`         | repositórios do GitHub com materiais ou exercícios                               |
| `curricula`           | currículos e guias de estudo (OSSU, Universidade Livre)                          |
| `practice`            | exercícios, juízes online, CTFs, simuladores, jogos                              |
| `books`               | livros abertos, documentação e plataformas de cursos                             |
| `social`              | perfis em redes sociais que dão dicas de estudo                                  |
| `certifications`      | certificações com exame gratuito ou barato e material oficial de estudo gratuito |
| `documentaries`       | documentários e palestras sobre linguagens, ferramentas e cultura hacker         |

## Campos

Os campos aceitos estão em `schema/resource.schema.json`. As chaves são em inglês; os valores mostrados no site
(nome, disciplina, nota) ficam em português. Os que mais importam:

| Campo                          | Regra                                                                                                                                                                                                   |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                           | o nome do arquivo, em minúsculas com hífens                                                                                                                                                             |
| `area`                         | uma das 13 áreas fixas                                                                                                                                                                                  |
| `subject`                      | a disciplina padronizada de `scripts/subjects.py`; é o que agrupa as alternativas                                                                                                                       |
| `topic`                        | um agrupamento mais amplo; agrupa os complementos                                                                                                                                                       |
| `language`, `translation`      | o idioma original e o que existe em português: dublagem, legendas oficiais, legendas automáticas                                                                                                        |
| `translation_checked_at`       | data em que as legendas foram conferidas pela API; vale por 30 dias                                                                                                                                     |
| `exam_cost`, `exam_checked_at` | numa certificação: o preço do exame como aparece no site ("gratuito", "US$ 99") e a data em que foi conferido na página oficial; o site mostra os dois, porque preços e programas de exame grátis mudam |
| `verified`                     | `true` quando alguém confirmou que o link abre e é o material certo                                                                                                                                     |
| `note`                         | aparece no site: o que o material cobre, em uma ou duas frases                                                                                                                                          |
| `curation_note`                | interna: dúvidas em aberto, de onde veio a sugestão, o que falta conferir                                                                                                                               |
| `added`                        | data em que entrou no catálogo (YYYY-MM-DD); ordena "Mais recentes". Itens mais antigos não têm                                                                                                         |
| `featured`                     | escolha da curadoria para o carrossel de destaques da página inicial                                                                                                                                    |
| `via`                          | ids dos perfis que sugeriram o material; o perfil lista as próprias dicas                                                                                                                               |
| `skip`                         | ids de vídeos do YouTube da playlist que a lista de aulas esconde: introduções, trailers, duplicados, vídeos fora do tema                                                                               |

## Perfis em redes sociais

Perfis que dão dicas de estudo (Instagram, YouTube, TikTok) entram em `social/`, com `type: perfil no Instagram` e o
link do perfil. O Instagram não deixa ler os posts de um perfil sem login, então o catálogo não tenta copiar o
perfil: cada vídeo enviado é assistido, o material que ele sugere entra no catálogo com `via: [<perfil>]`, e a página
do perfil mostra essas dicas. Se o vídeo não mostra o link ("comente X que eu mando"), o material só entra quando o
endereço oficial aparecer.

## Documentários e palestras

Documentários e palestras entram em `documentaries/`, com `type: documentário` ou `type: palestra`, só quando uma
cópia gratuita vem de quem fez: o canal da produtora, o lançamento do próprio filme, o site do evento ou o Internet
Archive com a licença indicada. Filmes que só estão em streaming pago (Netflix, aluguel) ficam de fora, mesmo que
alguém tenha subido no YouTube. Eles não têm `subject`: um documentário sobre Python não é mais um curso de Python,
então nunca aparece como alternativa. O `build_data.py` pula a disciplina automática deste grupo.

## Duplicatas

Materiais duplicados não são apagados. Dois cursos da mesma disciplina aparecem como alternativas um do outro
("Outras fontes"); da mesma área de tema, como complementos. Assim, quem não se dá bem com um professor encontra
outro.

## Trilhas e etapas pendentes

Uma trilha cobre o curso inteiro, não só o que já existe no catálogo. Quando uma etapa ainda não tem material, ela
entra com `pending:` no lugar de `resource:`, o tema e um comentário sobre o que se procura:

```yaml
- pending: Interação humano-computador
  module: Software e dados
  comment: Falta uma disciplina de IHC completa, de preferência em português.
```

O site mostra a etapa como pendente na grade, na faixa e na lista, com um botão que abre o formulário de sugestão já
preenchido. Quando aparece um material, ele entra no catálogo e a etapa troca `pending:` por `resource:`.

Cada trilha cita em `sources` de onde vem a sequência de temas: currículos abertos (OSSU, MIT; Universidade Livre,
MIT; coding-interview-university, CC BY-SA 4.0), a lista free-programming-books (CC BY 4.0) e a documentação oficial
da linguagem. O roadmap.sh não é usado: a licença dele não permite reaproveitar o conteúdo fora do uso pessoal. Listas
sem licença (cs-video-courses, awesome-courses) e o currículo do freeCodeCamp (todos os direitos reservados) também
ficam de fora como fontes; os cursos para os quais elas apontam podem entrar um a um, pelo link oficial.

Os nomes das trilhas são curtos e diretos: "Programação do zero", "Ciência da Computação". Trilhas que reproduzem o
currículo da Universidade Livre terminam com "(UBL)".

## Fila do YouTube

`scripts/map_youtube.py` lista todas as playlists dos canais que já estão no catálogo. As que ainda não são materiais
aparecem no site como "a revisar" e não entram em trilhas. Para entrar no catálogo, alguém abre a playlist, confere
os critérios acima e escreve o YAML. A playlist conferida que não entra vai para `curation/rejected-playlists.yaml`,
só com o id e o motivo (`not_course`, `duplicate`, `low_reach`…), e sai da fila.

## Aulas

Cada vídeo de uma playlist é uma aula no site, na ordem da playlist, com a sua caixa "vista". Títulos e durações
vêm da API (`scripts/map_videos.py`) e nunca entram no catálogo. A curadoria só escreve quais vídeos esconder, em
`skip`:

```yaml
youtube_playlist: PLxxxxxxxx
skip: [dQw4w9WgXcQ]   # trailer do canal no começo da playlist
```

Um card de revisão pode apontar para a aula que ele cobre com `video` (o id de 11 caracteres do YouTube). O card fica
fora da revisão até a aula ser vista e vence no mesmo dia. Cards sem `video` funcionam como antes.

```yaml
- id: list-comprehension
  video: dQw4w9WgXcQ
  front: O que faz [x * 2 for x in xs]?
  back: Cria uma lista nova com cada elemento de xs multiplicado por 2.
```

## Notas

A nota descreve o conteúdo; não o elogia. Nada de contagem de estrelas (envelhece), nada de "excelente", "muito
usado" ou "referência". Se uma informação vem de uma fonte, a fonte vai em `curation_note`.
