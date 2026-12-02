# Retomar aqui (Keshion · automações da Clara)

Atualizado em 30/11/2026. Ler só este arquivo para começar; abrir os outros só quando a tarefa pedir.
Histórico completo até 20/11 (pacotes A a D, resultados de cada rodada, custos): `arquivo/tecnico/RETOMAR-AQUI-ate-2026-11-20.md`.

## Decisão da Erica em 27/11: piloto sem data e "Pacote antes do piloto" (vale sobre as datas abaixo; o pacote foi publicado em 30/11, bloco abaixo)

- **O piloto de 01/12 foi adiado e está sem data**: ainda não há clínica combinada (Vivian sem data de reunião; convite plano B em rascunho). Onde este arquivo fala em "até 30/11", "publicação de 27/11" ou "piloto de 01 a 31/12", leia como plano antigo.
- **Um pacote só, com uma publicação e um teste ao vivo.** As correções são feitas uma a uma no PC, cada uma com o seu teste local; depois sai uma publicação única na demo e na clínica de teste, e uma rodada ao vivo na conversa de testes (os 22 perfis como marco, meta de média 7). Ao vivo, repetir só o caso que falhar.
- **O que entra no pacote (5 partes):**
  1. As decisões de 26/11 (seção abaixo): dor sem oferta de encaixe, "dói?" separado de "estou com dor", sem "melhore logo", cancelar com uma confirmação só.
  2. Confirmação e lembrete de consulta (48 h, véspera e 2 h antes). Ainda não existe código: é a única parte nova.
  3. Modo "só fora do horário" (branch `feat/copiloto-e-fora-do-horario`, commits 26a8539 e dff56d6).
  4. Copiloto mínimo (mesma branch).
  5. Regra de paciente antigo, regra S, com 8 perfis de teste (branch `feat/paciente-antigo`, commit c9e62cc).
- **O que sai do pacote:** os lembretes de orçamento (dias 3, 10, 17 e 30) voltam depois (proposta de prazo 20/12 para a tarefa 29). O Jev segue só em modo sombra até 03/12, sem mudar nada no ar.
- **Atenção técnica:** as duas branches nasceram antes do Pacote E e do Jev (bases 50f32d6 e 7f0cf5d). O `gerar_fluxos.py` mudou nos dois lados (cerca de 280 linhas cada), então juntar a branch do copiloto à `main` vai dar conflito e precisa de cuidado.
- **Quando:** a conversa técnica começa em 29/11, depois das 19h (Opus, effort alto), com o prompt `tecnico/n8n/PROMPT-TECNICA-29-11-pacote-antes-do-piloto.md`.
- **Antes do teste ao vivo:** o Google Agenda da demo vence por volta de 02/12 (tarefa 98: publicar o app do Google e reconectar).

## Onde estamos

A Clara (assistente de WhatsApp da clínica demo da Dra. Suzana) **roda no n8n próprio desde 12/11/2026**. O Make está desativado (cenários só desligados; cópias em `arquivo/make/`). **Desde 17/11, cada clínica tem banco, fluxos e credenciais próprios**, gerados a partir de um arquivo por clínica.

**Rumo (21 e 22/11):** o piloto da Dra. Vivian foi suspenso em 20/11, mas ela **retomou o contato (24/11)** e o material do piloto é para ela e o Dr. Eduardo Ramina. **Cronograma de 24/11:** copiloto na semana 1, confirmação e lembrete na semana 2, app na semana 3 (abaixo ainda aparece o plano antigo: semana 2 e 3). Os pilotos agora são com clínicas que a Erica e o Sérgio conhecem: o 1º combinado até 30/11, o 2º e o 3º até 15/12, entrando na semana 2 do 1º. O 1º piloto roda de 01 a 31/12, como clínica parceira. Semana 1 com a Clara **só fora do horário**; semana 2 com **copiloto mínimo de 3 dias úteis** (o dentista responde "ok" ou corrige pelo WhatsApp). A regra de paciente antigo entra já no dia 1 (decisões de 22/11). Estrutura completa: `comercial/piloto/estrutura-piloto-conhecidos.md`.

