# Pesquisa de mercado e viabilidade: um agregador brasileiro de cursos universitários gratuitos no YouTube

[English](../market-research.md) · Português

Data da pesquisa: 02/12/2026.

## Como ler este relatório

- **Método:** só busca na web (WebSearch). A leitura direta de páginas (WebFetch) foi bloqueada pela rede da sessão para `developers.google.com`, `www.youtube.com`, `support.google.com` e `www.classcentral.com`.
- **Consequência:** os trechos das políticas do YouTube vêm de resumos e trechos das páginas oficiais, não da leitura completa. As frases citadas em inglês são o texto que os trechos retornaram; confira a redação exata antes de citá-las em um documento jurídico.
- **Marcadores:** [CONFIRMADO] = fonte primária ou várias fontes coerentes. [PARCIAL] = fonte secundária, trecho ou dado sem data. [NÃO CONFIRMADO] = não consegui verificar.
- Para fechar as lacunas, esses quatro domínios precisam ser liberados nas configurações de rede da sessão.

---

## 1. Concorrentes e análogos

### Resposta curta

Não encontrei nenhum produto no ar que faça exatamente isto para universidades brasileiras: um catálogo entre instituições, com trilhas, progresso e comunidade, sobre vídeos do YouTube. [PARCIAL: três buscas específicas, incluindo GitHub e TabNews, sem resultado; ausência de evidência, não prova de que não exista.]

Os mais próximos são:

- **Veduca**, que começou em 2012 justamente como agregador de aulas universitárias e mudou para cursos próprios com certificado pago.
- **Universidade Livre**, que é uma grade em um README do GitHub, sem produto, sem progresso e só com computação e matemática.
- **Portais institucionais** (Canal USP, e-Aulas, UNIVESP, e-Unicamp), cada um limitado à própria instituição.

### Tabela comparativa

