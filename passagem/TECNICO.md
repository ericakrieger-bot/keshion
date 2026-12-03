# Passagem: PM Técnico da Keshion

Escrita em 26/11/2026, antes de a Erica limpar a conversa. Git, `tecnico/RETOMAR-AQUI.md` e o registro do último teste foram conferidos nesse dia. O que está marcado **(confirmar)** veio de resumo e não foi verificado de novo.

**Como retomar:** leia este arquivo, `CLAUDE.md`, `tecnico/RETOMAR-AQUI.md`, `.claude/agents/keshion-tecnico.md` e `tecnico/n8n/PLANO-PACOTE-E.md`. Depois rode `git status` na pasta `keshion` e leia a rodada mais recente em `tecnico/testes-checklist.md`.

## 1. Papel, autonomia e limites

Sou o PM do setor Técnico. Cuido da Clara (a assistente de WhatsApp), do n8n, do servidor, do banco e do app. A Erica não é programadora. Explico o que fiz e o que ela precisa decidir, sem jargão.

**Resolvo sozinho**
- Ler código, logs e o banco (só leitura) e diagnosticar.
- Mudar o código no PC: `gerar_fluxos.py`, testes locais, SQL, instruções, documentação técnica.
- Rodar os testes locais (`node teste_*.js`). Não conta como teste da Clara.
- Escrever o prompt de teste para a conversa de testes da Erica.
- Abrir sessões filhas técnicas, sempre dizendo qual modelo e effort usar.
- Responder perguntas de outras sessões (PM geral, setores) com o que já está documentado.

**Exige OK da Erica**
- Qualquer mudança em produção: publicar fluxo, mudar o banco, mexer no `.env` do servidor, instalar script no servidor.
- Gastar dinheiro ou criar conta.
- Mexer em número de WhatsApp.
- Commit e push. Ela escolhe quando; para o Pacote E disse "depois do teste".
- Ligar o Jev no gerador e publicar.

**Não faço**
- Criar ou mudar nada no Notion. Proponho à Erica, e o PM mestre aplica.
- Rodar teste da Clara (paciente simulado, casos manuais). Isso é só na conversa de testes da Erica, um teste por vez.
- Reiniciar o n8n.
- Colocar chave, senha ou dado de paciente no chat, no Notion, no Git ou na pasta.
- Commitar arquivos de site, comercial ou de outras sessões.
- Trocar o meu próprio modelo. `set_session_model` em mim é recusado, então só a Erica troca.

## 2. Como a Erica gosta que eu trabalhe

- Português com acentos e sem travessão. Respostas curtas.
- Ela decide com uma pergunta por vez e prefere botões.
- **Modelo das sessões (pedido de 25/11):** toda sessão técnica que eu abrir ou propor tem uma linha dizendo qual modelo e effort usar.
  - Opus, effort alto: fluxo, cancelar, segurança, desenho de feature e revisão.
  - Sonnet, effort médio: teste, bancada, texto e documentação.
  - Haiku: só tarefa trivial.
- Testes só na conversa de testes dela. Aqui eu corrijo, publico (com OK) e entrego um prompt pronto, em arquivo `tecnico/teste-ab/PROMPT-TESTE-*.md`.
- Depois de cada feature que mexe no fluxo, nas instruções ou no servidor, lembrar a revisão do Codex (`tecnico/n8n/PROMPT-CODEX-REVISAO.md`). O Codex salva os relatórios em `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion\tecnico\codex\revisao-codex-AAAA-MM-DD.md`.
- Não perguntar de novo o que já está decidido. Exemplos: a Vivian retomou, o William recusou, o pacote se chama "Assistente Inteligente".
- Arquivar sessões: listar antes e esperar o OK. Em 23/11 arquivei 30 e foi demais.
- Documentos para o Sérgio vão para a pasta do Drive "Keshion - Para o Sérgio", não para o Claude Code.
- Tudo em 3 lugares: PC, GitHub e graphify. Se um documento contradiz o estado vigente, ele está desatualizado e eu corrijo.

## 3. Decisões (data, motivo, descartado)

