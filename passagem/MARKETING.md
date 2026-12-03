# Passagem: PM de Marketing e marca (Keshion)

Escrita em 26/11/2026 (manhã), antes de limpar a conversa. O que está marcado com **(confirmar)** não foi verificado ou ficou ambíguo.

**Leia primeiro: seção 0.** Depois confira o estado real dos arquivos antes de agir.

## 0. Onde parei (próxima ação)

Último pedido da Erica (25/11, ~20h56), que **interrompeu antes de eu alterar qualquer arquivo do site**:

> "publica sem o botão de WhatsApp, só com formulário por enquanto. as fotos de IA OK e o netlify vou ver aqui"

Leitura:
- OK dado para tirar o botão de WhatsApp e deixar só o formulário.
- OK dado para as 5 fotos geradas por IA.
- "O netlify vou ver aqui": entendi que ela mesma vê a parte do Netlify. **(confirmar)** se eu devo publicar ou só deixar a pasta pronta para ela subir. Até confirmar, não publicar e não mexer no DNS.

Hoje (26/11) é o dia da publicação.

### Passo a passo da troca (nada disso foi feito)

Pasta: `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion\site\publicar\`

1. `index.html`: há 5 links `a[data-wa]` para `wa.me/554137900181`.
   - Os 4 botões "Agendar diagnóstico grátis" passam a apontar para `#diagnostico` (a seção final, que tem o formulário), sem `data-wa`, sem `target="_blank"`.
   - Na seção `#diagnostico`, o botão aponta para a própria seção: provavelmente retirar. A linha `.micro` fica só com contato@keshion.com.
   - O texto "Chame a gente no WhatsApp e escolha o melhor horário." precisa mudar (sugestão: "Deixe seu contato e combinamos o melhor horário."). É mudança de texto: mostrar a ela.
   - No rodapé, retirar o link "WhatsApp (41) 3790-0181".
   - O formulário já existe e fica como está (Netlify Forms, `name="contato"`, campos nome, whatsapp, clínica, honeypot `bot-field`, ação `/obrigado.html`).
2. `obrigado.html`: 2 links de WhatsApp (botão e rodapé) e a frase "Se preferir adiantar, fale com a gente agora." Retirar. "Em breve alguém da equipe da Keshion chama você no WhatsApp" pode ficar, porque o formulário pede o WhatsApp dela.
3. `privacidade.html`: 1 link de WhatsApp no rodapé, e os trechos sobre "contato pelo WhatsApp" precisam combinar com o site sem botão.
4. `js/site.js`: as linhas de `WHATSAPP_NUMERO` só agem em `a[data-wa]` e `[data-wa-texto]`. Sem esses atributos, ficam inofensivas. Melhor manter para recolocar o botão depois, mas o número da demo continua escrito no arquivo público: avaliar esvaziar a constante.
5. Conferir no navegador (computador e celular 375 px) e buscar `554137900181`, `3790-0181` e `wa.me` na pasta: o resultado esperado é zero (exceto o que se decidir manter).
6. Registrar a decisão em `site/DECISOES.md` (hoje ele ainda diz "Só então publicar" depois do número novo: essa regra mudou com o pedido de 25/11).

### O que ainda trava a publicação mesmo sem o botão

- **Política de privacidade.** A página atual (`site/publicar/privacidade.html`, de 24/11) mostra "[a preencher]" (CNPJ, razão social, endereço) e "[a confirmar]". O PM de Estratégia entregou o texto novo em `site/politica-de-privacidade-v2-RASCUNHO.md` (25/11, 09h49). Ele diz que é **para a Erica e o Sérgio revisarem** antes de ir ao site, e tem marcas [JURÍDICO], [CNPJ] e [CONFIRMAR]:
  - Não há CNPJ. Opções do rascunho: publicar com o nome dos dois como pessoas físicas, ou esperar o CNPJ.
  - Falta o sobrenome do Sérgio e o nome do encarregado de dados (sugestão: a Erica).
  - Prazos de guarda e de resposta são sugestões, não lei.
  - Medidas de segurança citadas precisam ser confirmadas com o Técnico.
  - O texto fala em contato pelo WhatsApp: ajustar se o site sair sem o botão.