| Produto | O que faz | Modelo de negócio | Lacuna em relação à ideia |
|---|---|---|---|
| **Class Central** | Buscador e catálogo de MOOCs e cursos online (mais de 250 mil cursos, segundo um artigo do fundador no freeCodeCamp), com avaliações e a newsletter "The Report" | Anúncios e links de afiliado ("Class Central makes money through advertising and affiliate links") | Em inglês; foco em MOOCs de plataformas, quase nenhuma aula de universidade brasileira; sem trilhas curriculares em português |
| **roadmap.sh** | Roadmaps visuais para carreiras de tecnologia, progresso por nó, tutor de IA (desde 2025) | Freemium: Pro por cerca de US$ 10/mês, plano para equipes, patrocínios. A página oficial cita 3,2 milhões de "active learners"; cerca de 371 mil estrelas no GitHub [PARCIAL, números autodeclarados ou de agregadores] | Só tecnologia; aponta para links soltos, não para disciplinas universitárias completas; em inglês |
| **OSSU** | Grade de Ciência da Computação montada com cursos gratuitos, em um README do GitHub (cerca de 210 mil estrelas em nov. 2026) | Nenhum (voluntário) | Sem produto e sem progresso integrado; em inglês; depende de MOOCs que vêm fechando o acesso gratuito |
| **Universidade Livre** | Versão brasileira da OSSU para computação e matemática, com conteúdo em português, boa parte no YouTube; cerca de 19.900 estrelas (abr. 2026); comunidade no Discord | Nenhum (voluntário) | O análogo mais próximo em conteúdo, mas é uma lista: sem catálogo navegável, sem progresso, links que quebram (há issues sobre cursos retirados do ar), só duas áreas |
| **Veduca** | Começou agregando aulas da USP, Unicamp, Unesp, MIT e outras; hoje oferece cursos próprios e de parceiros (cerca de 51 gratuitos) | Certificado pago opcional (R$ 49 a R$ 59,90, conforme a fonte); MBAs atuais [NÃO CONFIRMADO] | Deixou de ser um agregador amplo; catálogo pequeno; sem trilhas e sem comunidade |
| **e-Aulas USP** | Portal próprio da USP, cerca de 1.400 horas de vídeo, navegação por área, unidade e curso | Público | Só USP; player próprio; algumas disciplinas exigem login institucional; licenças variam por vídeo |
| **Canal USP ("Aulas USP")** | Playlists de mais de 30 disciplinas de graduação e pós-graduação no YouTube | Público | Só playlists do YouTube; sem trilha e sem progresso |
| **UNIVESP (Univesp TV)** | Videoaulas das disciplinas das suas graduações EAD; o maior acervo universitário brasileiro no YouTube (cerca de 16 mil vídeos) | Público (Estado de São Paulo) | Organizado por canal e playlist, difícil de navegar como grade |
| **e-Unicamp, Unesp Aberta** | Portais de conteúdo aberto de cada universidade | Público | Catálogos isolados, pouco atualizados [PARCIAL: fontes antigas] |
| **Khan Academy BR** | Exercícios e vídeos próprios, com foco na educação básica; parceria com a Fundação Lemann e redes estaduais (PR, CE) | Sem fins lucrativos: doações (receita global entre US$ 117 e 128 milhões no ano letivo 2024-25, conforme a fonte) e Khanmigo pago (US$ 4/mês) | Quase nada no nível superior; conteúdo próprio, não curadoria |
| **Coursera** | MOOCs com certificado; concluiu a fusão com a Udemy em 11/05/2026 (cerca de 290 milhões de estudantes somados, segundo o Inside Higher Ed) | Assinatura, certificados, graduações, B2B | Pago ou com acesso gratuito limitado; pouco conteúdo de universidades brasileiras (a USP tem alguns cursos) |
| **edX (2U)** | MOOCs; modo ouvinte gratuito com prazo, certificado pago | Certificados, programas, graduações | Paywall crescente; situação depois da recuperação judicial da 2U [NÃO CONFIRMADO] |
| **MOOC.org** | Projeto do Google com o edX de 2013; hoje só um site informativo sobre MOOCs que manda os visitantes para o edX | Geração de leads para o edX | Não é concorrente |
| **Alison** | Mais de 6 mil cursos gratuitos com certificação CPD; 8,5 milhões de novos estudantes em 2025 | Anúncios e certificados pagos [PARCIAL], LMS premium para empresas, serviço de recrutamento anunciado para 2026 | Cursos profissionalizantes curtos, não disciplinas universitárias |
| **Kultivi** | Cerca de 250 cursos gratuitos próprios (idiomas, OAB, concursos, Enem); mais de 5,2 milhões de alunos cadastrados | Anúncios e assinatura Kultivi+ (sem anúncios); já usou o Apoia.se | Conteúdo próprio, não universitário |
| **Curso em Vídeo** | Cursos de programação do Prof. Gustavo Guanabara; site próprio e YouTube (cerca de 2,5 milhões de inscritos em maio 2025) | Anúncios, patrocínios, certificados [PARCIAL] | Um único criador, só tecnologia |
| **Descomplica / Me Salva** | Cursinho para o Enem e reforço; o Descomplica também oferece graduação e pós | Assinatura: Descomplica a partir de cerca de R$ 49,90/mês em planos de 6 a 18 meses. O Me Salva foi comprado pela Arco em 2021; preço atual [NÃO CONFIRMADO] | Conteúdo próprio e pago; mostra disposição a pagar por preparação para o vestibular, não por ensino superior aberto |
| **YouTube Cursos** | Recurso nativo de cursos do YouTube; no Brasil desde 2023; em 2025, 15 cursos gratuitos da Vitru (Uniasselvi/UniCesumar) | Anúncios do YouTube ou cursos pagos | O concorrente potencial mais perigoso: o próprio YouTube já organiza cursos, mas por canal, sem grade entre instituições |

### A lacuna que a ideia preenche

Curadoria entre instituições, em português, de disciplinas completas, organizadas como grade, com progresso. É uma "Universidade Livre com produto" ou "um Class Central para aulas universitárias brasileiras no YouTube".

### Fontes