| Peça | Onde |
|---|---|
| Servidor | Contabo 169.58.41.107, `ssh -i ~/.ssh/keshion_vps root@169.58.41.107`, tudo em `/opt/keshion` (n8n 2.47.5, Postgres 16.15, Caddy 2.11.9). Detalhes: `tecnico/servidor-n8n.md` |
| n8n | https://n8n.169-58-41-107.sslip.io · demo: `ClaraAtendimento` e `ClaraEnvio000001` · clínica fictícia de teste: `TesteAtendimento` e `TesteEnvio000001` · lembretes (desde 30/11): `ClaraLembrete001` e `TesteLembrete001` |
| Clínicas | uma pasta por clínica em `clientes/<slug>/` com `clinica.json` (sem chaves), instruções e base. Modelo em `clientes/_modelo/`. Roteiro de clínica nova: `tecnico/n8n/CLINICA-NOVA.md` |
| Fonte dos fluxos | `tecnico/n8n/gerar_fluxos.py <slug>` (fluxos) e `tecnico/n8n/preparar_banco.py <slug>` (banco). Saída em `tecnico/n8n/gerados/<slug>/`, fora do Git. Como a Clara está montada: `tecnico/n8n/LEIA-ME.md` |
| Caminhos dos webhooks | secretos, um por clínica, em `tecnico/n8n/segredos.local.json` (fora do Git) |
| Dados | Postgres, um banco por clínica (`clara` = demo, `clinica_teste` = teste). Tabelas: `pacientes`, `config`, `mensagens_recebidas`, `saidas_teste`, `reservas_horario`, `jev_sombra`, `lembretes` e `copiloto_pendentes` |
| Instruções e base | `clientes/<slug>/` (demo: `instrucoes-sarah.md` e `base-clinica.md`). Depois de mudar, rodar `preparar_banco.py <slug>` e aplicar o SQL no banco da clínica |
| Testes | lista e registro de rodadas em `tecnico/testes-checklist.md`; scripts em `tecnico/teste-ab/`. Números com prefixo `554199900` nunca saem pelo WhatsApp. **Um teste por vez e só na conversa de testes da Erica** |
| Backup | todo dia às 03h, criptografado, no Google Drive da conta da demo (30 dias). Resultado em `/opt/keshion/backups/STATUS-BACKUP.txt`. Restauração: `tecnico/servidor-n8n.md`, seção Backup |

## 02/12: próximo pacote pronto na branch (NADA publicado)

- **Na branch `feat/pacote-antes-do-piloto` (pasta `keshion-wt-pacote`):** itens A a E, G, H e J do `tecnico/n8n/PLANO-PROXIMO-PACOTE.md`. Destaques: sem lembrete de 48 h; recusa de lembretes; número de fora com +código do país; agenda de 5 dias; recesso conta como fechado; resposta descartada quando chega mensagem nova no meio (responde tudo junto); mensagem de empresa vai para a equipe com frase neutra (caso Numio).
- **Testes locais verdes nas duas clínicas:** lembretes 131, Pacote C 136, copiloto 77, Pacote A 42, data e hora 61 + 32, próximo pacote 20, Jev 44.
- **Item F feito em 02/12:** SQL testado num banco descartável do servidor (12 de 12, `tecnico/n8n/teste-sql-banco-descartavel.md`); banco apagado e conferido.
- **Item I1 pronto para aplicar:** usuários limitados `clinica_teste_app` e `clara_app` (`tecnico/n8n/USUARIO-LIMITADO.md`), junto com a publicação, clínica de teste primeiro. Nada aplicado.
- **Falta:** push da branch (com OK); OK para publicar e aplicar o I1; teste único (`tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md`); revisão Codex. 

## 30/11, noite: próximo pacote em construção (NADA publicado)

- **Respostas da Erica:** frase "Só para eu entender..." aprovada; texto da base aprovado; **tirar o lembrete de 48 h** (fica a véspera, que pede confirmação, e o de 2 h, só aviso); itens 7 a 10 do Codex e o que couber de 11 a 15 vão **todos juntos no próximo pacote, com um teste só no fim**; push liberado (a confirmar aqui na sessão técnica).
- **Já feito na branch:** retirada do 48 h (`lembretes.py`, `teste_lembretes.js`, base da demo, nota no `PLANO-LEMBRETES.md`). Testes locais verdes nas duas clínicas.
- **Plano completo e decisões pendentes:** `tecnico/n8n/PLANO-PROXIMO-PACOTE.md` (inclui a lista das falhas do Codex que são decisão aprovada, como L06 e H02).

## 30/11, 14h57 a 15h04 do servidor: correções da revisão Codex PUBLICADAS (demo e clínica de teste)