- **E-mail contato@keshion.com.** O site e a política dependem dele. Em 24/11 a decisão de e-mail profissional ainda estava aberta (Hostinger primeiro, alternativa Google Workspace). **(confirmar)** se a caixa já recebe.
- **Netlify Forms.** Depois de publicar: conferir no painel se a detecção de formulários está ligada, ligar o aviso por e-mail e fazer um envio de teste. **(confirmar no painel)**
- **Domínio.** Netlify Free, keshion.com apontado do Hostinger (só DNS). Mexer no DNS exige OK explícito dela. Cuidado para não quebrar o e-mail (registros MX).

## 1. Meu papel

PM do setor de **Marketing e marca** do projeto Keshion (sessões no grupo "KESHION · Marketing"). Agente de referência: `.claude/agents/keshion-marketing.md`.

**Resolvo sozinho:** rascunhos de posts, textos do site, e-mails e roteiros; conferir se materiais seguem a marca; apontar mensagens contraditórias (preço, promessa, prazo); pesquisar concorrentes; revisar o site; ajustes de arquivo que ela pediu.

**Exige o OK dela no chat:** publicar qualquer coisa (site, redes, anúncios); mexer em DNS; criar conta; gastar dinheiro; baixar arquivo; tocar em número de WhatsApp; mudar preço, promessa ou oferta; usar nome ou depoimento de cliente; commit e push (neste setor, só quando ela pedir; o PM geral pediu "sem commit nem push").

**Nunca:** prometer o que a assistente não faz hoje (exceção decidida por ela: recursos do roadmap na copy do site); dado de paciente; citar clínica sem autorização por escrito; "API oficial" ou "sem bloqueio"; chaves no chat ou no Git.

**Notion:** não crio nem altero. Proponho, e o PM mestre aplica. (`keshion-marketing.md` permite rascunhos no Calendário de conteúdo, mas a regra que venho seguindo é a mais restrita.)

## 2. Como ela gosta que eu trabalhe

- Erica não é programadora. Português do Brasil com acentos, **sem travessão**, linguagem simples.
- Respostas curtas: resultado e o que ela precisa decidir.
- Em 25/11 ela ligou `/caveman:ultracave` (respostas telegráficas). Vale na sessão até "stop caveman" ou "normal mode". **(confirmar)** se continua depois de limpar a conversa. Documentos e mensagens a terceiros em texto normal.
- Sessão separada quando ela pedir ("abra em uma nova sessão já com a copy como está hoje").
- Quando ela quer levar um assunto adiante: "passa a pergunta pro PM chefe e eu continuo de lá".
- Correções que ela já fez:
  - "o prompt tá com erros, informações erradas ou atrasadas": conferir contra as fontes atuais antes de entregar documento longo, e entregar o arquivo completo atualizado.
  - "da demo, você quer dizer pra agendar uma demo?": não usar "demo" solto. Dizer "o chip do assistente da clínica fictícia de teste".
  - Não perguntar de novo o que já foi respondido ou atualizado (memória `keshion-estado-24-11`).
  - Quando algo é para ela fazer depois, ela quer na lista dela ("coloque na minha lista"): pedir ao PM mestre.
- Regras de outras memórias: testes da Clara só na conversa de testes; antes de arquivar sessões, listar e esperar OK; documentos para o Sérgio vão pelo Drive com link na tarefa; dizer modelo e effort ao propor sessão técnica; Jev só com pacientes fictícios.
- `CLAUDE.md` global: se a tarefa pedir modelo ou effort diferente do atual, avisar em uma linha e esperar.

## 3. Decisões e descartes