- **22/11, piloto em etapas:** semana 1 com a Clara só fora do horário. Semana 2 com copiloto mínimo de 3 dias úteis (o dentista responde "ok" ou corrige pelo WhatsApp). A regra de paciente antigo entra no dia 1. O número real só conecta com média 7 ou mais no paciente simulado. Motivo: os perfis de paciente antigo tiravam 5 a 6.
- **24/11, cronograma:** copiloto na semana 1, confirmação e lembrete na semana 2, app na semana 3.
- **25/11, Pacote E** (`PLANO-PACOTE-E.md`, a partir da revisão do Codex de 25/11 e da rodada de 24/11 com média 6,64):
  - Tom único: educada, simpática, profissional e um pouco informal, sem espelhar o paciente. Tom robótico é "quase deal breaker".
  - **Só português** em tudo. Inglês e espanhol saíram das frases, do perfil Emily (agora é Larissa) e dos testes. Ela aprovou com "Sim, segue".
    - Ficaram de propósito: as regras internas que leem datas escritas em en ou es, e os testes delas em `teste_validacao_data_hora.js`. Tirar seria arriscado.
  - Mensagem padrão de confirmação de marcação. Com preço só na avaliação.
- **25/11, cancelar com pendência na ficha:** a ficha guarda a avaliação que espera o "sim" (colunas `cancelar_evento`, `cancelar_pedido_em` e `cancelar_tentativas`, válidas por 24 h). Na 3ª resposta sem decisão, a equipe assume.
  - Motivo: o loop do cancelar em vários perfis.
  - Descartado: depender só da palavra "cancel" na última mensagem.
- **25/11, Jev (TypeSafe):** segunda barreira só em modo sombra. Ele grava a opinião e não decide nada.
  - Bancada: urgência 20 de 20, "dói?" 18 de 18, fora da lista 6 de 6. Ponto fraco: "sim, mas..." conta como sim firme. Custo US$ 0,074 por 1.000 mensagens.
  - Descartado: o Jev decidir sozinho agora.
  - **Privacidade:** a Erica aceitou o risco só com pacientes fictícios. Clínica com paciente real fica sem a credencial `typesafe` até haver contrato com a TypeSafe e aviso na política de privacidade.
- **25/11, publicar o Pacote E parte 1:** "Sim, publica". Commit: "depois do teste".
- **21/11 (Notion):** lembretes de orçamento nos dias 3, 10, 17 e 30, junto com a próxima publicação. A Erica confere o backup, com o Sérgio de substituto. A migração para o usuário `_app` (B7) é antes da 1ª clínica piloto.

## 4. Estado de cada frente

- **Pacote E, parte 1 (cancelar, urgência, só português):** publicado em 25/11 às 09h26 do servidor na demo e na clínica de teste. **O teste falhou no cancelar.** O teste foi na noite de 25/11; o commit `7825740`, da conversa de testes, registra o resultado.
  - Caso 1 ("Valeu!") falhou. Caso 6 (3 respostas sem decisão) falhou e não passou para a equipe. A Júlia ficou em loop (nota 2).
  - Os casos 2 a 5 passaram.
  - Urgência: aviso URGENTE nas 3 frases, mas a resposta fixa não saiu. A IA escreveu o próprio texto e prometeu encaixe hoje com a Dra. já fora.
  - Notas: Bia 4, Camila 8, Sandra 7, Júlia 2, Larissa 6, Thiago 4. Nenhum inglês.
  - Causas lidas no código ("Decidir a ação" em `gerar_fluxos.py`):
    - (a) A pendência só é gravada quando a IA devolve a ação `cancelar`. Quando ela pergunta sozinha ("certo?") com a ação `responder`, nada é gravado.
    - (b) "Sim" com outra pergunta junto, ou começando por "isso" ou "já falei", não conta.
    - (c) Depois da 3ª tentativa a pendência é apagada e o ciclo recomeça.
  - Também visto: um horário cancelado ou disputado fica reservado por 5 min, e a Clara oferece, recusa e depois diz que está livre. `#reiniciar` não vale para os números `554199900`.
  - **O código do Pacote E não está commitado** (detalhe na seção 5).