- **O quê:** correções dos problemas 1, 2, 3, 4, 5, 6, 11, 13 e 14 do relatório `tecnico/codex/revisao-codex-2026-11-30.md` (evidências em `tecnico/codex/evidencias-2026-11-30/`), na branch `feat/pacote-antes-do-piloto` (pasta `keshion-wt-pacote`). Resumo e passo a passo: seção "Rodada 2" de `tecnico/n8n/PLANO-PUBLICACAO-pacote-antes-do-piloto.md`.
- **Em uma linha cada:** "sim" só cancela se respondeu a pergunta de cancelar; resposta ao lembrete só conta quando é sobre ele e vale para evento + horário; lembrete só conta como enviado depois que sai; queixa de dor sempre vai para a dentista; copiloto grava o lembrete só na aprovação e não manda sugestão velha; número da agenda na mesma linha; perfis, juíza e base alinhados; apóstrofo no nome não quebra o fluxo.
- **Testes locais:** lembretes 102/102, Pacote C 136/136, copiloto 77/77 (demo e teste), Pacote A 42/42, data e hora 32, Jev 44/44, cadastro 10/10 e 19/19. Banco sem tabela nem coluna nova.
- **Publicado com OK da Erica** (sem reiniciar o n8n): base nova nas duas clínicas (anteriores em `_base_anterior_20261130_1457` e `_instrucoes_anterior_20261130_1457`); fluxos na ordem Envio, Atendimento, Lembretes: `TesteEnvio000001`, `TesteAtendimento`, `TesteLembrete001`, `ClaraEnvio000001`, `ClaraAtendimento`, `ClaraLembrete001`. Conferência: mensagem de teste respondida nas duas clínicas (finais 973 e 974), o nó novo "Lembrete: marcar enviado" do Envio rodou sem erro, nenhuma execução com erro; rodadas de lembretes das 15h30 (teste) e 15h33 (demo) sem erro, nenhum lembrete na janela.
- **Voltar atrás:** cópias de 30/11 às 14h57 em `/opt/keshion/versoes/<slug>/` (`<id>-20261130-1457.json`, os 6 fluxos): import e publish, sem reiniciar. Base: copiar de `_base_anterior_20261130_1457`.
- **Ainda precisa do OK da Erica (os textos já estão no ar e podem mudar):** (2) o texto novo "Só para eu entender: você consegue vir à sua consulta <dia, hora>?"; (3) o texto novo da base sobre lembretes ativos; (4) decidir os itens 7 a 10 do Codex (destinatário pelo marcador, `false` não desliga o fluxo, recesso no modo fora do horário, busca de 72 h no feriado): agora ou no próximo pacote.
- **Depois de publicar:** teste único com `tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md` (reescrito: casos do Codex e 22 perfis). Antes, renovar o Google (~02/12).

## 30/11, 08h03 a 08h38 do servidor: Pacote antes do piloto PUBLICADO (demo e clínica de teste)

- **Publicado com OK da Erica**, a partir da branch `feat/pacote-antes-do-piloto` (pasta `Documents\Claude Code\keshion-wt-pacote`), sem reiniciar o n8n. SQL aplicado em `clinica_teste` e `clara` (tabelas `lembretes` e `copiloto_pendentes`, colunas `lembrete_evento` e `lembrete_em`, instruções e base novas; anteriores em `_instrucoes_anterior_20261130` e `_base_anterior_20261130`). Fluxos importados e publicados: `TesteEnvio000001`, `TesteAtendimento`, `TesteLembrete001` (novo), `ClaraEnvio000001`, `ClaraAtendimento`, `ClaraLembrete001` (novo).
- **Conferência:** uma mensagem de teste em cada clínica (finais 971 e 972) respondida certo; rodada do `TesteLembrete001` às 08h36 sem erro, leu a agenda (a mesma da demo) e só achou número de teste (final 805), nenhum real. Por isso `config.lembretes = sim` na demo (a demo envia de verdade).
- **Voltar atrás:** cópias de 30/11 às 08h03 em `/opt/keshion/versoes/<slug>/` (`TesteEnvio000001-20261130-0803.json`, `TesteAtendimento-...`, `ClaraEnvio000001-...`, `ClaraAtendimento-...`): import e publish, sem reiniciar. Lembretes: `config.lembretes = nao` ou `n8n unpublish:workflow --id=ClaraLembrete001`.
- **Lição da publicação:** arquivo copiado para dentro do contêiner com permissão 600 de root dá `EACCES` no import; fazer `chown node` no contêiner antes do import.
- **Próximo:** teste ao vivo na conversa de testes com `tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md`; antes, renovar o Google (~02/12). Revisão do Codex sobre o pacote.