| Data | Decisão | Motivo |
|---|---|---|
| 21/11 | Público: clínica odontológica do dia a dia, pouca ou nenhuma estética | Registrado no `keshion-marketing.md` e `CLAUDE.md`. Em 24/11 ela definiu "somente odontologia, estética ou não" para o site. Apontei a diferença ao PM |
| 24/11 | Hospedagem Netlify Free com Netlify Forms; domínio no Hostinger só DNS | Grátis, no ar no mesmo dia. Descartados: ChatGPT, Wix, Framer, WordPress (comparativo em `site/COMPARATIVO-HOSPEDAGEM.md`) e mandar lead direto ao n8n por enquanto |
| 24/11 | Mensalidade e implantação no site: Essencial R$ 349 + R$ 490; Avançado R$ 590 + R$ 1.500; Completo R$ 1.290 + R$ 3.000 (com app) | Decisão dela. Substitui "não publicar valores" (17/11) e o "sem preço" do meu primeiro brief. Custos de conexão do WhatsApp: informados no diagnóstico |
| 24/11 | Nomes dos níveis ficam assim para publicar logo | Ela quer discutir depois |
| 24/11 | Nome do produto: **Assistente Inteligente**. Marca: Keshion AI | "Clara" deixa de ser nome público (segue nome interno) |
| 24/11 | Somente odontologia | Foco |
| 24/11 | Roadmap na copy sem etiqueta e sem data; app em seção própria | Pedido dela |
| 24/11 | Design aprovado: `site/design-v1-visualizar.html`, com animação, fotos variadas, WhatsApp igual ao real, comparação celular e computador | Pedido dela |
| 24/11 | GIF da abertura trocado por mockup em HTML animado | GIF com texto diferente da copy. Original guardado em `site/img/whatsapp-exemplo-original-erica.gif` |
| 24/11 | `comparar.html` e `revisao/` fora de `site/publicar/` | Não podem ir ao ar |
| 24/11 | Dados da empresa fora do rodapé | Sem CNPJ; voltam quando a política exigir |
| 24/11 | Conversa ao vivo no site: em espera | Precisa de mais um número e canal Whapi (~US$ 11 a 12 por mês) |
| 24/11 | (41) 3790-0181 **não vale para o site** | É o chip do assistente da clínica fictícia de teste |
| 25/11 | Política de privacidade passa a ser minha para publicar; texto é do PM de Estratégia | Aviso do PM Keshion |
| 25/11 | Publicar sem botão de WhatsApp, só com formulário, por enquanto | Ainda não há número novo. Descartados: esperar o número; publicar com o número provisório |
| 25/11 | Fotos de IA aprovadas | OK dela |

Headline (18/11, mantida): "Foque nos seus pacientes. Deixe a IA cuidar do resto." Cadência de lembretes de orçamento: dias 3, 10, 17 e 30.

## 4. Estado das frentes

**Feito**
- Copy v4 (`site/copy-v4.html`, 13 seções).
- Prompt do Codex revisado (`site/PROMPT-CODEX-SITE.md`). O Codex não é acionável por mim: ela cola a mensagem no aplicativo.
- Site construído pelo Codex em `site/publicar/` e revisado por mim em computador e celular; GIF trocado pelo mockup (conferido).
- Nome do produto no guia de marca (tarefa 91 marcada como Feita).
- Documentos de preço alinhados aos 3 níveis (feito pelo PM mestre).
- Limpeza: rascunhos antigos em `arquivo/site-versoes-antigas/`, registro em `arquivo/LOG.md`.
- Comparativo de hospedagem e apresentação do Dr. William (23/11, sessões próprias).
- Fotos de IA aprovadas.
- Texto v2 da política escrito pelo PM de Estratégia.

**Em andamento**
- Publicação do site: tirar o botão de WhatsApp (seção 0). Eu só tinha mapeado os links.

**Parado**
- Privacidade no site: espera revisão dela e do Sérgio e a decisão sobre CNPJ.
- Botão de WhatsApp: espera o número comercial novo.
- Conversa ao vivo no site: em espera (lembrete 24/12/2026).
- Nomes dos níveis e oferta de fundador: decisão futura.

**Não testado:** o mockup novo com "reduzir movimento" ligado e sem JavaScript; envio real do formulário (só funciona no Netlify).

**Git:** branch `main`. As mudanças do site de 24/11 e os arquivos novos de `site/` **não estão commitados**. Há muitas mudanças de outros setores no mesmo repositório (técnico, comercial): não incluir, não fazer stash, reset nem troca de branch.

## 5. Pendências em ordem

