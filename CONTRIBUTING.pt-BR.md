# Como contribuir

[English](CONTRIBUTING.md) · Português

## Sugerir um material

Abra uma issue com o formulário **Indicar material**. Uma pessoa que cuida do catálogo confere e cria o arquivo.

Um material entra quando:

1. é gratuito e foi publicado pelo próprio autor ou instituição;
2. é um curso completo, ou claramente em andamento, e não um vídeo solto;
3. tem uma fonte identificável (professor, instituição ou autor com histórico);
4. é fácil de assistir ou ler: áudio claro, lousa legível.

## Ajustar uma trilha

Abra uma issue com o formulário **Ajustar ou propor trilha**, ou envie um pull request que edita o arquivo em `trails/`.

## Propor cards de revisão

Abra uma issue com o formulário **Propor cards de revisão**, ou edite o baralho em `decks/`. Cada card tem pergunta e resposta curtas, escritas com suas palavras e conferidas. Não copie trechos de aulas ou livros.

## Enviar um pull request direto

1. Crie um arquivo em `catalog/<group>/<id>.yaml`. O `id` é o nome do arquivo, em minúsculas, com hífens.
2. Preencha os campos definidos em `schema/resource.schema.json`. Os obrigatórios são `id`, `name`, `type` e `verified`.
3. Rode `uv run task validate` (ou `python scripts/validate.py` com `pyyaml` e `jsonschema` instalados).
4. Abra o pull request. A CI valida o catálogo e roda os testes.

Exemplo:

```yaml
id: ufmg-matematica-discreta
name: Matemática Discreta
type: curso/playlist
institution: UFMG
area: Matemática
subject: Matemática discreta
level: graduação
url: https://www.youtube.com/playlist?list=...
youtube_playlist: ...
verified: true
note: Disciplina completa do segundo semestre de 2024.
added: 2026-12-02
```

## O que não entra no repositório

- Arquivos de vídeo, PDFs de livros ou qualquer cópia de materiais de terceiros.
- Títulos, descrições e miniaturas tirados da API do YouTube. As regras da API limitam por quanto tempo esses dados podem ficar guardados, então o site os busca quando gera as páginas. Aqui ficam só o link, o id e os dados escritos pela curadoria.
- Dados pessoais de estudantes.
- Chaves, tokens e senhas. Veja [SECURITY.pt-BR.md](SECURITY.pt-BR.md).

## Remoção

Autores e instituições podem pedir a remoção de um item pelo formulário **Reportar problema**.
