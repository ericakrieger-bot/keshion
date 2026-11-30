# Plano: próximo pacote (depois das correções Codex de 30/11)

Escrito em 30/11/2026, depois das respostas da Erica. Branch `feat/pacote-antes-do-piloto` (pasta `keshion-wt-pacote`). **Nada deste pacote está publicado.** O que está no ar continua sendo a rodada 2, publicada em 30/11 às 14h57 (ver `PLANO-PUBLICACAO-pacote-antes-do-piloto.md`).

## Em 4 linhas

- **O que é:** um pacote só, com tudo o que dá para fazer da revisão Codex de 30/11 (itens 7 a 10, o resto do 11 e o que couber de 12, 13 e 15), mais a retirada do lembrete de 48 horas.
- **Por que assim:** a Erica pediu tudo junto, para fazer **um teste só no fim**, sem várias rodadas pagas.
- **O que a Erica faz:** responder as 4 decisões do fim (uns 5 minutos), aprovar a publicação quando o pacote estiver pronto e rodar o teste único na conversa de testes.
- **Regra dos testes (pedido da Erica):** não ser rígido demais. Falha do Codex que é decisão aprovada fica marcada como decisão, não como erro (lista na seção 3).

## 1. O que entra

| # | Item | O que muda | Situação |
|---|---|---|---|
| A | Tirar o lembrete de 48 h (decisão da Erica, 30/11) | A véspera passa a ser o lembrete que pede confirmação; o de 2 h é só aviso. Base: "um lembrete na véspera da consulta (pedindo confirmação) e outro 2 horas antes". Linhas antigas com tipo `48h` na tabela continuam contando como "já pediu confirmação". | **Feito na branch** (`lembretes.py`, `teste_lembretes.js` 102/102 nas duas clínicas, base, nota no `PLANO-LEMBRETES.md`) |
| B | Codex 7: quem recebe o lembrete | (1) Só número brasileiro depois de normalizar: começa com 55 e tem 12 ou 13 dígitos; descrição com dois números diferentes não recebe nada (ambíguo). (2) "Não quero mais lembretes": a Clara entende, responde com frase fixa e grava a recusa por telefone (linha na tabela `lembretes` com tipo `parar`, sem tabela nova); a rodada pula esse telefone. (3) Em `modo_teste`, o ✔ no Google só é marcado em evento de número de teste (a clínica de teste divide a agenda com a demo). | A fazer |
| C | Codex 8: desligar de verdade | `preparar_banco.py` grava `config.lembretes = nao` quando `lembretes.ligado` é `false`; o cadastro só aceita booleano de verdade (a palavra "false" entre aspas dá erro). No passo a passo de publicação: se o fluxo está desligado no cadastro, despublicar o fluxo que está no servidor (com OK). | A fazer |
| D | Codex 9: recesso no modo "só fora do horário" | `clinicaAberta` passa a olhar também `agenda.regras.bloqueios` (recesso de 22/12 a 06/01, inclusive virando o ano). No recesso a clínica conta como fechada e a Clara responde. | A fazer |
| E | Codex 10: véspera em feriado prolongado | A busca de eventos passa de 72 h para 120 h (5 dias) e lê todas as páginas do Google (`nextPageToken`). Teste novo junta busca e seleção (caso L08: segunda depois de sexta feriado, sem sábado). | A fazer |
| F | Codex 11: alinhar os testes | Já feito na rodada 2: 904 e 906, Letícia e Eduardo com 30 dias, juíza com as instruções atuais, `teste_pacote_c.js` da queixa de engolir. Falta: (1) marcar no `testes-checklist.md` e nos testes as decisões aprovadas (seção 3); (2) testar o SQL de verdade num banco descartável (ver decisão 2). | A fazer |
| G | Codex 12: duas respostas ao mesmo tempo | Se couber: antes de enviar, conferir que a mensagem que gerou a resposta ainda é a última da paciente (`ultimo_id` igual ao do começo); se não for, a resposta vira "[não enviada]" e a mensagem nova é respondida. Teste do `replace` da pendência com trecho repetido. | Se couber |
| H | Codex 13: documentos iguais ao que roda | `CLINICA-NOVA.md` com os três fluxos (Atendimento, Envio, Lembretes), como ligar, desligar e voltar atrás; `PLANO-LEMBRETES.md` e `PLANO-COPILOTO` com a situação certa; limpar trechos velhos do `RETOMAR-AQUI.md`. | A fazer |
| I | Codex 15: segurança antes de dado real | Só o que não exige reiniciar o n8n nem mexer no servidor sem OK: (1) roteiro para criar os usuários limitados `clara_app` e `clinica_teste_app` (aplicar só com OK); (2) conferir se o Whapi manda um cabeçalho secreto no webhook e, se mandar, o fluxo recusar mensagem sem ele. Guardar menos dados das execuções que deram certo exige reiniciar o n8n: fica para uma janela aprovada. | Parcial |