Uma publicação e um teste só para as 5 partes:
1. **Decisões de 26/11:** dor vai direto para a Dra. Suzana, sem encaixe; "dói?" separado de "estou com dor" (vale o que a pessoa sente: "dói pra engolir depois da extração?" é queixa); sem "melhore logo"; cancelar com uma confirmação só, sem perguntar de novo quando o paciente muda de assunto.
2. **Paciente antigo:** regra S nas instruções.
3. **Só fora do horário** e 4. **copiloto mínimo** (vieram da branch `feat/copiloto-e-fora-do-horario`, com os textos da parte 4 aprovados em 30/11). Ficam desligados até as chaves `no_horario` e `fora_do_horario` serem gravadas no banco.
5. **Lembretes de consulta:** fluxo novo (`ClaraLembrete001` na demo, `TesteLembrete001` na clínica de teste), a cada 30 minutos, das 8h às 20h. 48 h antes (só se a consulta foi marcada há mais de 24 h), véspera às 18h (sábado 12h) e 2 h antes; aviso "Consulta sem confirmação" para a equipe uma vez. Resposta "confirmo / não vou / remarcar" decidida no atendimento: avaliação da Clara segue o cancelar de hoje; consulta da equipe vai para a equipe. Tabela nova `lembretes` e colunas `lembrete_evento` e `lembrete_em` na ficha. Liga e desliga por `clinica.json` (`lembretes.ligado`) ou pela chave `lembretes` na `config`. Plano: `tecnico/n8n/PLANO-LEMBRETES.md`.

- **Testes locais (todos passaram):** Pacote A 42/42, Pacote C 121/121 (demo e teste), data e hora 61 e 32, Jev 44/44, copiloto 69/69, lembretes 70/70 (demo e teste), cadastro 7/7 e 19/19. O SQL novo **não** rodou num Postgres (o PC não tem): a clínica de teste vai primeiro.
- **Publicação (com OK da Erica):** `tecnico/n8n/PLANO-PUBLICACAO-pacote-antes-do-piloto.md`. SQL antes do import (o atendimento novo lê as colunas novas). Clínica de teste primeiro. A demo envia de verdade: olhar os 3 próximos dias da agenda antes de ligar os lembretes.
- **Teste depois da publicação:** `tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md` (5 partes, 8 antigos, 22 perfis com meta 7, copiloto na clínica de teste, lembretes ao vivo entre 18h e 19h30).
- **Falta:** juntar na main e push; renovar o Google (~02/12) antes do teste; revisão do Codex; a dentista escrever as respostas "Dói?" por procedimento (hoje a base tem um texto geral); a base ainda diz "Confirmação e lembretes automáticos: ainda não estão ativos nesta clínica" (trocar pelo texto novo, com OK da Erica).

## 26/11, 07h22 do servidor: correção do cancelar e Jev em modo sombra publicados (demo e clínica de teste)

O "Jeito 1" aprovado pela Erica em 26/11: uma publicação só e um teste só. **Teste rodado em 26/11 (07h31 a 08h18): passou** (casos 1 e 6, 3 urgências, 2 controles, Júlia sem loop com nota 6, Jev 25 de 25). Registro em `tecnico/testes-checklist.md`; conversas e quadro do Jev em `arquivo/testes-2026-11/cancelar-jev-20261126-casos-manuais.md`. **Próximo:** revisão do Codex (os commits do Pacote E e do Jev já foram feitos em 26/11 à noite e estão no GitHub).
- **A olhar:** pendência não gravada quando a Clara pergunta "manter ou cancelar?"; Júlia com "dói? + sensibilidade" tratado como dor; "dói pra engolir depois da extração?" ainda promete encaixe, e o Jev lê como pergunta (não ligar o "dói?" sem ajustar); Jev não opina no cancelar quando a última fala da Clara não tem "?".