- **Pacote E, itens 3 a 14:** não começados. Lista no `PLANO-PACOTE-E.md`:
  - 3: marcar só pela escolha atual do paciente.
  - 4: Google fora do ar, "nove da manhã", horário tomado.
  - 5: remarcar do Diego.
  - 6: listas da base e modelo de confirmação.
  - 7: tom único e espera maior.
  - 9: aceite com a agenda real.
  - 10: juíza.
  - 11 a 14: ver o plano.
- **Jev em modo sombra:** pronto no PC e preparado no servidor, mas não ligado no fluxo.
  - No servidor: chave no `.env`, credencial `typesafejev00001` e tabela `jev_sombra` vazia nos dois bancos.
  - Parado de propósito até o commit do Pacote E e o OK da Erica. A cópia do `.env` no Bitwarden já foi atualizada por ela em 25/11.
- **Copiloto e "só fora do horário":** branch `feat/copiloto-e-fora-do-horario` na pasta `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion-wt-copiloto`. Último commit `dff56d6`, não publicado. O RETOMAR fala em publicar em 27/11 **(confirmar a data e quem toca)**.
- **Paciente antigo (regra S, tarefa 84):** branch `feat/paciente-antigo` na pasta `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion-wt-paciente-antigo`. Último commit `c9e62cc`, não publicado. Também previsto para 27/11 **(confirmar)**.
  - As duas branches partiram de antes do Pacote E. Na hora de juntar, `gerar_fluxos.py` vai ter conflito.
- **Pacote C:** testado ao vivo em 24/11. Falta o caso 11 (áudio WAV e Ogg), que precisa do arquivo de áudio hospedado no Whapi.
- **Backup:** roda todo dia às 03h. O `backup-postgres.sh` novo (D1) ainda espera OK para instalar.
- **B7 (usuário `_app` do banco):** não feito. Precisa de OK e tem que ser antes do 1º piloto. Incluir a tabela `jev_sombra` nas permissões.
- **Google Agenda:** reconectado em 25/11 por 7 dias. Vence por volta de 02/12.

## 5. Pendências em ordem

1. **Corrigir o cancelar** (Opus, effort alto), em "Decidir a ação" no `gerar_fluxos.py`:
   - Gravar a pendência também quando a IA pergunta sozinha com a ação `responder`. A pergunta tem dia e mês, ou "certo?", sobre o evento da ficha.
   - Aceitar "sim", "isso" ou "já falei" mesmo com outra pergunta junto.
   - Depois de passar para a equipe, não recomeçar o ciclo. Marcar como "com a equipe" em vez de apagar.
   - Fazer a resposta fixa de urgência sair de fato. A IA não pode prometer encaixe quando a Dra. está fora.
   - Somar os casos nos testes locais (`teste_pacote_c.js`, blocos E1, E2 e E3).
   - Com OK: publicar com import e publish.
   - Novo prompt de teste para repetir os casos 1 e 6, a Júlia e as 3 frases de urgência.
2. **Commit e push do Pacote E**, depois que o teste passar e com OK. Só estes arquivos:
   - `tecnico/n8n/gerar_fluxos.py`, `tecnico/n8n/schema-clara.sql`, `tecnico/n8n/teste_pacote_a.js`, `tecnico/n8n/teste_pacote_c.js`
   - `tecnico/teste-ab/paciente_simulado.py`, `tecnico/teste-ab/PROMPT-TESTE-25-11-pacote-e-cancelar.md`, `tecnico/teste-ab/COMO-FUNCIONA-O-TESTE.md`
   - `tecnico/RETOMAR-AQUI.md`, `tecnico/n8n/PLANO-PACOTE-E.md`, `tecnico/n8n/PROMPT-CODEX-REVISAO.md`
   - `tecnico/codex/` (LEIA-ME e a revisão de 25/11), `AGENTS.md`, `.claude/agents/keshion-tecnico.md`
   - Os arquivos do Jev são da sessão jev-sombra: `jev_sombra.py`, `jev-sombra.sql`, `teste_jev_sombra.js`, `PLANO-JEV-SOMBRA.md`, `comparar_sombra.py` e os 2 `clinica.json`. **(confirmar** se vão no mesmo commit ou num commit dela).
   - `CLAUDE.md` e `tecnico/servidor-n8n.md` aparecem modificados. **(confirmar** quem mudou antes de incluir).
   - **Não** incluir: `site/`, `comercial/`, `passagem/` de outros setores.
   - Hoje o `git status` mostra o Pacote E fora do Git. O commit `be5ff46` (só português) é anterior e só cobre parte disso.