- Class Central: https://classcentral.com/about · https://www.freecodecamp.org/news/most-popular-free-online-courses/
- roadmap.sh: https://roadmap.sh/premium · https://bestproductivityresources.com/resources/roadmap-sh
- OSSU: https://www.star-history.com/ossu/computer-science
- Universidade Livre: https://star-history.com/universidade-livre/ciencia-da-computacao · https://ossinsight.io/analyze/Universidade-Livre/ciencia-da-computacao
- Veduca: https://catracalivre.com.br/educacao/veduca-lanca-cursos-gratuitos-dublados-por-inteligencia-artificial/ · https://www.educamaisbrasil.com.br/educacao/noticias/veduca-oferece-cursos-online-com-certificado
- USP: https://www5.usp.br/ensino/cursos-on-line/ · https://conectaprofessores.com/2025/09/30/usp-oferece-mais-de-1-400-horas-de-conteudo-gratuito-em-5-plataformas-digitais/ · https://www.cnnbrasil.com.br/educacao/5-plataformas-que-oferecem-cursos-gratuitos-e-on-line-da-usp/
- Unicamp: https://porvir.org/unicamp-lanca-site-videoaulas-gratuitas/
- Khan Academy: https://annualreport.khanacademy.org/ · https://blog.khanacademy.org/bringing-the-future-of-education-to-brazil-with-khan-academy-and-khanmigo/ · https://exame.com/bussola/khan-academy-firma-parceria-com-parana-e-ceara/amp
- Coursera/Udemy: https://www.insidehighered.com/news/quick-takes/2026/05/14/coursera-udemy-complete-their-merger · https://www.classcentral.com/report/coursera-udemy-merger-complete/
- edX: https://onlinecerthub.com/edx-free-courses/
- MOOC.org: https://www.mooc.org/about-moocs · https://www.chronicle.com/blogs/wiredcampus/google-and-edx-create-a-mooc-site-for-the-rest-of-us
- Alison: https://alison.com/press-room/learner-achievements-&-milestones/over-85-million-new-learners-signed-up-on-alison-in-2025-as-the-world-of-work-rapidly-changes
- Kultivi: https://jornaldobras.com.br/noticia/125598/kultivi-lanca-nova-plataforma-e-reforca-modelo-de-educacao-gratuita-para-milhoes-de-estudantes · https://kultivi.com/blog/como-assinar-o-plano-kultivi
- Curso em Vídeo: https://vidiq.com/youtube-stats/channel/UCrWvhVmt0Qac3HgsjQK62FQ
- Descomplica: https://estude.org/noticias/descomplica-cursinho-online-enem-2026-preparacao-aulas-ao-vivo-planos-mensais/ · Me Salva: https://www.cbinsights.com/company/me-salva/alternatives-competitors
- YouTube Cursos: https://blog.youtube/intl/pt-br/news-and-events/a-ferramenta-de-cursos-chegou-no-youtube-conheca-15-cursos-que-voce-pode-fazer-a-partir-de-hoje/ · https://blog.youtube/intl/pt-br/news-and-events/cursos-de-formacao-profissionalizante-no-youtube/

---

## 2. YouTube: Termos da API, Políticas para Desenvolvedores, cota e monetização

### Documentos aplicáveis

- YouTube API Services Terms of Service
- Developer Policies: https://developers.google.com/youtube/terms/developer-policies
- Guia de conformidade: https://developers.google.com/youtube/terms/developer-policies-guide
- Required Minimum Functionality: https://developers.google.com/youtube/terms/required-minimum-functionality
- Termos de Serviço gerais do YouTube: https://www.youtube.com/t/terms

O player incorporado (IFrame Player API) também é um "YouTube API Service". Então um site que só incorpora vídeos, sem usar a Data API, também está sujeito a essas políticas.

### O que é permitido

- **Incorporar o player oficial** no próprio site, inclusive em um site com anúncios: "Ad-enabled API Clients, such as an ad-enabled blog or website, are permitted", sujeito à restrição da seção III.G.1.d (abaixo). [CONFIRMADO via trecho da página oficial]
- **Mostrar a própria marca** no site, seguindo as Branding Guidelines e sem interferir na reprodução nem nas marcas do YouTube. [CONFIRMADO]
- **Usar a Data API** para ler metadados públicos (títulos, playlists, duração) e exibi-los. [CONFIRMADO]

### O que é proibido ou condicionado

1. **Cobrar para assistir.** "API Clients must not charge users to watch content in an embedded YouTube player" (seção III.F). Também é proibido fazer a reprodução depender de qualquer ação além de apertar o play ("must not otherwise gate access to a video") e incentivar, recompensar ou pagar usuários para assistir. [CONFIRMADO via trecho oficial]
   - Efeito: uma assinatura não pode ser a chave para assistir às aulas.
   - Efeito: pontos, XP ou prêmios dados por assistir a um vídeo são arriscados. Ligue a gamificação a exercícios, anotações e marcos da trilha.