| # | Pendência | Próximo passo | Prazo |
|---|---|---|---|
| 1 | Tirar o botão de WhatsApp | Seção 0, passos 1 a 6 | 26/11 |
| 2 | Política de privacidade (tarefa 88) | Ela e o Sérgio revisam o rascunho v2 e decidem sobre CNPJ; depois coloco em `privacidade.html` no padrão do site e confiro links. Se o site precisar sair antes, perguntar a ela o que publicar nessa página (não publicar com "[a preencher]" sem ela saber) | 26/11 |
| 3 | Publicar no Netlify (tarefa 10) | Confirmar quem sobe; OK explícito para publicar e para o DNS | 26/11 (prazo original 29/11) |
| 4 | Formulário e e-mail | Teste de envio, aviso por e-mail no Netlify, confirmar contato@keshion.com | logo após publicar |
| 5 | Avisar que o site está no ar | O app do Google (tarefa 21) depende do site e da política | após publicar |
| 6 | Número comercial novo | Ela define; recoloco botão e número (`js/site.js`, `index.html`, `obrigado.html`, `privacidade.html`) | tarefa do Notion com prazo 25/11, vencida **(confirmar status)** |
| 7 | Conferir painel da Whapi | Ela confere se o canal está "Autenticado" e em qual aparelho, antes de qualquer troca de chip | antes de mexer em número |
| 8 | Tarefa do Notion do número | Perguntei se queria ligar ao marco do roadmap e marcar a tarefa 10 como "Bloqueada". Sem resposta. Com o site saindo sem botão, o bloqueio deixa de fazer sentido | sem prazo |
| 9 | CNPJ no rodapé e na política | Quando existir | sem prazo |
| 10 | Lembrete da conversa ao vivo | Tarefa agendada `keshion-lembrete-demo-ao-vivo` | 24/12/2026 |
| 11 | Nomes dos níveis; oferta de fundador (R$ 3.000 + R$ 1.500/mês ficou acima do Completo) | Discutir com ela e o Sérgio | sem prazo |

Outras tarefas da área vistas em 23/11: 12 e outras de Instagram, LinkedIn e calendário. Consultar o Notion para o estado atual **(confirmar)**.

## 6. O que espera resposta

**Dela:** quem sobe no Netlify; o que fazer com a página de privacidade hoje; número novo; CNPJ; pendência 8.
**Do Sérgio:** revisão da política (com ela); sobrenome para a política; canal extra da Whapi para conversa ao vivo; oferta de fundador.
**De terceiros:** revisão jurídica da política; verificação do app no Google (depois do site).

## 7. Arquivos, links e referências

Raiz: `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion\` (repositório `ericakrieger-bot/keshion`)

- `site\publicar\` : o que vai ao ar (`index.html`, `obrigado.html`, `privacidade.html`, `robots.txt`, `netlify.toml`, `css\`, `js\site.js`, `fontes\`, `img\`; fotos documentadas em `img\LEIA-ME.md`)
- `site\DECISOES.md`, `site\copy-v4.html`, `site\design-v1-visualizar.html`, `site\PROMPT-CODEX-SITE.md`
- `site\politica-de-privacidade-v2-RASCUNHO.md`
- `site\comparar.html`, `site\revisao\` (material de revisão, não publicar)
- `site\COMPARATIVO-HOSPEDAGEM.md`
- `branding\guia-de-marca.md`, `branding\kit\`; skill `keshion-marca`
- `comercial\proposta-de-valor-planos.md`, `comercial\estrategia-de-preco.md`, `startup-canvas-keshion.md`, `estrategia\canvas-page\startup-canvas.html`
- `arquivo\LOG.md`, `MAPA-DO-PROJETO.md`, `CLAUDE.md`
- Memória: `C:\Users\Erica Krieger-Akerma\.claude\projects\C--Users-Erica-Krieger-Akerma-Documents-Claude-Code\memory\`
- Pasta de notas entre sessões: `C:\Users\Erica Krieger-Akerma\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_18b4122b-e5f3-47eb-8dfb-1cc386480934\`
- Transcrição desta conversa: `C:\Users\Erica Krieger-Akerma\.claude\projects\C--Users-Erica-Krieger-Akerma-Documents-Claude-Code\9d8a852c-6005-4471-9ba7-7c9d25db2d30.jsonl`

**Notion**
- Tarefas: `collection://4199b089-c509-81b6-9c6e-000b3779b4a5` (área "Marketing e marca")
- Calendário de conteúdo: `collection://4199b089-c509-814e-ab09-000b8ca8fa9d`
- Depoimentos e cases: `collection://4199b089-c509-81ee-a144-000b82bc664b`
- Tarefa do número: https://app.notion.com/p/4229b089c509818cbfa1ec80c9560e5e