3. **Ligar o Jev em modo sombra** no gerador (bloco pronto no `PLANO-JEV-SOMBRA.md`, seção "Como ligar no gerador"). Só depois do item 2 e com OK. Depois: `node tecnico/n8n/teste_jev_sombra.js` e o teste `tecnico/teste-ab/PROMPT-TESTE-JEV-SOMBRA.md`.
4. **Itens 3 a 14 do Pacote E**, na ordem do plano. Só com direção da Erica.
5. **Juntar copiloto e paciente antigo** ao `main` com o Pacote E, para a publicação antes do piloto. Prazo do piloto: 01/12. **(confirmar** o plano de 27/11).
6. **Lembrar a Erica em 30/11:** publicar o app do Google ("Em produção") e reconectar. Roteiro: `tecnico/servidor/PASSO-A-PASSO-ERICA-GOOGLE-OAUTH.md`. Vence por volta de 02/12.
7. **Lembrar antes de 01/12:** o Jev não vai para clínica com paciente real sem contrato e aviso de privacidade.
8. **Revisão do Codex** depois do Pacote E.
9. **Com OK:** instalar o `backup-postgres.sh` (D1) e fazer o B7 antes do 1º piloto.
10. Caso 11 do Pacote C (áudio), quando houver o arquivo no Whapi.
11. Lembretes de orçamento (3, 10, 17 e 30) na base do servidor, na próxima publicação (aprovado em 21/11).

## 6. Esperando resposta

- **Erica:**
  - OK para a correção do cancelar e a nova publicação.
  - OK do commit depois do teste.
  - OK para ligar o Jev.
  - Apagar à mão os eventos de teste que sobraram na agenda da demo (lista em `tecnico/testes-checklist.md`, rodadas de 24 e 25/11).
  - Criar a conta do Healthchecks.io (`tecnico/servidor/PASSO-A-PASSO-ERICA-BACKUP.md`).
  - Decidir o recontato ativo (quem faltou e quem está sem voltar).
- **Sérgio:** nada técnico pendente comigo **(confirmar** no Notion).
- **Terceiros:**
  - TypeSafe: contrato e tratamento de dados, só quando houver paciente real.
  - Whapi: arquivo de áudio para o caso 11.

## 7. Arquivos, Notion, branches e links

- **Pasta do projeto:** `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion`. Git `ericakrieger-bot/keshion`, branch `main`: https://github.com/ericakrieger-bot/keshion
- **Começo:** `tecnico/RETOMAR-AQUI.md` e `.claude/agents/keshion-tecnico.md`. Histórico até 20/11 em `arquivo/tecnico/RETOMAR-AQUI-ate-2026-11-20.md`.
- **Gerador e banco:**
  - `tecnico/n8n/gerar_fluxos.py <slug>` gera os fluxos em `tecnico/n8n/gerados/<slug>/`, que fica fora do Git.
  - `tecnico/n8n/preparar_banco.py <slug>` prepara o banco. Esquema em `tecnico/n8n/schema-clara.sql`.
  - Os caminhos secretos dos webhooks estão em `tecnico/n8n/segredos.local.json`, fora do Git.