2. **Anúncios e patrocínios dentro do player.** Vender publicidade, patrocínio ou promoção "placed on or within" o conteúdo ou o player exige aprovação prévia por escrito do YouTube (III.G). [CONFIRMADO via trecho oficial]
3. **Anúncios na página.** Vender anúncios em uma página que contém dados da API só é permitido se a mesma página tiver outro conteúdo, não obtido do YouTube, com "enough independent value to justify such sales if the YouTube API Data were removed" (III.G.1.d). [CONFIRMADO via trecho oficial]
   - Os Termos de Serviço gerais têm uma regra equivalente: proíbem usar o serviço para vender anúncios "on, around, or within the Service or Content". Versões regionais estendem isso a páginas que só contêm conteúdo do YouTube ou em que ele é a base principal da venda. [PARCIAL: redação exata da versão brasileira não verificada]
   - Efeito: uma página que é só o player cercado de banners viola a regra. Uma página com ementa, anotações, exercícios, discussão e trilha próprios tem defesa.
4. **Anúncios do YouTube.** Não bloquear, modificar nem substituir os anúncios que o YouTube mostra no player (III.I.5). [CONFIRMADO]
5. **Player.** Não modificar, sobrepor, esconder nem desativar funções, links ou a marca do player; não aninhar o player em uma cadeia de iframes para contornar as políticas (III.I.21, regra de 2022); autoplay só quando mais da metade do player estiver visível. O título e a miniatura devem aparecer sem alteração. [CONFIRMADO via trechos oficiais]
   - Tamanho mínimo do player de 200×200 px, proibição de reprodução em segundo plano e proibição de separar áudio e vídeo: estão na Required Minimum Functionality, pelo que eu já sabia. [NÃO CONFIRMADO nesta sessão]
6. **Download.** É proibido baixar, copiar ou oferecer acesso offline ao conteúdo; os Termos de Serviço gerais proíbem acessar o conteúdo por qualquer meio que não seja o player ou outro meio autorizado. [PARCIAL: regra conhecida, trecho não reaberto]
7. **Armazenamento e cache (III.E.4).** Dados não autorizados pelo usuário (metadados públicos) só podem ser guardados temporariamente, por no máximo 30 dias corridos; depois disso precisam ser apagados ou atualizados ("After 30 calendar days, the API Client must either delete or refresh the stored data"). Títulos, nomes de canal e descrições seguem essa regra. Estatísticas por mais de 30 dias só para clientes aceitos na política de métricas derivadas (até 36 meses). [CONFIRMADO via trechos oficiais]
   - Efeito: o catálogo precisa de uma rotina que atualize todos os metadados em um ciclo menor que 30 dias e remova vídeos apagados ou tornados privados.
   - Guardar IDs de vídeos e playlists por tempo indeterminado: prática comum e amplamente considerada aceitável, mas não encontrei o trecho que permite isso. [NÃO CONFIRMADO]
8. **Identificação do cliente.** Quem usa o player incorporado precisa se identificar pelo cabeçalho HTTP Referer (exigência de julho de 2025). Não use `referrerpolicy="no-referrer"` no iframe. [CONFIRMADO via trecho]
9. **Política de privacidade.** O site precisa de uma política pública que informe o uso dos YouTube API Services, remeta aos Termos do YouTube e à Política de Privacidade do Google e explique quais dados coleta e como apagá-los. Um pedido de exclusão do usuário precisa ser atendido em até 30 dias. [PARCIAL: prazo de exclusão confirmado; lista de itens obrigatórios vem do que eu já sabia sobre a seção III.A]
10. **Valor independente.** O serviço precisa "add sufficient independent value" e não imitar a experiência central do YouTube. Trilhas, progresso e curadoria atendem a isso. [CONFIRMADO]
11. **Agregação.** Há uma restrição a agregar dados da API de vários canais para análises ou rankings sem consentimento. [NÃO CONFIRMADO: não recuperei o trecho; um catálogo que só lista e incorpora vídeos públicos não parece ser o alvo]

### Cota da YouTube Data API v3

- **Padrão:** 10.000 unidades por dia por projeto, zerando à meia-noite do horário do Pacífico. [CONFIRMADO, páginas oficiais atualizadas em ago. 2025]
- **search.list:** 100 unidades por chamada, ou seja, cerca de 100 buscas por dia. [CONFIRMADO]
- **playlistItems.list, videos.list, playlists.list, channels.list:** 1 unidade por chamada, com até 50 itens por página. [PARCIAL: tabela oficial conhecida, não reaberta nesta sessão]
- **Atenção:** uma das páginas oficiais retornadas descreve cotas separadas por método ("100 search.list calls, 100 videos.insert calls, and 10,000 units per day combined for all other endpoints"). Pode ser uma mudança recente de modelo. Confira o painel de cotas do projeto no Google Cloud. [NÃO CONFIRMADO]
- **Aumento de cota:** exige um formulário e uma auditoria de conformidade com os Termos. Os projetos também podem ser auditados depois.
- **Efeito no desenho:** nunca chamar search.list em tempo de execução. Ingerir por playlist e por canal (1 unidade a cada 50 vídeos), em lotes, no servidor. Com 10.000 unidades por dia, dá para atualizar até cerca de 500 mil vídeos por dia. A incorporação em si não gasta cota.

