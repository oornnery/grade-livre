# Grade Livre

[English](README.md) · Português

Curadoria de cursos livres do YouTube, de universidades e professores, em trilhas de estudo.

Cursos completos que USP, Unicamp, Univesp, UFMG, MIT, Stanford e outras publicaram no YouTube, separados por disciplina
e em trilhas, com cards de repetição espaçada; livros abertos, repositórios e plataformas entram como complemento. O site só indexa: cada item leva à página original e nada é baixado. O catálogo inteiro
é texto neste repositório, e qualquer pessoa pode sugerir um material ou uma mudança por uma issue.

|                     |                                                                                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------- |
| Materiais           | Mais de 1.000: disciplinas, cursos, repositórios, plataformas de prática, livros e perfis que dão dicas |
| Disciplinas         | 92, cada uma com várias fontes                                                                          |
| Trilhas             | Mais de 40, de "Programação do zero" a Ruby, algumas com etapas ainda sem material                      |
| Cards de revisão    | 107, em 12 baralhos, exportáveis para o Anki                                                            |
| Playlists a revisar | encontradas nos canais pela API do YouTube, à espera de curadoria                                       |

`uv run task validate` mostra os números atuais.

![A página inicial](web/public/link-preview.png)

<p>
  <img src="docs/screenshots/trail-dark.png" alt="Uma trilha, com a grade de módulos" width="49%">
  <img src="docs/screenshots/resource-light.png" alt="A página de uma disciplina" width="49%">
</p>
<p>
  <img src="docs/screenshots/map-dark.png" alt="O mapa de disciplinas" width="49%">
  <img src="docs/screenshots/phone-home.png" alt="A página inicial no celular" width="24%">
  <img src="docs/screenshots/phone-review.png" alt="Revisão de cards no celular" width="24%">
</p>

## Rodar

Precisa do [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run task dev        # http://127.0.0.1:8000
uv run task check      # o que a CI roda
```

Ou só com Docker: `docker compose -f docker/compose.dev.yml up --build`.

## Como é feito

O catálogo é YAML validado por JSON Schema. Um script gera os dados do site, e um app FastAPI mínimo serve a página
com uma CSP estrita. O progresso fica no navegador, ou numa conta quando o login está ligado (Google ou GitHub,
SQLite). A CI publica a imagem de produção no GHCR. O Astro já gera uma página estática e indexável por disciplina,
trilha e material, ao lado da página única (`uv run task web`); a próxima versão leva o resto da interface para o
Astro e coloca login e progresso numa API FastAPI.

## Documentação

| Documento                                    | O que tem                                                                 |
| -------------------------------------------- | ------------------------------------------------------------------------- |
| [Arquitetura](docs/pt-BR/architecture.md)    | o caminho dos dados e de uma requisição, o código, a próxima versão       |
| [Catálogo](docs/pt-BR/catalog.md)            | o que entra, os campos, duplicatas, a fila do YouTube                     |
| [Desenvolvimento](docs/pt-BR/development.md) | tarefas, scripts do YouTube, como mudar a interface                       |
| [Design](docs/pt-BR/design.md)               | cores, tipografia, a grade, regras de texto                               |
| [Segurança](docs/pt-BR/security.md)          | o que está implementado; regras em [SECURITY.pt-BR.md](SECURITY.pt-BR.md) |
| [Decisões](docs/pt-BR/decisions.md)          | stack, nomes, fontes, regras                                              |
| [TODO](TODO.md)                              | o que ficou para depois                                                   |

## Contribuir

Sugira um material, ajuste uma trilha ou proponha cards pelos formulários de issue. Para mudar o catálogo
diretamente, veja [CONTRIBUTING.pt-BR.md](CONTRIBUTING.pt-BR.md).

## Licença

O código está sob a [licença MIT](LICENSE). Os dados do catálogo (`catalog/`, `trails/`, `decks/`) estão sob a
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt-br): credite o Grade Livre com um link para este repositório. Os
materiais indexados pertencem aos seus autores e instituições; as listas abertas que as sequências das trilhas seguem
estão creditadas no campo `sources` de cada trilha e na página "Fontes" do site.