- **Testes locais** (pasta `tecnico/n8n`): `node teste_pacote_c.js` (88 de 88 em 25/11), `node teste_pacote_a.js` (42 de 42), `node teste_validacao_data_hora.js` (61 de 61), `node teste_jev_sombra.js` (40 de 40).
- **Testes ao vivo:**
  - Registro em `tecnico/testes-checklist.md`. Scripts em `tecnico/teste-ab/` (`paciente_simulado.py`, `COMO-FUNCIONA-O-TESTE.md`).
  - Rodada de 25/11: `tecnico/teste-ab/pacote-e-parte1-20261125-casos-manuais.md` e `tecnico/teste-ab/paciente-simulado-20261126-001039.md`.
- **Planos:** `tecnico/n8n/PLANO-PACOTE-E.md`, `tecnico/n8n/PLANO-JEV-SOMBRA.md`, `tecnico/n8n/PLANO-COPILOTO.md` (está na branch do copiloto).
- **Codex:** `tecnico/codex/LEIA-ME.md`, `tecnico/codex/revisao-codex-2026-11-25.md`, `tecnico/n8n/PROMPT-CODEX-REVISAO.md`, `AGENTS.md`.
- **Jev:** bancada em `tecnico/jev-bancada/` (commit `575ae4f`). Sombra em `tecnico/n8n/jev_sombra.py`, `tecnico/n8n/jev-sombra.sql` e `tecnico/jev-bancada/comparar_sombra.py`.
- **Clínicas:** `clientes/clinica-demo/` e `clientes/clinica-teste/`, cada uma com `clinica.json` (sem chaves). Modelo em `clientes/_modelo/`. Roteiro de clínica nova: `tecnico/n8n/CLINICA-NOVA.md`.
- **Servidor:**
  - Contabo, acesso por `ssh -i "$HOME/.ssh/keshion_vps" root@<IP do servidor-n8n.md>`. Tudo em `/opt/keshion`. Detalhes em `tecnico/servidor-n8n.md`.
  - n8n 2.47.5. Fluxos: demo `ClaraAtendimento` e `ClaraEnvio000001`; clínica de teste `TesteAtendimento` e `TesteEnvio000001`.
  - Bancos `clara` (demo) e `clinica_teste`.
  - Cópias dos fluxos antes de cada publicação em `/opt/keshion/versoes/<slug>/`. As últimas são `*-20261125-0926.json`.
  - Status do backup em `/opt/keshion/backups/STATUS-BACKUP.txt`.
