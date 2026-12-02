# Planos e limites

[English](../plans.md) · Português

Um rascunho para depois do lançamento, ainda não construído. O lançamento tem só contas e doações. Preços e valores
abaixo são pontos de partida, para rever com dados reais de uso.

## Regras que não mudam

- Catálogo, trilhas, aulas e cards continuam gratuitos, com ou sem conta. Pagar nunca libera um vídeo nem uma lista
  de aulas: os termos da API do YouTube não deixam um site cobrar pelo acesso a conteúdo do YouTube, e isso iria
  contra o projeto.
- O que um plano vende é a IA (mais uso, escolha de modelo) e o site sem anúncios.
- Toda chamada à IA passa pelo nosso servidor. Nenhuma chave de provedor chega ao navegador.

## Faixas (rascunho)

| Faixa | Preço | Anúncios | Orçamento de IA por mês | Modelos |
| --- | --- | --- | --- | --- |
| Sem conta | grátis | sim | limite por endereço (`AI_PER_DAY`) | só DeepSeek |
| Conta | grátis | sim | US$ 0,25–0,50 | só DeepSeek |
| Apoiador | R$ 5 | não | US$ 0,50 | só DeepSeek |
| Plus | R$ 15–20 | não | US$ 3–5 | uma lista fechada, à escolha da pessoa |

Sobre os números:

- R$ 5 dá cerca de US$ 0,90 com o dólar a R$ 5,50. As taxas do pagamento (alguns por cento no cartão, menos no Pix), a
  taxa que o OpenRouter cobra na compra de créditos e o IOF do cartão internacional saem desse valor. Um orçamento de
  US$ 1 na faixa de R$ 5 dá prejuízo sempre que alguém usa tudo, então ela começa com US$ 0,50, ou o preço vai para
  R$ 7–10.
- Um orçamento em dólar acompanha o custo de cada modelo; um número de perguntas não. A página mostra a fração usada
  ("você usou 40% da IA deste mês"), não dólares.
- A lista do Plus é fechada e tem um teto de preço por modelo, para uma pergunta não gastar o mês.
- Os orçamentos mensais zeram no dia 1º (UTC), como os outros contadores.

## Como medir (sugestão)

Dois jeitos de limitar o gasto de cada pessoa:

1. **Medição no nosso servidor (recomendado).** Uma chave do OpenRouter, com limite mensal definido no OpenRouter
   como trava final. Cada resposta vem com o custo (`usage` na resposta); o servidor soma ao mês da pessoa no SQLite
   e recusa novas chamadas quando o orçamento acaba. Uma chave só para proteger, o orçamento vale para qualquer modelo
   e o site mostra quanto falta.
2. **Uma chave do OpenRouter por conta.** O OpenRouter cria chaves pela API de gerenciamento, cada uma com `limit` em
   dólar e `limit_reset` (diário, semanal, mensal). Ele garante o teto mesmo se o nosso código errar, mas são milhares
   de chaves para criar, guardar cifradas, trocar e apagar com a conta. Só vale se cada pessoa um dia chamar o
   provedor com a própria chave, o que o projeto não prevê.

Começar pelo 1. Manter o teto diário geral (`AI_DAILY_CAP`) e o limite mensal no OpenRouter como últimas travas.

## Várias contas para ganhar mais IA grátis

Um orçamento grátis convida a abrir várias contas. Em ordem, do menos ao mais invasivo:

- Já existe: só entra e-mail confirmado, uma conta por e-mail, um teto diário geral, e a IA grátis contada por conta
  e por endereço ao mesmo tempo, então uma segunda conta na mesma conexão divide o limite do endereço.
