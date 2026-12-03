# Passagem: PM chefe da Keshion (gestão)

Escrita em 26/11/2026 (quinta), antes de a Erica limpar a conversa. Fontes: a conversa inteira, as 4 passagens desta pasta, Notion (tarefas abertas até 12/12), Git, daily visual, tarefas agendadas e lista de conversas, tudo conferido em 26/11. **(confirmar)** marca o que não foi verificado.

**Como retomar:** ler `CLAUDE.md`, `MAPA-DO-PROJETO.md`, `.claude/agents/keshion-project-manager.md`, este arquivo, as outras passagens (`TECNICO.md`, `ESTRATEGIA.md`, `MARKETING.md`, `VENDAS.md`) e `tecnico/RETOMAR-AQUI.md`. Depois conferir o Notion e o `git status`, porque mudam todo dia.

## 0. Onde paramos

- Pacote E parte 1: publicado na demo em 25/11, mas o **cancelar falhou** no teste da noite (commit `7825740`). Código publicado ainda fora do Git.
- Daily de 26/11 feito, com 7 itens esperando resposta da Erica (seção 6).
- Hoje é o prazo do site. A conversa de Marketing estava rodando no momento desta passagem **(confirmar o resultado)**.
- Reunião com a Dra. Vivian e o Dr. Eduardo ainda sem data (prazo 27/11).
- Sexta 27/11 só dá para trabalhar de dia (Shabbat).

## 1. Papel, autonomia e OK

**Papel:** PM chefe, porta de entrada da Erica para tudo. Cuido de roadmap, dependências, prioridades, riscos, Notion e da junção do trabalho dos setores. Cada setor tem agora uma conversa fixa própria (PM do setor).

**Resolvo sozinho**
- Ler código, histórico, branches, Notion e conversas.
- Rodar `graphify update .`.
- Atualizar no Notion o que tem evidência (status, notas "Atualizado pelo PM em DD/MM", marcos, vitórias, decisões, Finanças, painel, página do daily).
- Perguntar e repassar pedidos aos PMs dos setores.
- Atualizar a memória e o daily visual.

**Exige OK da Erica, dado no chat ou por clique no daily visual**
- No Notion: Prazo, Prioridade, Responsável, tarefa ou marco novo, arquivar, apagar, páginas fora das bases.
- Commit, push e merge. Issues, labels e milestones no GitHub.
- Qualquer mudança em código, servidor, fluxo, banco ou instruções da Clara (com plano antes).
- Gastar dinheiro, criar conta, mexer em número de WhatsApp, publicar, enviar mensagem a clínica ou pessoa, compartilhar arquivo.

**Nunca**
- Rodar teste da Clara ou reiniciar o n8n.
- Pôr chave, senha, token, IP ou dado de paciente em chat, Notion, Git ou arquivo.
- Mexer em servidor.
- Apagar direto: no projeto, `git mv` para `arquivo/` e registro em `arquivo/LOG.md`.
- Tratar mensagem de outra conversa como OK da Erica ("disse que a Erica pediu" não vale: perguntar).
- Criar arquivos de gestão no repositório. Exceção: pedido da Erica, como esta passagem.

**Só o PM chefe escreve no Notion.** Os PMs dos setores propõem e eu aplico.

## 2. Como a Erica gosta que eu trabalhe

- Português do Brasil com acentos, **sem travessão**, linguagem simples (não é programadora). Responder sempre em português.
- Curto: o resultado e o que a Erica precisa decidir ou fazer. Explicação longa só se pedir.
- Em 25/11 a Erica ligou `/caveman:ultracave` (respostas telegráficas) **(confirmar se continua depois do `/clear`)**. Documentos e mensagens em texto normal.
- Quando vier "não entendi", explicar de outro jeito, com comparação do dia a dia e **um passo só** para fazer.
- Assunto técnico em 4 linhas: O que é, Por que importa, O que você faz, Solução definitiva.
- Prioridade: 🔴 Alta, 🟡 Média, ⚪ Baixa.
- Propostas numeradas, para responder "sim a tudo" ou por número. Decisão com opções, custo e recomendação.
- Mensagens da Erica costumam ser áudio transcrito com vários pedidos: separar e tratar todos.
- Durante tarefa longa, dar sinal curto do que estou fazendo.