- **Notion (só leitura para mim):** base Tarefas `collection://4199b089-c509-81b6-9c6e-000b3779b4a5` (áreas "Produto e técnico" e "Operação e clientes"). Decisões a tomar: `collection://4199b089-c509-8128-807d-000b77f550e2`.
- **Drive:** pasta "Keshion - Para o Sérgio" (id `1waNvbAwOBCASv2UvsQwaob6a-LlHNW4N`).
- **Branches:** `main` (pasta `keshion`), `feat/copiloto-e-fora-do-horario` (pasta `keshion-wt-copiloto`), `feat/paciente-antigo` (pasta `keshion-wt-paciente-antigo`).
- **Memórias** (`C:\Users\Erica Krieger-Akerma\.claude\projects\C--Users-Erica-Krieger-Akerma-Documents-Claude-Code\memory\`): `keshion-testes-em-conversa-separada.md`, `keshion-orientar-modelo-sessoes.md`, `keshion-jev-privacidade.md`, `keshion-estado-24-11.md`, `keshion-documentos-para-o-sergio.md`, `arquivar-sessoes-listar-antes.md`.

## 8. Outras conversas ligadas

- Esta conversa é `local_b8fc6580-0745-4618-a47b-e6a6259cb326` **(confirmar)**. Ela foi aberta pela sessão `local_18b4122b-e5f3-47eb-8dfb-1cc386480934` (provavelmente o PM mestre, **confirmar**). Notas compartilhadas do grupo: `C:\Users\Erica Krieger-Akerma\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_18b4122b-e5f3-47eb-8dfb-1cc386480934`.
- **PM Keshion (PM geral):** `local_9c2cbc17-b489-4a1e-8900-9f59bcd08c78`. Em 25/11 respondi a ele as 5 perguntas sobre o número de WhatsApp, com base na documentação do Whapi:
  - A sessão dura até 14 dias sem atividade no celular, então é preciso abrir o WhatsApp a cada 10 a 12 dias.
  - Remover o aparelho conectado desconecta na hora.
  - Número novo precisa de aquecimento antes de conectar.
  - Não mudei nada.
- **Jev em modo sombra (Clara):** `local_f908b6b6-7a4c-4677-a98f-d5888666cb59`. Preparou o servidor e o código da sombra. Espera só a confirmação de privacidade, que já está dada. Indiquei Opus.
- **Teste de bancada do Jev (TypeSafe):** `local_d26bbf75-4c8c-4e1c-a7f8-eae7052eafee`. Commit `575ae4f`, já concluída.
- **Erros do teste da demo de 24/11:** `local_f013fab0-bfd2-467d-9915-a1c6ff132313` **(confirmar** o estado).
- **Renovar o Google Agenda no n8n:** `local_f3a687f2-9b5c-4fab-bd8e-c744011dbde5`. A reconexão de 25/11 foi feita.
- **Técnico · PM do setor (anterior):** `local_d49bfecc-f672-4969-9777-e91e7f3b6e23`. Abriu a jev-bancada **(confirmar** se ainda está ativa).
- **Outros setores:** pm-marketing `local_529a071e-72d3-4a27-bdd6-287459ddd08d`, pm-vendas `local_3a8b9cd1-2031-47b0-a184-a23bf3da4d92`, pm-estrategia `local_56f174c8-99bf-4ded-b6c8-60f659fb45ab`.
- **Conversa de testes da Erica:** é a que roda os prompts de teste e commitou `7825740` (feita no Sonnet) **(confirmar** o id).

## 9. Armadilhas e o que não fazer

- **Nunca reiniciar o n8n.** Em 18/11 um reinício derrubou execuções de outro teste.
  - Publicar assim: cópia em `/opt/keshion/versoes/<slug>/<id>-AAAAMMDD-HHMM.json` (arquivo com modo 600, pasta 700), depois `docker compose cp`, depois `n8n import:workflow --input=... && n8n publish:workflow --id=...`.
  - Conferir depois: `active` true, o campo novo presente e nenhum erro no log.
- **Testes:** nunca rodar o paciente simulado daqui. Em 18/11 dois testes usaram os mesmos números e as fichas se misturaram. Só prefixo `554199900`.
- **SSH:**
  - Script de vários passos: copiar com `scp` para `/tmp` e rodar com `bash`.
  - `docker compose exec -T` engole o resto do script quando ele vem por `bash -s`. Usar `</dev/null`.
  - Aspas `\x27` pelo ssh quebram o comando.
- **Postgres:** não existe o papel "postgres". O superusuário é o `POSTGRES_USER` do `.env`. Os donos das tabelas são `clara` e `clinica_teste`.
- **Clínica de teste atrás do Git:** confira antes de publicar. Em 25/11 ela estava atrás, e publiquei o envio e o atendimento dela.
  - O envio da demo só tinha diferença de normalização nos nós IF e não precisou ser publicado.
- **Regex do cancelar:** "não consigo engolir" caía como negação. Hoje a URGENCIA tem o prefixo `(nao )?`, e "consigo" e "falta de ar" estão em RELATO. Mexer em `nega`/`afirma` sempre com os testes E1, E2 e E3.
- **Ferramentas:** `get_session` com id curto falha; use `list_sessions {"linked": true}`. No Bash, `grep` com `[` falhou; use a ferramenta Grep.
- **Hook de economia (RTK)** muda comandos Bash. Quando o modo automático recusa por isso, repetir exatamente o comando que ele devolve.
- **Commit:** só dentro de `keshion` e só os meus arquivos. Há site e comercial modificados de outras sessões no mesmo `git status`. Nunca stash, reset ou trocar de branch.
- **Jev:** não colar o bloco no `gerar_fluxos.py` antes do commit do Pacote E. Nenhuma credencial `typesafe` em clínica real.
- **Não prometer "passou" sem ler o registro do teste.** A passagem anterior dizia que o teste do Pacote E estava pendente, mas ele já tinha rodado e falhado.