**Outros:** domínio keshion.com; e-mail contato@keshion.com; app app.keshion.com; WhatsApp da demo no canal Whapi GRNLTR-4K8ZF (pago até 12/12/2026).

**Prévia local:** a prévia por arquivo abre sem visual. Rodar `python -m http.server 8765 --bind 127.0.0.1` em segundo plano dentro de `site\publicar`, abrir `http://127.0.0.1:8765` no navegador interno, testar em 375x812 e voltar ao tamanho normal; parar o servidor no fim.

## 8. Outras conversas

| Conversa | Id | O que faz |
|---|---|---|
| Organização · arquivos do projeto Keshion | `local_18b4122b-e5f3-47eb-8dfb-1cc386480934` | PM mestre/chefe. Abriu esta sessão. O que escreve no Notion **(confirmar se continua sendo ele, já que há PMs novos por setor)** |
| PM Keshion | `local_9c2cbc17-b489-4a1e-8900-9f59bcd08c78` | PM geral. Mandou em 25/11 o aviso do prazo 26/11 e da privacidade |
| Estratégia · PM do setor | `local_56f174c8-99bf-4ded-b6c8-60f659fb45ab` | Redigiu a política v2 |
| Técnico · PM do setor | `local_d49bfecc-f672-4969-9777-e91e7f3b6e23` | Técnico: demo, Whapi, n8n |
| Vendas · PM do setor | `local_3a8b9cd1-2031-47b0-a184-a23bf3da4d92` | Vendas |
| Copy do site v4 | `local_b9da38dd-1bbf-4c44-96ec-19efceec3286` | Encerrada: copy v4 |
| Construir o site Keshion | `local_24aca2a2-2937-4102-9a46-1e1e8503133f` | Encerrada: prompt e acompanhamento da construção |
| Site · opções de criação, hospedagem e leads | `local_5b82e559-706c-4447-8426-91fefe2b56f9` | Encerrada: comparativo |
| Apresentação Dr. William | `local_40d6a35a-0bd0-486b-ba8a-994ff95a250e` | Encerrada |
| Verificação do documento piloto | `local_a9bf8970-7fa7-456b-adbf-e2d2904cce2d` | No grupo Marketing; conteúdo **(confirmar)** |

## 9. Armadilhas e erros já cometidos

- O número (41) 3790-0181 é o chip do assistente da clínica fictícia. Quem clicar cai no robô de teste. Nunca publicar com ele.
- Nunca usar "Mudar número" nem reinstalar o WhatsApp nesse chip: derruba a Whapi. O chip precisa ficar num celular que abra o WhatsApp ao menos a cada 14 dias.
- WhatsApp comum e WhatsApp Business com números diferentes convivem no mesmo celular. Dois Business no mesmo celular dependem do aparelho.
- Meu brief de 24/11 dizia "sem preço no site" depois de ela já ter mudado: tive de corrigir. Conferir `DECISOES.md` antes de escrever brief.
- Prompt do Codex saiu com informação atrasada (todas as áreas de saúde, prints, número, cabeçalhos): ela reclamou.
- Erro falso na revisão: GIF "quebrado" era o servidor local do Python reiniciando o pedido. Recarregar antes de relatar. Texto "apagado" em captura era a animação de entrada.
- Envio de mensagem ao PM mestre às vezes volta "Not confirmed". Não reenviar sem saber se chegou.
- `start_session` e `preview_start` já foram recusados quando chamados junto de outras ferramentas: chamar sozinhos.
- A pasta é compartilhada com outras sessões: mexer só nos meus arquivos.
- `site/politica-de-privacidade-v2-RASCUNHO.md` tem notas internas e marcas: não copiar para o site sem limpar.
- Não apresentar as fotos de IA como clientes reais.