Fontes: https://developers.google.com/youtube/v3/determine_quota_cost · https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits

### A monetização é permitida?

| Forma | Situação |
|---|---|
| Assinatura que libera os vídeos | Proibida |
| Assinatura para funções próprias do site (trilhas avançadas, estatísticas, exportação, IA, sem os anúncios do próprio site), com os vídeos abertos a todos | Compatível com a redação encontrada [PARCIAL: minha leitura, não um parecer jurídico] |
| Anúncios dentro ou sobre o player | Só com aprovação por escrito do YouTube |
| Anúncios em volta do player | Só se a página tiver conteúdo próprio com valor independente suficiente |
| Doações, patrocínio institucional do site, afiliados em páginas sem player, B2B | Nenhuma restrição específica encontrada |

**YouTube Player for Education** (um player sem anúncios nem recomendações para edtechs parceiras) existe desde 2022; a disponibilidade para parceiros brasileiros não foi confirmada. [NÃO CONFIRMADO] Fonte: https://blog.youtube/news-and-events/player-for-education-making-edtech-better-for-learners

Outras fontes: https://developers.google.com/youtube/terms/derived-metrics-policy · https://developers.google.com/youtube/terms/revision-history · https://www.youtube.com/static?gl=GB&template=terms

---

## 3. Licenças

### Licença padrão do YouTube e CC BY

- **Licença padrão:** o criador mantém todos os direitos e concede uma licença ao YouTube. Os outros usuários só podem acessar o conteúdo pelos recursos do serviço, que incluem o player incorporado. Ela não permite baixar, subir de novo, editar nem redistribuir.
- **Creative Commons BY:** uma opção que o criador define por vídeo. Permite reutilizar e remixar, inclusive para fins comerciais, com atribuição. Só pode ser definida em conteúdo 100% original, sem reivindicação do Content ID. A busca tem um filtro "Creative Commons", e o campo `status.license` da API retorna `youtube` ou `creativeCommon`. [CONFIRMADO]
- Fonte: https://support.google.com/youtube/answer/2797468

### Como as universidades brasileiras licenciam seu conteúdo

- **e-Aulas USP:** não é uniforme. A licença é definida vídeo a vídeo. Alguns vídeos permitem reuso educacional não comercial com atribuição e compartilhamento pela mesma licença, outros proíbem modificação e uso comercial, e outros proíbem cópia, redistribuição e download. A política geral cita a Lei 9.610/1998. [CONFIRMADO]
  - Fontes: https://eaulas.usp.br/portal/video.action?idItem=24474 · https://eaulas.usp.br/portal/how-it-works.action
- **Canal USP no YouTube:** licença por vídeo. [NÃO CONFIRMADO; presuma a licença padrão]
- **UNIVESP:** os recursos educacionais do seu repositório (apps.univesp.br) costumam declarar Creative Commons, e pelo menos um vídeo mostra "Licença de atribuição Creative Commons". Não dá para dizer que o canal inteiro é CC. [PARCIAL]
  - Fontes: https://educapes.capes.gov.br/handle/capes/461257 · https://www.sercet.ufscar.br/arquivos/pdf-apresentacoes/13-08-2020_rodolfo-univesp_sercet-2020.pdf
- **IMPA:** mantém um acervo de mais de 10 mil vídeos e transmite cursos de mestrado e doutorado no YouTube. As páginas trazem um aviso de copyright do IMPA; não encontrei declaração de licença aberta. [NÃO CONFIRMADO; presuma todos os direitos reservados]
  - Fonte: https://impa.br/videos-2/?lang=en
- **Contraste com o MIT OCW:** o MIT publica sob CC BY-NC-SA, que permite hospedar e redistribuir para fins não comerciais. O Brasil não tem um padrão equivalente, e isso reforça o modelo de só incorporar.

