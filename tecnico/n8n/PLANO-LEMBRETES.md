# Plano: confirmação e lembrete de consulta (Pacote antes do piloto, parte 5)

Escrito em 30/11/2026. **Construído em 30/11** (branch `feat/pacote-antes-do-piloto`): `lembretes.py` (fluxo novo), trecho "Parte 5" em "Decidir a ação", SQL em `schema-clara.sql` e teste local `teste_lembretes.js` (70 casos). **Ainda não publicado.**

> **Mudança de 30/11/2026 (decisão da Erica, entra no próximo pacote):** o lembrete de 48 horas saiu. Ficam a véspera, que pede confirmação, e o de 2 horas, que é só aviso. O que este plano diz do 48 h vale só para a versão publicada em 30/11.

> **Situação em 02/12/2026 (próximo pacote, na branch `feat/pacote-antes-do-piloto`, ainda não publicado):** sem o lembrete de 48 h; busca de 5 dias (120 h) com todas as páginas da agenda; número do Brasil ou de fora com "+código do país" (dois números diferentes na descrição: sem lembrete); "não quero mais lembretes" grava a recusa por telefone (tipo `parar`) e a rodada pula esse número; em `modo_teste` o ✔ só vai para evento de número de teste; `lembretes.ligado` só aceita `true` ou `false`. Testes: `teste_lembretes.js` 131/131 nas duas clínicas.

## Em 4 linhas

- **O que é:** a Clara manda sozinha um lembrete pelo WhatsApp 48 horas antes, na véspera e 2 horas antes de cada consulta, avaliação ou procedimento, e entende a resposta ("confirmo", "não vou", "quero remarcar").
- **Por que importa:** falta é uma das três dores que a Keshion vende (lead sem resposta, falta e paciente que não volta). Sem lembrete, a clínica perde a hora e o dinheiro da consulta.
- **O que você faz:** decidir as 4 perguntas do fim (cerca de 10 minutos). Depois, aprovar a publicação e rodar o caso de lembrete no teste ao vivo.
- **Solução definitiva:** esta versão já serve para o piloto. Mais tarde, a lista de consultas pode vir do app (Agenda do dia) em vez da descrição do evento.

## 1. De onde vem a lista de consultas

**Recomendado: a agenda toda do Google da clínica, mas só os eventos que têm o WhatsApp do paciente na descrição.**
- As avaliações que a Clara marca já têm "WhatsApp: 55..." na descrição: entram sozinhas.
- Consulta ou procedimento marcado pela equipe entra se a equipe escrever, na descrição do evento, `WhatsApp: 5541...`. Sem isso, o evento não recebe lembrete. É mais seguro do que adivinhar o telefone pelo nome.
- Alternativa mais simples (não recomendada): só as avaliações que a Clara marcou (ficha). Não cobriria consulta nem procedimento, que é o que mais falta numa clínica do dia a dia.

## 2. Quando cada mensagem sai

Um fluxo novo, `Lembretes`, roda a cada 30 minutos e olha os eventos dos próximos 3 dias.
- **Só sai mensagem das 8h às 20h**, de segunda a sábado, nunca em domingo nem nos `feriados` da `agenda.regras` da clínica.
- **48 horas antes:** sai na primeira rodada permitida a partir de 48 horas antes. Se a consulta já estiver a menos de 30 horas, este lembrete é pulado (a véspera cobre).
- **Véspera:** às 18h do dia útil anterior (consulta de segunda: sábado às 12h, se a clínica abrir; senão, sexta às 18h).
- **2 horas antes:** só se cair dentro das 8h às 20h. Consulta às 8h ou 9h fica sem este (a véspera cobre).
- Um lembrete nunca sai duas vezes: cada envio fica registrado no banco (evento, tipo e horário).
- Números de teste (`554199900...`) e o modo teste caem na tabela `saidas_teste`, sem sair pelo WhatsApp.

## 3. Textos (rascunho, a aprovar)

- **48 h:** "Oi, Ana! Passando para lembrar da sua consulta na quinta, 03/12, às 14h, com a Dra. Suzana. Você confirma?"
- **Véspera (sem resposta ainda):** "Oi, Ana! Amanhã, às 14h, é a sua consulta com a Dra. Suzana. Você confirma?"
- **Véspera (já confirmou):** "Oi, Ana! Só lembrando: amanhã, às 14h, te esperamos aqui."
- **2 h:** "Oi, Ana! Daqui a pouco, às 14h, te esperamos na Rua Desembargador Motta, 2000, sala 1404."

Sem link, sem emoji e sem nome do procedimento (privacidade: a mensagem pode aparecer na tela bloqueada do celular).

## 4. Quando o paciente responde

A resposta entra pelo fluxo de sempre. A ficha guarda "esperando resposta do lembrete do evento X" por 24 horas, e o fluxo decide antes da IA, como já faz no cancelar:
- **"Confirmo", "sim", "ok", "vou sim":** marca confirmado no banco e no título do evento do Google ("✔ " na frente). Resposta fixa: "Confirmado! Te esperamos na quinta, às 14h." A equipe não é avisada (não precisa).
- **"Não vou", "não consigo ir":**
  - avaliação que a Clara marcou: segue o cancelar de hoje (uma confirmação, depois cancela e oferece outro horário);
  - consulta da equipe: a Clara não mexe na agenda. Responde "Tudo bem, vou avisar a nossa equipe para liberar o horário. Quer que a gente remarque?" e avisa a equipe (ação humano).