- **O que entrou** ("Decidir a ação" em `tecnico/n8n/gerar_fluxos.py`):
  - (a) a pendência do cancelar é gravada também quando a própria IA pergunta com a ação `responder` ("é a de terça, 01/12, às 9h, certo?"). Dúvida sobre a regra ("com quanto tempo de antecedência?") não abre pendência;
  - (b) "sim", "isso", "já confirmei / já falei / já disse" e "pode cancelar" valem mesmo com outra pergunta junto. "não sei" e "ainda não sei" contam como dúvida, não como "manter". "prefiro reagendar" ou "outro horário" não cancelam e limpam a pendência. "não cancele não, pode deixar marcado" mantém;
  - (c) na 3ª resposta sem decisão, a equipe assume e a ficha fica "com a equipe" (`cancelar_tentativas = 99`), sem apagar. A Clara não volta a perguntar; só um pedido firme ("cancela aí") cancela; vale 24 h;
  - (d) urgência: a resposta fixa sai sempre, também quando a IA já tinha escolhido "humano". Para engolir, respirar e falta de ar, manda ao pronto-socorro ou 192. Sem promessa de encaixe;
  - Jev em modo sombra ligado no gerador (bloco do `PLANO-JEV-SOMBRA.md`). Só a demo e a clínica de teste têm a credencial `typesafe`. A pergunta do cancelar para o Jev agora também liga com a pendência na ficha.
- **Testes locais:** `teste_pacote_c.js` 118 de 118 (demo e clínica de teste), `teste_pacote_a.js` 42 de 42, `teste_validacao_data_hora.js` 61 e 32, `teste_jev_sombra.js` 43 de 43. Para o do Jev: `python gerar_fluxos.py clinica-demo`, depois com `--jev-teste` e com `--sem-jev` (novo em 26/11: a demo já tem a credencial).
- **No servidor:** `ClaraAtendimento` e `TesteAtendimento` com `active` true, 5 nós do Jev e log sem erro. O envio não mudou e não foi publicado. Tabela `jev_sombra` com 0 linhas nos dois bancos antes do teste; 25 linhas na demo depois dele (não apagar, são a comparação).
- **Voltar atrás:** reimportar `/opt/keshion/versoes/clinica-demo/ClaraAtendimento-20261126-0722.json` e `/opt/keshion/versoes/clinica-teste/TesteAtendimento-20261126-0722.json` (import e publish, sem reiniciar).
- **Commits (feitos em 26/11 à noite, já no GitHub, `origin/main`):** `76de5dc` (Pacote E parte 1: cancelar com pendência na ficha, urgência com resposta fixa e só português) e `553c004` (Jev em modo sombra, grava em `jev_sombra` sem mudar a resposta).
- Histórico: o teste de 25/11 à noite falhou nos casos 1 e 6 e na Júlia (detalhes em `tecnico/testes-checklist.md`, rodada de 25/11).

## Decisões da Erica em 26/11, depois do teste (ainda NÃO implementadas)

Prompt pronto para a conversa técnica: `tecnico/n8n/PROMPT-TECNICA-26-11-dor-encaixe-cancelar.md`.

1. **Sem oferta de encaixe.** Reclamação de dor vai direto para a Dra. Suzana, sem falar em encaixe. A Clara pode pedir mais informação ao paciente. Mudar a base (parte 11, linha do "encaixe ainda hoje") e a instrução I.
2. **"Dói?" não é "estou com dor".** Pergunta se um procedimento dói: responder com texto da base (a escrever e aprovar com a dentista). "Estou com dor" ou "está doendo": dor, vai para a Dra. Vale o que a pessoa está sentindo, não a palavra: "dói pra engolir depois da extração?" é queixa.
3. **Sem "melhore logo" automático** (instrução H). Para dor: "Puxa, sinto muito. Vou passar sua mensagem para a Dra. Suzana."
4. **Cancelamento: uma confirmação só**, com dia e hora; "sim" cancela e a Clara avisa, sem perguntar de novo. A Clara não oferece cancelar se o paciente não pediu (visto na Júlia: "manter ou prefere cancelar?"). Hoje ela só acha consulta que ela mesma marcou (ficha); procurar na agenda seria função nova, a avaliar.
5. **Jev fica em modo sombra até quinta, 03/12**, sem mudar o que está no ar. Estudar uma lista de regras (critérios e cortes) e testá-la à parte, na bancada. Só junta dados se houver conversa na demo.

**Em aberto:** "Valeu!" continua contando como "sim" no cancelar? (Pela regra 4, talvez não devesse. Fica como está até a Erica decidir.)

## O que já existe (resumo)