### Implicações para um catálogo que só aponta e incorpora

- Apontar e incorporar pelo player oficial não exige licença do titular dos direitos. A incorporação é uma função que o titular pode desligar por vídeo. O risco de direito autoral é baixo enquanto não houver cópia, download ou novo upload. [PARCIAL: entendimento comum, não um parecer jurídico]
- Não baixar, transcrever por inteiro nem redistribuir. Transcrições, legendas traduzidas, resumos longos gerados por IA e apostilas derivadas são obras derivadas: só com CC BY ou permissão. Com CC BY-NC, só para fins não comerciais.
- Miniaturas e títulos: exibir como vêm da API, sem alteração.
- Marca: não sugerir endosso das universidades. Usar os nomes de forma descritiva ("aulas publicadas pelo canal X"), sem logos, salvo com permissão.
- Risco operacional: vídeos e playlists somem ou ficam privados. A rotina de atualização, rodada dentro dos 30 dias, precisa marcar as aulas indisponíveis.
- Oportunidade: guardar a licença de cada vídeo e destacar o conteúdo CC BY, que é o único subconjunto sobre o qual dá para construir materiais derivados.
- Boa prática: uma página de remoção e um contato para titulares de direitos.

---

## 4. LGPD para um SaaS educacional com login social

### Bases legais (art. 7º)

- **Execução de contrato (art. 7º, V):** conta, autenticação, progresso, trilhas salvas.
- **Legítimo interesse (art. 7º, IX):** segurança, prevenção a fraudes, métricas agregadas do produto. Exige um teste de balanceamento documentado.
- **Consentimento (art. 7º, I):** e-mail marketing, cookies não essenciais, perfil público, publicidade personalizada.
- **Obrigação legal:** guardar registros de acesso por 6 meses (Marco Civil da Internet, art. 15). [PARCIAL: do que eu já sabia]

### Dados mínimos

- **Google:** pedir só os escopos `openid email profile`.
- **GitHub:** pedir só `read:user` e `user:email`.
- Guardar o identificador do provedor, e-mail, nome de exibição e avatar (opcional). Não pedir CPF, data de nascimento completa, telefone nem escopos do YouTube.
- Sem escopo OAuth do YouTube, os dados do usuário não entram nas obrigações de "Authorized Data" da API.
- O progresso precisa ser registrado pelo próprio site, não lido da conta do YouTube.

### Menores de idade

- **Art. 14 da LGPD:** tratamento no melhor interesse da criança e do adolescente. O §1º exige consentimento específico e em destaque de um dos pais para crianças (menores de 12 anos). [CONFIRMADO]
- **Enunciado CD/ANPD nº 1/2023:** admite as outras bases legais dos arts. 7º e 11, desde que prevaleça o melhor interesse. Não é uma autorização geral. [CONFIRMADO]
- **Art. 14, §4º:** não condicionar o uso do serviço ao fornecimento de mais dados que o necessário. Sem perfilamento e sem publicidade comportamental para menores.
- **ECA Digital (Lei 15.211/2025):** cria deveres para serviços com "acesso provável" por menores: verificação de idade que não seja mera autodeclaração, vínculo das contas de menores de 16 anos a um responsável e ferramentas de supervisão parental. [PARCIAL: vigência em 17/03/2026 citada por uma única fonte; regulamentação não verificada]
- **Efeito no produto:** um catálogo universitário atrai vestibulandos de 15 a 17 anos. Opções:
  1. posicionar o serviço como 18+ nos termos e no cadastro; ou
  2. aceitar 16+ com salvaguardas.
  Nos dois casos, a navegação e o player precisam funcionar sem login, o que reduz o tratamento de dados e atende à regra contra condicionar a reprodução.
- Vale fazer uma consulta jurídica específica sobre o ECA Digital antes do lançamento.

### Obrigações gerais

- Uma política de privacidade clara, que também atende à exigência do YouTube.
- Um encarregado de dados e um canal de contato. Agentes de tratamento de pequeno porte têm regras flexibilizadas (Resolução CD/ANPD nº 2/2022). [PARCIAL: do que eu já sabia]
- Direitos do titular (art. 18): acesso, correção, exclusão e portabilidade. Exclusão da conta pelo próprio usuário.
- Registro das operações de tratamento e comunicação de incidentes à ANPD.
- Transferência internacional: hospedagem e fornecedores fora do Brasil exigem um mecanismo válido, como as cláusulas-padrão da Resolução CD/ANPD nº 19/2024. [PARCIAL: do que eu já sabia]
- Conteúdo da comunidade (sugestões, comentários): moderação e termos de uso. Perfil público só se o usuário optar.

