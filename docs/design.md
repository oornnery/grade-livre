# Design

English · [Português](pt-BR/design.md)

The reference is the curriculum grid (grade curricular), drawn with the shadcn/ui look: quiet neutrals and one color per meaning.

## Principles

- Style follows shadcn/ui: neutral zinc surfaces, 1px borders, 8–10px radius, near-black primary buttons, almost
  invisible shadows. Color is reserved for meaning: green for the brand and for progress, amber for pending, rose for
  likes.
- The piece that stands out is the trail: on cards, one segment per step; on the trail's page, the grid drawn as a
  course flowchart. Solid is required, dashed is elective, green is done, amber is pending.
- Cards for things that open (trails, featured items, catalog sections); long result lists are rows.
- The home page: search with filters, the catalog in six rows, featured carousel, trails, subjects.

## Color

| Token         | Light     | Dark      | Use                                      |
| ------------- | --------- | --------- | ---------------------------------------- |
| `--bg`        | `#ffffff` | `#09090b` | background, inputs, outline buttons      |
| `--surface`   | `#ffffff` | `#0f0f11` | cards, panels                            |
| `--surface-2` | `#f4f4f5` | `#1c1c1f` | hover, secondary badges, muted blocks    |
| `--fg`        | `#09090b` | `#fafafa` | text, required steps                     |
| `--muted`     | `#71717a` | `#a1a1aa` | secondary text                           |
| `--line`      | `#e4e4e7` | `#27272a` | borders                                  |
| `--accent`    | `#18181b` | `#fafafa` | primary buttons, active chips            |
| `--brand`     | `#16a34a` | `#22c55e` | logo, progress, done                     |
| `--warn`      | `#b45309` | `#f59e0b` | pending, "não verificado" (not verified) |
| `--like`      | `#e11d48` | `#fb7185` | likes                                    |

The values live in `design/tokens.json` (also area colors, shadows, fonts, radius, control heights);
`tests/test_tokens.py` fails if the `:root` blocks of `site/index.html` differ.

The current menu item only changes to `--fg`. The 13 area colors (`--g1`…`--g13`) are only for the map.

## Type

Geist everywhere, weights 400, 500 and 600. Geist Mono for counts, codes (MC202, 6.006), step meta and issue text.

| Use        | Size                               | Weight  |
| ---------- | ---------------------------------- | ------- |
| Home title | 30–46 px, fluid, tracking −0.035em | 600     |
| Page title | 28–40 px, fluid                    | 600     |
| Section    | 20 px                              | 600     |
| Card title | 15–16 px                           | 500–600 |
| Body       | 14 px, line height 1.55            | 400     |

Controls use three heights: 32, 36 and 40 px.

## Components

- **Grid** (`trailGrid`), on the page of a trail with more than one module: one numbered column per module; one box per step with code, subject and institution.
  On a phone the columns scroll sideways, one at a time.
- **Map** (`viewMap`), two tabs. "Grade" (`gradeView`, the default): per area, the study-order chains (`SEQ`) left to
  right with arrows, one `.gcard` per subject (1px border, name, option count, a state tag); a chain that reaches a subject
  already placed ends in "segue em X"; the area's subjects with no order yet follow in a grid. "Rede" (`drawMap`, d3):
  the network, each area pulled to its own spot (the largest in the middle), arrows on the study order, names by zoom
  (the largest always, more from 0.9x, all from 1.8x). Both show progress: on the grid, tags "Concluída" (green),
  "Estudando" (neutral, with a green bar) and "Próxima" (amber: the subject after a done one, not begun); on the
  network, rings in the same colors. On a phone the area filter folds under
  "Áreas". `#map-<trail>` highlights a trail's subjects and dims the rest; the trail page links to it from "No mapa",
  with the subjects that come before and after the trail.
- **Strip** (`trailCard`): one segment per trail step, with the same convention as the grid. A step started lesson
  by lesson fills its segment in green from the left, by the share of lessons watched. The grid box of such a step
  gets a thin green line at the bottom, and the step on the trail page shows "12/40 aulas", a small bar and
  "Continuar: aula 13" (continue: lesson 13).