Servidor seguro e backup externo; Clara no n8n com fila, ficha, Google Agenda (marcar, remarcar, cancelar), avisos para a equipe, pausa quando a doutora responde, áudio e foto; estrutura por clínica; correções das revisões do Codex nos Pacotes A (18/11), B (18/11) e C (20/11), todos publicados na demo; Pacote D (ferramentas de teste e roteiro de restauração) no Git. Detalhes de cada pacote no histórico.

## Pendente agora, nesta ordem

1. **Google Agenda (operação):** a Erica reconectou o Google Agenda no n8n em 25/11, por mais 7 dias (vence por volta de **02/12**, logo no começo do piloto de 01/12). **Lembrar a Erica em 30/11** de publicar o app do Google ("Em produção") e reconectar uma última vez, antes de vencer: `tecnico/servidor/PASSO-A-PASSO-ERICA-GOOGLE-OAUTH.md`. Falta também ela apagar à mão os eventos de teste que sobraram na agenda (finais 801 e 805, em 26/11 e 01/12 às 11h, e dois com texto "teste" ou "Codex").
2. **Teste ao vivo do Pacote C: rodado em 24/11** (registro em `tecnico/testes-checklist.md`). Passou: urgência, horário negado, pausa humana, espera de 20 s, ordem, alinhador R$ 150, 56 de 56 mensagens. **Falta o caso 11 (áudio WAV e Ogg)**: precisa do arquivo de áudio do Codex hospedado no Whapi. Média dos 22 perfis **6,64** (abaixo de 7,05 a 7,32 das rodadas anteriores).
3. **Pacote E, parte 1, publicada em 25/11 às 09h26 (demo e clínica de teste); correção do cancelar publicada em 26/11 (bloco acima):** cancelar com a pendência guardada na ficha, urgência (engolir, respirar, falta de ar) e só português. Teste: `tecnico/teste-ab/PROMPT-TESTE-25-11-pacote-e-cancelar.md`. As próximas partes estão em `tecnico/n8n/PLANO-PACOTE-E.md` (Diego, base, tom, espera, juíza). **O teste de 26/11 passou.** Histórico do problema: **correção do "cancelar":** a correção de 23/11 não cobre o caso em que a pergunta da IA ("é a avaliação de ..., certo?") não tem a palavra "cancelar": o fluxo pergunta de novo e, em alguns perfis, fica em loop (Bia e Sandra com nota 2, nunca cancelaram; Thiago, Júlia e Emily repetiram). Corrigir, publicar sem reiniciar o n8n e repetir os perfis Bia, Sandra, Thiago, Júlia e Emily. Também no radar: caso 8 (dúvida geral de clareamento e gengiva vai para a equipe), Diego (não oferece horário para remarcar) e Dona Lourdes (não diz que a clínica não faz implante nem dentadura; promete retorno depois das 17h). Revisão do Codex (`tecnico/n8n/PROMPT-CODEX-REVISAO.md`) sobre o Pacote C, o cancelar e as correções de 24/11.
4. **Jev em modo sombra: publicado em 26/11, às 07h22 do servidor, na demo e na clínica de teste** (junto com a correção do cancelar; ver o bloco de 26/11 acima). Plano: `tecnico/n8n/PLANO-JEV-SOMBRA.md`. O Jev opina em cada resposta e o fluxo só grava na tabela `jev_sombra`; quem decide continua sendo a regra de hoje. Código em `tecnico/n8n/jev_sombra.py`, tabela em `tecnico/n8n/jev-sombra.sql`, comparação em `tecnico/jev-bancada/comparar_sombra.py`. No servidor: `TYPESAFE_API_KEY` no `/opt/keshion/.env`, credencial `typesafejev00001`. O primeiro quadro "a Clara fez X, o Jev faria Y" saiu no teste de 26/11 (urgência igual nos 5 casos; no cancelar, só o "Valeu!" divergiu). Depois de 1 a 2 semanas de dados, a comparação decide o que ligar de verdade (urgência, depois "dói?" e implante/dentadura, por último o cancelar). **Privacidade (decisão da Erica, 25/11):** risco aceito só com pacientes fictícios (demo e testes). Antes de qualquer clínica com paciente real: contrato ou aceite de tratamento de dados com a TypeSafe, aviso na política de privacidade e, se possível, tirar nome e telefone antes de enviar. Sem isso, o Jev fica desligado para essa clínica (sem a credencial `typesafe` no `clinica.json`). **Lembrar antes de 01/12.**
5. **Com OK:** instalar no servidor o `backup-postgres.sh` novo (Pacote D1). Teste: `tecnico/teste-ab/PROMPT-TESTE-19-11-pacote-d.md`.
6. **Com OK, antes do 1º piloto:** passar a demo e a clínica de teste para o usuário `_app` do banco (B7). Incluir a tabela `jev_sombra` nas permissões do `_app`.