### Fontes

- https://lefosse.com/noticias/alerta/anpd-publica-enunciado-sobre-o-tratamento-de-dados-pessoais-de-criancas-e-adolescentes/
- https://kolbe.adv.br/lgpd-eca-digital-escolas-edtechs/
- https://cognitiojuris.com.br/a-protecao-de-dados-de-criancas-e-adolescentes-no-ambiente-digital-dialogo-entre-a-lei-no-15-211-2025-e-a-lgpd/
- https://ciaamplus.com/blog/eca-digital-o-que-a-lei-15-211-2025-muda-para-empresas-plataformas-e-escolas
- https://confidata.com.br/blog/dados-criancas-adolescentes-lgpd

---

## 5. Tamanho do mercado

### Ensino superior (Censo da Educação Superior 2024, Inep, divulgado em 22/09/2025)

| Indicador | Valor |
|---|---|
| Matrículas na graduação | 10.226.873 (+2,5% sobre 2023) |
| Matrículas EAD | 5.189.391 (50,7%), acima das presenciais pela primeira vez |
| Matrículas presenciais | 5.037.482 |
| Crescimento do EAD de 2014 a 2024 | +286,7% |
| Variação de 2023 para 2024 | EAD +5,6%; presencial −0,5% |
| Rede privada | 79,8% das matrículas; 95,9% das matrículas EAD |
| Ingressantes em 2024 | cerca de 5,01 milhões |
| Instituições | 2.561 (317 públicas, 2.244 privadas) |

[CONFIRMADO, fontes primárias do Inep]

- A divisão de ingressantes entre instituições públicas e privadas retornada pelo trecho do resumo técnico parece invertida. Não use sem conferir. [NÃO CONFIRMADO]
- Leitura: o público principal são cerca de 10 milhões de estudantes de graduação, metade deles em EAD privado, com forte demanda por aulas complementares. Público secundário: vestibulandos, concurseiros e autodidatas, não dimensionados aqui.

Fontes: https://www.gov.br/inep/pt-br/centrais-de-conteudo/noticias/censo-da-educacao-superior/inep-divulga-resultado-do-censo-superior-2024 · https://download.inep.gov.br/publicacoes/institucionais/avaliacoes_e_exames_da_educacao_superior/resumo_tecnico_do_censo_da_educacao_superior_2024.pdf · https://agenciabrasil.ebc.com.br/educacao/noticia/2025-09/brasil-tem-mais-alunos-em-cursos-distancia-que-em-presenciais · https://www.cnnbrasil.com.br/educacao/ead-cresce-quase-300-em-dez-anos-diz-inep/

### Audiência dos canais

Todos os números vêm de rastreadores de terceiros, com datas variadas. [PARCIAL para todos]

| Canal | Inscritos | Observação | Fonte |
|---|---|---|---|
| UNIVESP | 1,39 a 1,45 milhão | cerca de 16 mil vídeos, mais de 225 milhões de visualizações; 745 mil em 2020 | https://www.youtube.com/@univesptv · https://app.thoughtleaders.io/youtube/univesp |
| Canal USP | 450 mil a 481 mil | cerca de 6.800 vídeos; 110 mil em 2019 | https://socialcounts.org/youtube-live-subscriber-count/UCN1ihdoKXeixzYi7Hyp4WwQ · https://www.unirank.org/br/uni/universidade-de-sao-paulo/youtube/ |
| IMPA | cerca de 171 mil | cerca de 7.500 vídeos, 16,6 milhões de visualizações; sem data | https://socialcounts.org/youtube-live-subscriber-count/UCpuZUX_IyMPXiqlkwrxCbNA |
| Curso em Vídeo | cerca de 2,5 milhões | dados de maio 2025; 1.650 vídeos | https://vidiq.com/youtube-stats/channel/UCrWvhVmt0Qac3HgsjQK62FQ |
| TV Unesp | cerca de 200 mil | sem data | https://app.thoughtleaders.io/youtube/tv-unesp |
| UnB | cerca de 82 mil | sem data | https://www.unirank.org/br/uni/universidade-de-brasilia/youtube/ |
| Unicamp, Me Salva, Descomplica | — | [NÃO CONFIRMADO] | — |