- **Lessons** (`lessonsBlock`), on a resource page with a mapped playlist: the "Aulas" (lessons) block under the
  player, with "12 de 40 aulas · 3 h 20 de 14 h", a bar, a "Próxima aula" (next lesson) button and the list: number,
  title, duration in Geist Mono (1:02:05, 25:00), a card count badge when cards point to the lesson, and a "vista"
  (watched) checkbox. The list scrolls inside the block after about 34 rem. On the site a lesson plays in the
  privacy-enhanced player in the "Assistir" block; in the artifact it opens on YouTube in a new tab. The static
  resource page (`web/`) has the same list without progress or checkboxes: number, title, duration, each linking to
  the lesson page in the app.
- **Entry list**: link + one line of description, separated by a thin line.
- **Search with filters** (`finder`): search field and "Filtros" (filters) button side by side; the panel opens below,
  closed by default, with the number of active filters on the button. The same on every list and on the Explore page.
- **Home search**: the same block with Explore's filters (type, area, level, translation, sort, verified only).
  Filters picked there are applied when the search is sent and carry over to Explore. The area chips under the search
  were removed.
- **Footer**: name and one sentence, catalog links, project links (with the repository on GitHub, "Privacidade" and "Termos de uso"), maintainer (with
  takedown request) and the line saying the resources belong to their authors. Two columns on a phone, four on a computer.
- **Carousel** (`carousel`): four cards per row on a computer, two on a tablet, one and a peek of the next on a
  phone, with previous/next buttons; subject badge, name on one line, institution, two-line note, language and
  "Conferido" badges.
- **Lesson page** (`#lesson-<resource>~<video>`): player on top (the privacy-enhanced YouTube player on the site; a
  "Assistir no YouTube" card inside the artifact, where iframes are blocked), title, previous / "Marcar como vista" /
  next, notes saved as you type, "Gerar com IA" (notes, summary, a command sheet (table of
  command, what it does and example, plus flow and tips), a revision sheet drawn as a card grid with the central idea, blocks, commands, a checklist and a tip, mind map drawn as a tree, exercises, glossary, and on English courses a pronunciation list with YouGlish links; shown on the page, saved into the notes on request; "Me teste" and "Perguntar" open the
  assistant), the lesson's cards (the AI can draft some; the person removes
  what is wrong and saves them in "Meus cards", a deck kept in the account), and the course's lessons on
  the side (below on a phone). The course page opens with a "Continuar: aula N" card; the playlist is only a link.
- **Trail page, "Gerar com IA"**: a skills map (goal, groups, areas, skills, drawn as a tree), a checklist of 15 to 20 things to master
  (saved in the account and ticked one by one) and a weekly study plan
  that links the trail's own steps. Generated texts may name an icon from a fixed set (`[cloud]`, `[terminal]`…); the
  site draws its own SVG for it, the model never writes SVG.
- **Course page, "Gerar com IA"** (courses with mapped lessons): a course outline in parts, with lesson ranges, and a
  weekly plan that links each lesson.
- **Deck page**: review, all the cards, and "Baixar para o Anki": a text file Anki imports as is (tab separated,
  with the deck name), for any deck, "Meus cards" included.
- **Assistant panel** (`aipanel`): "Perguntar" in the top bar, a round button above the tab bar on phones. Opens on
  the right (full screen on a phone; on wide screens the page makes room for it), shows what page it is about
  ("Nesta página: …"), suggestions for that page when empty, the conversation, and a field where Enter sends.
  Answers stream in; catalog links in them open the resource. On a lesson, an answer can be copied to the notes.

## Text

Short, direct, no slogans. Each sentence states one fact. Titles are one or two plain words ("Certificações", not
"Certificações gratuitas e baratas"). No hype words (incrível, completo, melhor, imperdível) and no jargon such as
"com curadoria". No bold label in the middle of a sentence, no all caps in
labels, no "Do X ao Y" (from X to Y) in series. A button says what happens ("Salvar trilha", save trail; "Abrir
plataforma", open platform). An error says what happened and what to do.