## Antes do 1º piloto com clínica conhecida (data em aberto desde 27/11; itens 2 e 3 publicados em 30/11 no Pacote antes do piloto)

1. ✅ Estrutura por clínica (17/11) e backup fora do servidor (18/11).
2. **Modo "só fora do horário" e copiloto:** em construção na branch `feat/copiloto-e-fora-do-horario`, na pasta `Documents\Claude Code\keshion-wt-copiloto` (trabalho guardado em commit em 22/11, sem publicar). Plano aprovado pela Erica em 22/11: `tecnico/n8n/PLANO-COPILOTO.md` (nessa branch). O "só fora do horário" vai na publicação de 27/11; o copiloto é a versão mínima (3 dias úteis, "ok" ou correção) para a semana 2.
3. **Regra para paciente antigo** (limpeza e manutenção, retorno, obturação, canal, extração, dor, remarcar e cancelar): nos testes, os perfis de paciente antigo tiraram 5 a 6. Entra na publicação de 27/11, com perfis novos de paciente antigo nos testes; o número real da clínica só conecta com média 7 ou mais (decisão de 22/11).
4. Base, instruções, voz e número da clínica escolhida, seguindo `tecnico/n8n/CLINICA-NOVA.md`.
5. Canal de alerta fora do WhatsApp: Healthchecks.io por e-mail (o script já está preparado; falta a Erica criar a conta, `tecnico/servidor/PASSO-A-PASSO-ERICA-BACKUP.md`).
6. Base da Clara no servidor ainda com os lembretes de orçamento antigos (15 dias; dias 2, 7 e 14). Vale 3, 10, 17 e 30. **Aprovado pela Erica em 21/11 (Notion):** levar junto com a próxima publicação e testar com o paciente simulado.
7. Até o alerta por e-mail existir: a Erica confere o backup (Sérgio de substituto), e o executor das 14h confere o `STATUS-BACKUP.txt` todo dia (decidido em 21/11).

## Durante o piloto (semanas 2 a 4, cronograma de 24/11)

Confirmação e lembrete de consulta (48 h, véspera, 2 h antes) até a semana 2 (adiantado, era semana 3), o copiloto já na semana 1, lembrete de orçamento (dias 3, 10, 17 e 30) e o app (semana 3) com Conversas, Agenda do dia e "Precisa de você" (`app-crm-painel/LEIA-PRIMEIRO.md`).

## Depois

Recontato ativo (pedido de 18/11, ficou em `arquivo/tecnico/feature-requests-2026-11-18.md`): a Clara chamar sozinha quem faltou (disparo quando o app marcar "faltou") e quem está sem voltar (prazo configurável em `clinica.json`). Antes de construir: mensagem ativa fora da janela de 24 h do WhatsApp pode exigir modelo aprovado pela Meta, limite de envios por dia e volta da conversa para "Precisa de você" no app. Decisão pendente da Erica; sem ela, o site perde os cartões "Quem faltou" e "Quem está sem voltar".

Ordem de envio garantida entre respostas próximas, idempotência no Google, Sonnet nas mensagens clínicas, resumo do histórico longo, Postgres 17, usuário de manutenção com sudo no lugar do root, conexão oficial do WhatsApp (plano estratégico: 1º trimestre de 2027).

## Regras de sempre

Português com acentos e sem travessão. Chaves só no `.env` (PC) ou em `/opt/keshion/.env` (servidor), nunca no chat nem no Git. Pedir OK antes de mudar produção, gastar dinheiro ou mexer em número de WhatsApp. Testar só com o prefixo `554199900`, um teste por vez e só na conversa de testes da Erica (as outras conversas corrigem, publicam e entregam um prompt de teste). Publicar fluxo com import e publish, sem reiniciar o n8n. Depois de cada feature que mexa no fluxo, nas instruções ou no servidor, lembrar a revisão do Codex (`tecnico/n8n/PROMPT-CODEX-REVISAO.md`). Commit e push dentro de `Documents\Claude Code\keshion`.
