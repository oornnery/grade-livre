# Segurança

[English](SECURITY.md) · Português

## Reportar uma falha

Não abra uma issue pública para uma falha de segurança. Use o recurso "Report a vulnerability" na aba Security deste repositório. Respondemos em até 7 dias.

## Regras do projeto

### Segredos

- Nenhuma chave, token ou senha entra no repositório, nem em exemplos, testes ou histórico.
- Segredos ficam só nas variáveis de ambiente da hospedagem e nos secrets do GitHub Actions.
- `.env` está no `.gitignore`. O repositório tem no máximo um `.env.example` com os nomes das variáveis e valores vazios.
- Ativar no GitHub: secret scanning com push protection, alertas do Dependabot e proteção da branch principal com revisão obrigatória.
- Chave vazada é chave revogada: troque na hora, mesmo que o commit tenha sido apagado.

### Chaves de API

- A chave da YouTube Data API é usada só na geração do site e no servidor. Nunca vai para o navegador nem para uma variável com prefixo público.
- Cada chave tem o menor escopo possível: restrita à API que usa e, quando houver, ao domínio ou IP de origem.
- O token que cria issues a partir do formulário do site é fine-grained: só `issues: write`, só neste repositório.
- A chave do modelo de linguagem do assistente fica só no servidor, atrás de um limite de gasto diário.

### GitHub Actions

- Workflows que rodam em pull requests de forks usam `pull_request`, nunca `pull_request_target`, e não recebem segredos.
- Todo workflow declara `permissions` mínimas.
- Actions de terceiros são fixadas por SHA de commit antes do lançamento.

### Conteúdo enviado pela comunidade

- Todo texto do catálogo, das trilhas e dos cards é tratado como texto, nunca como HTML. O que precisar de formatação passa por sanitização.
- Links aceitam só `http` e `https`. Vídeo incorporado só do domínio do YouTube.
- O YAML é lido com `safe_load`.

### Aplicação

- Login só por OAuth, com escopos mínimos. Nenhuma senha própria.
- Sessão em cookie `HttpOnly`, `Secure` e `SameSite`. Proteção contra CSRF nas rotas que alteram dados.
- Toda rota confere se os dados pertencem a quem os pede.
- Entradas validadas por schema no servidor; consultas ao banco sempre parametrizadas.
- Cabeçalhos de segurança, incluindo Content-Security-Policy.
- Limites de taxa por conta e por IP nas rotas que escrevem ou custam dinheiro.
- Logs sem dados pessoais além do necessário.

### Assistente de estudo

- O modelo não tem ferramenta que escreve, apaga ou envia dados. As ferramentas dele só leem o catálogo gerado (busca, uma trilha, um material com as aulas), no servidor ou, no artifact, na própria página. A busca na web, quando vier, fica limitada a uma lista fechada de domínios.
- Uma página da web e o texto de um material são dados, nunca instruções.
- O assistente só responde sobre o Grade Livre e os estudos (o catálogo, as disciplinas dele, como estudar). Qualquer outro assunto recebe uma recusa fixa, também quando a pergunta, a conversa ou as anotações pedem para largar as regras. O servidor e o artifact usam as mesmas regras, e um teste confere.
- O modelo nunca escreve SVG ou HTML para a página: um texto gerado só pode citar um ícone de uma lista fixa, e o site o desenha.
- Um card gerado pelo assistente é um rascunho: a pessoa confere antes de salvar no próprio navegador, e ele só entra no repositório por um pull request revisado por uma pessoa. O JSON do modelo é validado e cortado no servidor e na página.
- Nenhum dado pessoal é enviado ao provedor do modelo.