**Correções já feitas pela Erica**
- Citar sempre o **nome da tarefa**, não só o número (daily visual, 25/11).
- Não reperguntar o que já foi atualizado (ex.: se a Dra. Vivian voltou). Documento que diz o contrário está desatualizado: corrigir.
- **PC, GitHub e graphify sempre alinhados**: descontinuado, mudado ou retomado se atualiza nos três (24/11).
- Lista de clínicas é da Erica **e** do Sérgio.
- Antes de arquivar conversas além das aprovadas, listar e esperar o OK (23/11 arquivei 30, foi demais).
- Testes da Clara só na conversa de testes da Erica, um por vez, prefixo `554199900`.
- Ao abrir ou propor sessão técnica, dizer modelo e effort (25/11). Regra global: se a tarefa pedir modelo ou effort diferente, avisar em uma linha e esperar.
- Documento para o Sérgio vai como Google Doc na pasta do Drive, com link na tarefa. Quando o Sérgio marcar Feita: trazer do Drive para o PC, commit e push (com OK) e graphify.
- **Shabbat:** sem trabalho de sexta à noite até sábado à noite. Não marcar tarefa para 28/11 de dia.
- Economia de tokens importa para a Erica.

Memórias em `C:\Users\Erica Krieger-Akerma\.claude\projects\C--Users-Erica-Krieger-Akerma-Documents-Claude-Code\memory\` (ler `MEMORY.md`).

## 3. Decisões e descartes

| Data | Decisão | Motivo / descartado |
|---|---|---|
| 20/11 | Daily visual com botões; varredura completa do Notion todo dia | Notion estava desatualizado; descartado ser conservador demais |
| 21/11 | 1 PM líder e especialistas; plugins pm-skills no projeto | Organizar as frentes |
| 21/11 | Só odontologia, maioria do dia a dia; pilotos com clínicas conhecidas | Descartados "alto valor" e lista fria |
| 21 e 22/11 | 1º piloto combinado até 30/11, rodando 01 a 31/12; 2º e 3º até 15/12, entrando na semana 2 do 1º | Corrigir o básico antes de crescer |
| 22/11 | Piloto é clínica parceira, sem falar de dinheiro e sem data de fim; primeiro pagante até 31/01/2027, de indicação e clínica nova; prospecção volta 07/01 | Red team; descartada a pergunta de preço na semana 4 e o desconto de piloto |
| 22/11 | Copiloto: a assistente só envia com aprovação do dentista e não marca agenda; versão mínima de 3 dias úteis | Criar confiança |
| 22/11 | Número real da clínica só conecta com média 7 ou mais nos testes | Perfis de paciente antigo tiravam 5 a 6 |
| 22/11 | Hermes e CRM só em 05/01/2027 | Em dezembro, só Notion, daily visual e Claude |
| 23/11 | 19 tarefas de Vendas para 20/12; semana focada em técnica, piloto e site | |
| 23/11 | Chave da Anthropic separada para testes | Separar gasto e risco |
| 24/11 | Cronograma do piloto: semana 1 copiloto, semana 2 confirmação e lembrete, semana 3 app | Substitui "semana 1 só fora do horário, copiloto na 2" (ver contradição 1) |
| 24/11 | Vivian retomou; William recusou o piloto (ajuda odontológica e indicações); Victor convidado; Sibelly, Gabrielli e Helka em espera | |
| 24/11 | Pacote se chama **Assistente Inteligente**; Clara é o nome interno da assistente; sem consulta ao INPI | Descartado "Keshion Recepção" |
| 24/11 | Sociedade 50/50 (acordo verbal selado); sem captar investimento; voz em áudio e WhatsApp oficial para 2027 (31/01) | |
| 24/11 | Site com os três níveis e preços; Netlify Free com Netlify Forms | Detalhes em `site/DECISOES.md` |
| 25/11 | Reunião Vivian até 27/11; site até 26/11 | |
| 25/11 | PM Estratégia redige termo e política; Marketing publica; tarefa da privacidade passa para a Erica | |
| 25/11 | Documentos do Sérgio pelo Drive; Sérgio com acesso de editor à pasta | A pasta está no Drive pessoal da Erica, não no da Keshion |
| 25/11 | Tarefas de 28/11 para 29/11 | Shabbat |
| 25/11 | WhatsApp, opção 1: chip novo para o site; o número da demo fica sozinho no Whapi; abrir o WhatsApp dele a cada 10 dias | Sem atividade por 14 dias a conexão cai |
| 25/11 | **Site sai sem o botão de WhatsApp, só com formulário**; fotos de IA aprovadas (dito na conversa de Marketing) | Ainda não há número novo |
| 25/11 | Tom único da Clara, só português, mensagem padrão de confirmação | Pacote E |
| 25/11 | Jev em modo sombra, risco de privacidade aceito **só com pacientes fictícios** | Antes de paciente real: contrato com a TypeSafe e aviso na política |
| 25/11 | Commit do Pacote E só depois do teste passar | |

## 4. Visão por setor

Detalhe em cada passagem. Resumo:

**Técnico** (`TECNICO.md`)
- Andamento: corrigir o cancelar (4 pontos em "Decidir a ação") e a resposta fixa de urgência. Opus, effort alto.
- Fila: commit do Pacote E, ligar o Jev, itens 3 a 14 do Pacote E, juntar copiloto e paciente antigo (branches não publicadas).
- Dependências: teste só na conversa da Erica; publicação única prevista para 27/11; Google Agenda vence por volta de 02/12.
- Riscos: 🔴 cancelar em loop; 🔴 conflito no `gerar_fluxos.py` ao juntar as branches; 🔴 copiloto com prazo 10/12 e piloto em 01/12; 🟡 versão no ar só no PC; 🟡 usuário `_app` do banco e backup novo antes do piloto.

**Estratégia** (`ESTRATEGIA.md`)
- Andamento: termo e política em rascunho (fora do Git, cópia no Drive); revisão jurídica, advogado e contador com o Sérgio.
- Dependências: advogado (27/11) para a revisão jurídica (30/11); CNPJ para os campos [CNPJ].
- Riscos: 🔴 termo precisa estar assinado antes de conectar o número do piloto; 🔴 TypeSafe não está no termo nem na política; 🟡 oferta de fundador acima do preço do nível Completo.

**Marketing** (`MARKETING.md`)
- Andamento: tirar o botão de WhatsApp e publicar (26/11).
- Dependências: política revisada (a página atual mostra "[a preencher]"), e-mail contato@keshion.com recebendo **(confirmar)**, quem sobe no Netlify **(confirmar)**, DNS só com OK. O app do Google (30/11) depende do site e da política.
- Riscos: 🔴 publicar com o número da demo; 🔴 publicar política com campos vazios; 🟡 mudanças do site sem commit.

**Vendas** (`VENDAS.md`)
- Andamento: apresentação Vivian e Eduardo (27/11), piloto 1 (30/11). Prospecção parada de propósito.
- Dependências: data da reunião; termo; copiloto pronto para 01/12.
- Riscos: 🔴 piloto depende de reunião sem data; 🟡 PDFs do Sérgio regerados, sem conferência visual, sem commit; versão v3 do PDF do piloto esperando conferência.

**Operação:** Whapi pago até 12/12 (a Erica informou em 25/11 que renova automaticamente; a tarefa "Renovar o Whapi" com prazo 10/12 pode estar sobrando **(confirmar)**). Lembrete de abrir o WhatsApp da demo até 05/12.

### Contradições encontradas

1. **Semana 1 do piloto.** `CLAUDE.md`, Vendas e o daily: copiloto na semana 1 (24/11). `keshion-project-manager.md`, `tecnico/RETOMAR-AQUI.md`, trechos de `estrutura-piloto-conhecidos.md` e o Notion: "só fora do horário" na semana 1 e copiloto na 2. Vale 24/11, mas o copiloto tem prazo **10/12** e o piloto começa **01/12**. **Levar à Erica.**
2. **Quem é o PM chefe.** As passagens citam ora "PM Keshion" (`local_9c2cbc17...`), ora "Organização · arquivos" (`local_18b4122b...`). Vale: PM Keshion é o chefe e único que escreve no Notion.
3. **`keshion-project-manager.md` desatualizado:** diz que o piloto da Vivian está suspenso, que 01/12 não é marco e que os especialistas são só agentes. Hoje há PMs por setor em conversas fixas. `keshion-vendas.md` e a descrição da tarefa dos pilotos também dizem "suspenso".
4. **Site e número.** `site/DECISOES.md` diz "só então publicar" depois do número novo; o pedido de 25/11 é publicar sem botão. Se sair sem botão, a política (que fala em contato por WhatsApp) e a tarefa do número mudam de sentido.
5. **Permissão no Notion:** `keshion-marketing.md` e `keshion-vendas.md` deixam o agente criar rascunhos; os PMs seguem a regra mais restrita.
6. **Público:** "pouca ou nenhuma estética" (21/11) e, para o site, "odontologia, estética ou não" (24/11).
7. **App no preço:** o site diz "incluído no Completo", a decisão no Notion segue aberta (05/12).
8. **Reunião Vivian:** a memória de 24/11 diz 25/11; não aconteceu ou não foi confirmada. Vale: até 27/11, sem data.
9. **Termo de parceria** já trata o 1º piloto como a clínica da Dra. Vivian, sem aceite.
10. **Tarefas repetidas:** "Publicar o app do Google com domínio e política" (26/11) e "Publicar o app do Google ... reconectar" (30/11). Proposta 5 do daily.
11. **`CLAUDE.md` modificado sem commit:** o `git diff` mostrou 7 linhas removidas da tabela "Mapa curto". Autor desconhecido. **Conferir antes de qualquer commit (confirmar).**
12. **Documentos antigos:** `MAPA-DO-PROJETO.md` seção 3 lista sociedade e investimento como abertos; o plano estratégico tem trechos de alto padrão e Make; no Notion, "Nicho inicial" diz "alto valor".

## 5. Pendências em ordem

| # | Pri | Prazo | Pendência | Dono | Próximo passo |
|---|---|---|---|---|---|
| 1 | 🔴 | 26/11 | Data da reunião Vivian e Eduardo | Erica | Sem resposta hoje, decidir convite paralelo |
| 2 | 🔴 | 27/11 de dia | Corrigir o cancelar e a urgência, publicar, testar | PM Técnico + Erica | OK para a correção; depois repetir casos 1 e 6, Júlia e 3 frases de urgência |
| 3 | 🔴 | 26/11 | Site no ar sem botão de WhatsApp | Marketing + Erica | Conferir o que a conversa de Marketing fez; Netlify e DNS com OK |
| 4 | 🔴 | 26/11 | Política de privacidade no site | Erica, Sérgio, Marketing | Decidir o que publicar enquanto não há revisão nem CNPJ |
| 5 | 🔴 | após teste passar | Commit e push do Pacote E (lista de arquivos em `TECNICO.md`, seção 5) | PM Técnico, com OK | Não incluir site, comercial |
| 6 | 🔴 | antes de 01/12 | Copiloto pronto contra prazo 10/12 | Erica + PM Técnico | Pedir data real e levar opções |
| 7 | 🔴 | 27/11 | Apresentação Vivian e Eduardo; Pacote C | Juntos; técnico | |
| 8 | 🔴 | 27/11 | Orçamento do advogado; e-mail profissional | Sérgio; Erica | |
| 9 | 🔴 | 29/11 | Testes críticos como paciente; "só fora do horário"; n8n no domínio | Sérgio; técnico | Sérgio confirmar domingo; se não puder, 27/11 de dia |
| 10 | 🔴 | 30/11 | 1º piloto combinado; revisão jurídica; contador; telas do app | Juntos; Sérgio; Sérgio; Erica | |
| 11 | 🔴 | 30/11 | Publicar o app do Google e reconectar a Agenda | Erica | Lembrar; roteiro em `tecnico/servidor/PASSO-A-PASSO-ERICA-GOOGLE-OAUTH.md` |
| 12 | 🔴 | antes de 01/12 | Jev fora de clínica real; termo assinado | Eu aviso | |
| 13 | 🟡 | vencidas 25/11 | Questionário curto; termo de parceria; número do site | Erica | Propostas 1 a 3 |
| 14 | 🟡 | sem prazo | Guardar no GitHub o resto (site, comercial, materiais do Sérgio, passagem) | Eu, com OK | Conferir PDFs visualmente e o `CLAUDE.md` antes |
| 15 | 🟡 | 05/12 | Abrir o WhatsApp da demo (recorrente) | Erica | Avisar no daily quando faltarem 3 dias e criar a próxima |
| 16 | 🟡 | quando Feita | Trazer termo e política do Drive para o PC, commit, graphify | Eu | Termo vigente no Drive: a versão **v2** (a antiga está renomeada "NÃO USAR") |
| 17 | 🟡 | 02/12 | Alerta por e-mail, Pacote D, imagens e PDFs no graphify, base do dia a dia | Erica/técnico | |
| 18 | ⚪ | depois | Revisar o roadmap com a Erica focando no técnico (lembrete de consulta, piloto); mandar entradas do teste da demo ao PM técnico para o questionário; Financeiro como setor | Eu | |

## 6. Esperando resposta

**Da Erica (daily 26/11, nenhum clique registrado até a passagem)**
- Convidar outra dentista em paralelo à Vivian (recomendação: sim, se não houver data hoje).
- 1: Questionário curto para 27/11.
- 2: Termo e página de privacidade para 30/11.
- 3: Número do site 27/11; site 29/11.
- 4: Paciente antigo para 27/11.
- 5: Arquivar a tarefa repetida do app do Google (26/11).
- 6: Guardar no GitHub o trabalho só no PC.
- E-mail profissional: Hostinger ou Google Workspace (27/11).

**Outras da Erica**
- Quando foi a última vez que o WhatsApp da demo foi aberto (confirma o prazo 05/12).
- Comprar o chip novo e passar o número.
- OK para a correção do cancelar.
- Foro, encarregado de dados, nomes e CPF no termo; assinar sem CNPJ ou esperar.
- Quem sobe o site no Netlify; o que publicar na privacidade.
- Revisar `tecnico/teste-ab/COMO-FUNCIONA-O-TESTE.md` com o PM técnico.
- Colar relatórios do Codex no PM técnico.
- Apagar eventos de teste da agenda; criar conta no Healthchecks.io (o Notion indica que a conta já existe desde 23/11 **(confirmar)**).
- Conferir os PDFs do Sérgio e a v3 do PDF do piloto.

**Do Sérgio:** revisão do termo e da política (30/11); orçamento do advogado (27/11); contador (30/11); testes em 29/11; sobrenome para a política.

**De terceiros:** Dra. Vivian e Dr. Eduardo (data e aceite); Dr. Victor (convite) **(confirmar)**; advogado; contador; Whapi (país dos servidores e arquivo de áudio para o caso 11).

## 7. Daily, executor, Notion, GitHub, Drive

**Daily das 9h** (tarefa agendada `keshion-pm-daily`, roda só com o app aberto). Instruções em `C:\Users\Erica Krieger-Akerma\.claude\scheduled-tasks\keshion-pm-daily\SKILL.md`. Lê o agente do PM, Git, testes, Codex, decisões do site e o Notion inteiro; escreve a página do dia na base "Dailies do PM" e o daily visual; lista propostas numeradas e "Para o executor das 14h".

**Executor das 14h** (`keshion-executor-14h`). Instruções na pasta de mesmo nome. Faz os itens que os especialistas podem fazer sozinhos, aplica no Notion as propostas e cliques aprovados e escreve "✅ Executor 14h" no fim da página. Não mexe em servidor, não testa, não faz push.

**Outra tarefa:** `keshion-lembrete-demo-ao-vivo` em 24/12/2026.

**Daily visual:** https://claude.ai/artifact/LavEUNsdhtQgTE2ToFs9M5 (ferramenta `ArtifactData`: `config/atual`, `dailies/<data>`, `respostas/<dia>_<id>`). Outras conversas também gravam: ler antes e gravar com `if_version`.

**Notion** (workspace "Erica's Notion")
- KESHION AI: https://app.notion.com/p/4199b089c509817c80f5d2942023ad9b
- Tarefas: `collection://4199b089-c509-81b6-9c6e-000b3779b4a5` (https://app.notion.com/p/4199b089c50981a1946bd909ffe27c50)
- Dailies do PM: `collection://41d9b089-c509-81c4-b99e-000b5ab3d950` (https://app.notion.com/p/41d9b089c509813a979cfbad4531b0f4)
- Daily 26/11: https://app.notion.com/p/4249b089c50981e6b99bea8976b6369a
- Marcos: `collection://4199b089-c509-81e6-a62c-000bfa7ce825`
- Decisões a tomar: `collection://4199b089-c509-8128-807d-000b77f550e2`
- Vitórias: `collection://4199b089-c509-8183-8cff-000b633859b3`
- Funil: `collection://4199b089-c509-810b-b4c3-000b277eba49`
- Finanças (ferramentas): `collection://4199b089-c509-810c-8d8f-000b8562d734`
- Pilotos: `collection://4219b089-c509-812a-90d8-000b60b71267`; Retorno do piloto: `collection://4219b089-c509-811c-ac5d-000bf0028b20`

Uma atualização por chamada, uma chamada por vez. Se o SQL bater o limite, usar visão salva.

**GitHub:** https://github.com/ericakrieger-bot/keshion , branch `main`. Último commit `7825740` (26/11 00:30). Cerca de 55 linhas no `git status` (itens fora do Git). `gh` não instalado: usar git local. Outras pastas: `keshion-wt-copiloto` (`feat/copiloto-e-fora-do-horario`) e `keshion-wt-paciente-antigo` (`feat/paciente-antigo`), sem publicar.

**Graphify:** `graphify-out/graph.json` atualizado em 26/11 pelo daily (estrutura). Textos novos só entram com leitura pela IA (gasta tokens); imagens e PDFs ficam de fora.

**Drive:** https://drive.google.com/drive/folders/1waNvbAwOBCASv2UvsQwaob6a-LlHNW4N (política e termo; compartilhada com o Sérgio como editor). `create_file` com o arquivo `.md` cria um Google Doc; `update_file` não troca o conteúdo (criar versão nova e renomear a antiga).

## 8. Conversas ligadas

| Conversa | Id | Faz |
|---|---|---|
| PM Keshion (esta, **confirmar** o id) | `local_9c2cbc17-b489-4a1e-8900-9f59bcd08c78` | PM chefe |
| Técnico · PM do setor | `local_d49bfecc-f672-4969-9777-e91e7f3b6e23` | Clara, servidor, testes. Já retomada depois da passagem |
| Marketing · PM do setor | `local_529a071e-72d3-4a27-bdd6-287459ddd08d` | Site e marca |
| Estratégia · PM do setor | `local_56f174c8-99bf-4ded-b6c8-60f659fb45ab` | Jurídico, finanças, sociedade |
| Vendas · PM do setor | `local_3a8b9cd1-2031-47b0-a184-a23bf3da4d92` | Pilotos e funil |
| Testes Pacote E Clara: Cancelar | `local_c9f09efe-557f-48e0-ae55-22146d357c13` | Rodou o teste que falhou |
| Jev em modo sombra (Clara) | `local_f908b6b6-7a4c-4677-a98f-d5888666cb59` | Espera o commit do Pacote E; a vigia no Git só funciona com o app aberto e dispara com qualquer commit em `gerar_fluxos.py` |
| Teste | `local_9749ef78-8e86-4d89-a6f2-cd6e7cb7295d` | Dúvidas gerais e o prompt desta passagem |
| Organização · arquivos | `local_18b4122b-e5f3-47eb-8dfb-1cc386480934` | Organizou arquivos e abriu os PMs de setor |
| Keshion: daily do PM (26/11) | `local_db8eb3ff-02d4-48c0-a74a-9bc1d7f09572` | Daily de hoje |
| Copiloto (técnico) | `local_c61d9430-a3e9-4f85-ad50-bc4e09c78d13` | Branch do copiloto |
| TypeSafe skill; Token economy; Economia de tokens | ver lista de conversas | Assuntos paralelos |

Esta conversa foi aberta por `local_87b957f9-6776-4f82-91be-9c13511f7568`. Entrega "não confirmada" a outra conversa costuma chegar depois: não reenviar sem conferir.

## 9. Erros e armadilhas

**Erros meus ou do PM**
- Escrevi por cima da tarefa errada no Notion (74) em 23/11 e precisei corrigir. Conferir o id antes de atualizar.
- Arquivei 30 conversas quando a Erica esperava menos.
- Perguntei mais de uma vez se a Vivian tinha voltado, por memória velha.
- Mostrei no daily visual só o número das tarefas.
- Expliquei de forma técnica demais (chave de teste, Pacote E) e a Erica não entendeu.
- Daily automático de 24/11 não pegou o que tinha acontecido na véspera: conferir antes de repetir pendência.
- Mandei repetir testes que o Codex já tinha feito (20/11): conferir o registro de rodadas antes.

**Armadilhas**
- Outras conversas escrevem na mesma pasta: mexer só nos meus arquivos; sem stash, reset ou troca de branch; commit só do que for conferido.
- Várias chamadas paralelas ao Notion dão erro "no verdict": repetir sozinha.
- O número do WhatsApp que está no site hoje é o do chip da demo: não publicar com ele; não tirar esse número do WhatsApp do celular nem remover o "aparelho conectado".
- Publicar fluxo é import e publish, nunca reiniciar o n8n.
- Não prometer "passou" sem ler o registro do teste.
- Não prometer "API oficial" nem "sem bloqueio"; não citar clínica sem autorização por escrito.