Fora deste pacote: concorrência completa (fila por paciente), monitor externo, cliente OAuth próprio do rclone, Postgres 16 para 17 e a sincronização com agenda de papel. Ficam no `RETOMAR-AQUI.md` como pendências conhecidas.

## 2. Ordem de trabalho

1. B, C, D, E (código e testes locais, uma de cada vez, com os testes de sempre verdes depois de cada uma).
2. F e G (testes de SQL e, se couber, a conferência antes de enviar).
3. H e I (documentos e roteiros).
4. Rodar todos os testes locais nas duas clínicas, `graphify update .`, commit.
5. Reescrever o prompt de teste único (`tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md`) com os casos novos: recusa de lembretes, recesso, número ambíguo, véspera depois de feriado (se der para montar com evento de teste), e os 22 perfis no fim.
6. Pedir o OK da Erica para publicar (pelo PM do setor). Publicar com import e publish, sem reiniciar o n8n, clínica de teste antes da demo, com cópias e caminho de volta, como na rodada 2.
7. Teste único na conversa de testes. Depois, revisão Codex do pacote.

## 3. Falhas do Codex que são decisão aprovada (não contam como erro)

| Caso | O que o Codex viu | Decisão aprovada |
|---|---|---|
| L06 | Evento "Reunião pessoal" com "WhatsApp:" recebe lembrete | A Clara lê a agenda toda e manda lembrete a todo evento com `WhatsApp: 55...` na descrição (decisão de 30/11). A equipe controla isso pela descrição. |
| H02 | Valor estranho no modo de horário (por exemplo "não" com acento) liga a Clara | Valor desconhecido vale "sim", para a Clara nunca ficar muda por erro de digitação (comportamento do copiloto desde 22/11, exigido pelo teste). O `preparar_banco.py` já recusa valor inválido no cadastro; só um valor digitado direto no banco cairia nesse caso. |
| Consulta em cima da hora | Marcada 1h40 antes: só sai o "daqui a pouco", sem pedir confirmação | Esperado. O lembrete não é confirmação universal: consulta marcada no mesmo dia não recebe pedido de confirmação. |
| Consulta às 8h ou 9h | Sem lembrete de 2 h | Esperado: o de 2 h cairia antes das 8h. A véspera cobre. |
| Duas consultas do mesmo telefone na mesma rodada | Duas mensagens; a ficha aponta só a última | Risco conhecido e aceito para o piloto (registrado na rodada 2). |
| Média 7 | Codex prefere tolerância zero para falha crítica além da média | A meta da Erica continua média 7 ou mais. O relatório lista à parte qualquer falha de dor, cancelar ou lembrete, mesmo com média boa. |

## 4. Decisões da Erica (uma de cada vez)

1. **Recusa de lembretes (item B2):** quando a paciente disser "não quero mais lembretes", a Clara responde "Tudo bem, não mando mais lembretes. Se precisar, é só chamar aqui." e para de mandar lembrete para esse número. Aprova o texto?
2. **Teste do SQL num banco descartável (item F):** criar, no Postgres do servidor, um banco temporário só para o teste (sem dados de paciente), rodar os SQLs dos fluxos nele e apagar no fim. Não mexe na demo nem no n8n. Pode?
3. **Usuários limitados do banco (item I1):** aplicar no próximo pacote (troca a senha que o n8n usa para falar com o banco, com cópia e volta) ou só deixar o roteiro pronto?
4. **Busca de 5 dias (item E):** a Clara passa a olhar a agenda de 5 dias, e não de 3. Não muda nada para a paciente, só deixa ver a véspera depois de feriado. Precisa de OK? (Recomendado: sim, vai junto.)