Leitura: a oferta é grande e concentrada na UNIVESP e na USP. A audiência universitária (de centenas de milhares a 1,4 milhão de inscritos) é bem menor que a de criadores individuais e cursinhos. Isso sugere que o problema é descoberta e organização, não falta de conteúdo, e também que o teto de audiência orgânica é modesto.

---

## 6. Modelos de monetização de produtos parecidos

| Produto | Modelo | O que mostra |
|---|---|---|
| **Class Central** | Anúncios e afiliados (comissão quando um estudante compra um certificado na Coursera, no edX, na Udemy); empresa pequena | Um agregador pode viver de afiliados quando o destino vende algo. Aulas do YouTube não vendem nada, então links de afiliado só funcionam para livros, cursos complementares pagos e certificações. Receita atual [NÃO CONFIRMADO] |
| **roadmap.sh** | Conteúdo aberto e gratuito forma a audiência; a receita vem de um plano Pro (cerca de US$ 10/mês), um plano para equipes e patrocínios; IA como principal função paga desde 2025 | O modelo mais replicável e o mais compatível com as políticas do YouTube: cobrar por ferramentas sobre o conteúdo (IA, progresso avançado, equipes), nunca pelo conteúdo. Receita [NÃO CONFIRMADO] |
| **Khan Academy** | Filantropia (cerca de US$ 90 milhões em contribuições em 2024-25, de uma receita total de US$ 117 a 128 milhões), contratos com redes de ensino e Khanmigo a US$ 4/mês | No Brasil o financiamento é institucional (Fundação Lemann, secretarias de educação). Um caminho é ser uma organização sem fins lucrativos financiada por editais e fundações |
| **freeCodeCamp** | Doações: o Form 990 de 2024 mostra receita de US$ 2,99 milhões e despesas de US$ 1,65 milhão; contribuições diretas de US$ 1,4 milhão (46,9% da receita), sem detalhamento do restante | Doações recorrentes sustentam uma equipe enxuta com audiência global de milhões. Em português a base de doadores é bem menor. Fonte: https://projects.propublica.org/nonprofits/organizations/820779546 |
| **Kultivi, Alison** | Gratuito com anúncios, mais uma assinatura sem anúncios; o Alison também vende certificados e um LMS para empresas | Funciona porque o conteúdo é próprio. Anúncios ao lado de um player do YouTube esbarram na restrição da seção 2 |
| **Veduca** | Certificado pago (R$ 49 a R$ 59,90) | Só é possível com avaliação própria; um certificado por "assistir a uma playlist" vale pouco e não pode ser cobrado como acesso |

### O que funciona, em ordem de encaixe para este produto

1. **Freemium para ferramentas, no modelo do roadmap.sh.** Vídeos sempre gratuitos. Um plano pago para plano de estudo personalizado, tutor de IA ou resumos (respeitando as licenças), estatísticas, exportação, trilhas privadas e grupos.
2. **Patrocínio e B2B.** Trilhas patrocinadas por empresas ou instituições (identificadas e fora do player), painéis para escolas, cursinhos e polos de EAD, vagas de emprego e recrutamento.
3. **Doações e apoio recorrente,** possivelmente com a constituição de uma associação sem fins lucrativos para acessar editais e fundações.
4. **Afiliados em páginas sem player:** livros-texto das ementas, certificações.
5. **Anúncios display:** só em páginas com conteúdo original substancial; retorno baixo no Brasil; último recurso.
6. **Evitar:** paywall nos vídeos, recompensas por assistir, certificado pago baseado só em assistir.

---

## Itens pendentes

1. Leitura completa e atual das Developer Policies (III.E.4, III.F, III.G, III.I) e dos Termos de Serviço em português: bloqueada pela rede.
2. Exceção de armazenamento para IDs de vídeos e playlists.
3. Modelo de cota atual (10.000 unidades por dia ou cotas por método).
4. Licença real dos vídeos da UNIVESP, do Canal USP e do IMPA no YouTube. Dá para medir com o campo `status.license` da API em uma amostra.
5. Número atual de inscritos dos canais (dados de terceiros com datas variadas); sem dados para Unicamp, Me Salva e Descomplica.
6. Receita do Class Central e do roadmap.sh; situação atual do edX/2U; MBAs da Veduca; preço do Me Salva.
7. Vigência e regulamentação do ECA Digital.
8. Não existe concorrente direto: uma busca negativa, não uma prova.