- **"Quero remarcar":** avaliação da Clara segue o remarcar de hoje; consulta da equipe segue a regra S (pergunta dia e período e passa para a equipe).
- **Outra coisa (dúvida, "qual o endereço?"):** a Clara responde normalmente; a confirmação continua esperando até a próxima resposta.
- **Sem resposta até 2 horas antes:** a equipe recebe um aviso ("Ana, quinta 14h, não confirmou"), uma vez só.

## 5. O que muda no banco

- Tabela nova `lembretes`: evento, telefone, início da consulta, tipo (48h, véspera, 2h), quando saiu, resposta e situação (enviado, confirmado, não vai, remarcar, sem resposta). Evita envio repetido e vira o relatório de faltas do piloto.
- Duas colunas novas na ficha (`pacientes`): `lembrete_evento` e `lembrete_em` (resposta esperada por 24 h).
- Seguro rodar de novo, igual às outras mudanças (`CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS`). Aplicado só com OK.

## 6. Como desligar por clínica

- No `clinica.json`: `"lembretes": { "ligado": false }`. Desligado, o gerador nem cria o fluxo.
- Para desligar na hora, sem publicar: `config.lembretes = 'nao'` no banco da clínica, e o fluxo para na rodada seguinte.
- No modo copiloto, os lembretes saem sozinhos (texto fixo, aprovado uma vez). A resposta do paciente segue o copiloto normal.

## 7. WhatsApp e a janela de 24 horas

- A regra das 24 horas e dos modelos aprovados é da API oficial da Meta. **O Whapi conecta como WhatsApp Web e não exige modelo aprovado**: a mensagem ativa sai como qualquer outra.
- O risco é outro: muitas mensagens ativas para quem nunca falou com o número podem fazer o WhatsApp bloquear o número. Para reduzir: só manda para quem tem consulta marcada, no máximo 3 mensagens por consulta, no máximo 40 por rodada, com o mesmo "digitando" das respostas.
- Quando a clínica passar para a conexão oficial (plano de 2027), estes textos viram modelos de "utilidade" a aprovar na Meta (cobrados por mensagem).
- Atenção: o canal do Whapi da demo está pago até 12/12/2026.

## 8. Custo

Nenhum custo novo de IA: o lembrete é texto fixo. Só a resposta do paciente passa pela IA, como hoje.

## 9. Teste local

`teste_lembretes.js`, no estilo do `teste_pacote_c.js`, sem servidor e sem custo: horários de envio (madrugada, domingo, feriado, consulta às 8h, consulta de segunda), sem envio repetido, número de teste, e as respostas "confirmo", "não vou", "quero remarcar" e dúvida, com avaliação da Clara e com consulta da equipe.

## Perguntas para a Erica (uma por vez)

1. A lista vem da agenda toda, só com eventos que tenham `WhatsApp:` na descrição (recomendado), ou só das avaliações que a Clara marcou?
   **Decidido (30/11): agenda toda, só eventos com `WhatsApp:` na descrição.**
2. Os horários (8h às 20h, véspera às 18h, 2 horas antes) servem?
   **Decidido (30/11): sim.**
3. Os textos do item 3 servem? (Na clínica real, a dentista aprova.)
   **Decidido (30/11): sim.**
4. Sem resposta até 2 horas antes, a equipe recebe aviso (recomendado) ou não?
   **Decidido (30/11): sim, avisar.**

## Detalhes que entraram na construção (30/11)

- **Sábado:** só conta como dia de envio se a clínica abre no sábado (`horario_atendimento`). Na demo abre, então a véspera de consulta de segunda sai no sábado às 12h.
- **48 h:** também é pulado se o evento foi criado há menos de 24 horas (quem acabou de marcar não recebe "Você confirma?" logo depois) ou se a véspera já saiu ou sai na mesma rodada.
- **Véspera perdida** (n8n fora do ar às 18h): sai em qualquer rodada até as 20h daquele dia; no dia da consulta, não sai mais (o "amanhã" estaria errado).
- **Aviso à equipe de consulta cedo** (8h ou 9h): as 2 horas antes caem fora do horário, então o aviso sai às 19h30 do dia de envio anterior, se ninguém respondeu à véspera.
- **Quem desistiu** ("não vou" ou "quero remarcar") e **quem está com a Dra. no celular** (pausado) não recebem mais lembretes daquele horário. Se a consulta muda de horário, os lembretes recomeçam para o horário novo.
- **Confirmou pelo WhatsApp:** a próxima rodada põe "✔ " no título do evento no Google (a equipe vê quem confirmou). Título que a equipe já marcou com ✔ conta como confirmado.
- **Resposta com pergunta** ("sim, confirmo! qual o endereço?"): grava a confirmação e a IA responde a pergunta.
- Número de teste e número real nunca vão no mesmo lote para o Envio (senão o lote real cairia em `saidas_teste`).