- Manter o orçamento grátis pequeno, para que criar contas não compense; o orçamento de verdade fica nas faixas pagas.
- Conta nova ganha o orçamento grátis depois de alguns dias, ou depois de algum estudo (aulas vistas, anotações).
- O GitHub informa a data de criação da conta: uma conta criada há minutos pode esperar pelo orçamento.
- Cloudflare Turnstile no login, se aparecerem robôs. Pede mudar a CSP para o script e o frame dele.
- Evitar impressão digital do aparelho ("assinatura de rastreio"): pela LGPD é dado pessoal, precisa de base legal e
  de uma linha na política de privacidade, e atrapalha quem divide computador (escolas, bibliotecas). As faixas pagas
  não precisam de nada disso: o pagamento já liga a conta a uma pessoa.

## O que vai para o git e o que fica no ambiente

O código é aberto, então as regras são públicas: como os logins se ligam, como os limites contam. A segurança não
depende de esconder uma regra. O que nunca vai para o git: chaves e segredos do OAuth, os números que ajustam os
limites contra abuso (`AI_*`, que já vêm do ambiente) e a lista de administradores. Tudo isso fica no `.env` do
servidor.

## Painel de administração (ideia)

- **Quem.** E-mails em `ADMIN_EMAILS` (ambiente, não git) e, se quiser, um domínio do Google Workspace em
  `ADMIN_GOOGLE_DOMAIN`. Só valem quando o login prova o endereço agora: Google, para um Gmail ou pelo `hd` do
  domínio. Um e-mail confirmado no GitHub pode ser antigo ou reaproveitado. Conferir se alguém é membro de uma
  organização do GitHub obrigaria todo mundo a liberar `read:org` no login. A conferência roda a cada pedido, então
  tirar um e-mail e reiniciar acaba com o acesso da pessoa.
- **O que mostra.** Só totais: contas, logins por dia, sessões ativas, perguntas à IA hoje contra os limites, o gasto
  de IA do mês. Nunca mostra anotações, progresso ou cards de ninguém. A LGPD pede o mínimo, e cuidar do site não
  precisa deles.
- **O que gerencia.** Encerrar as sessões de alguém, excluir uma conta a pedido, bloquear uma conta na IA, ligar ou
  desligar a IA, mudar limites.
- **Configurações e `.env`.** Limites e chaves liga/desliga que devem mudar sem novo deploy ficam numa tabela
  `settings`, editável por um administrador, com os valores do ambiente como padrão. Chaves, segredos e `PUBLIC_URL`
  ficam só no `.env`, nunca aparecem nem mudam pela web: senão uma sessão de administrador roubada entregaria as
  chaves. Toda mudança de administrador vai para um registro (quem, quando, antes e depois).
- **Proteção.** As rotas de administração recusam pedidos de outros sites, pedem um login das últimas 12 horas e
  respondem 404 para qualquer outra pessoa.

## Anúncios

- Só depois de ter tráfego de busca, com aviso de cookies antes do script de anúncio (LGPD) e a CSP aberta só para o
  domínio do anúncio.
- Nunca dentro ou por cima do player, nem de um jeito que esconda os anúncios do próprio YouTube. O começo mais seguro
  é anunciar só em páginas sem player (listas do catálogo, páginas de trilha e de disciplina) e conferir as políticas
  para desenvolvedores do YouTube sobre anúncios perto de conteúdo do YouTube antes de pôr algum na página da aula.

## Pagamentos

Mercado Pago ou Stripe, com Pix. Os dados do cartão ficam no provedor. Antes de cobrar: CNPJ, nota fiscal, o Código de
Defesa do Consumidor (arrependimento em 7 dias, cancelar tão fácil quanto assinar) e o decreto do comércio eletrônico
(nome, CNPJ e contato no site). A lista completa está no [TODO.md](../../TODO.md).

## A conferir antes de cobrar

- O texto atual das políticas para desenvolvedores da API do YouTube sobre monetização: anúncios em páginas com
  conteúdo do YouTube, o "valor independente" do site e assinaturas. O formulário de auditoria da API do YouTube
  pergunta se o app cobra dos usuários e se vende anúncios junto do player, então um plano pago pode levar a uma
  revisão de conformidade.
- OpenRouter: a taxa na compra de créditos, o limite mensal da chave principal e como o custo volta em cada resposta.
