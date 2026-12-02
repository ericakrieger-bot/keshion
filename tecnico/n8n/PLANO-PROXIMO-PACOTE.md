# Plano: próximo pacote (depois das correções Codex de 30/11)

Escrito em 30/11/2026, depois das respostas da Erica. Atualizado em 02/12/2026 com as respostas ao plano (seção 4) e o caso da empresa (item J). Branch `feat/pacote-antes-do-piloto` (pasta `keshion-wt-pacote`). **Nada deste pacote está publicado.** O que está no ar continua sendo a rodada 2, publicada em 30/11 às 14h57 (ver `PLANO-PUBLICACAO-pacote-antes-do-piloto.md`).

## Em 4 linhas

- **O que é:** um pacote só, com tudo o que dá para fazer da revisão Codex de 30/11 (itens 7 a 10, o resto do 11 e o que couber de 12, 13 e 15), mais a retirada do lembrete de 48 horas.
- **Por que assim:** a Erica pediu tudo junto, para fazer **um teste só no fim**, sem várias rodadas pagas.
- **O que a Erica faz:** responder as 4 decisões do fim (uns 5 minutos), aprovar a publicação quando o pacote estiver pronto e rodar o teste único na conversa de testes.
- **Regra dos testes (pedido da Erica):** não ser rígido demais. Falha do Codex que é decisão aprovada fica marcada como decisão, não como erro (lista na seção 3).

## 1. O que entra

| # | Item | O que muda | Situação |
|---|---|---|---|
| A | Tirar o lembrete de 48 h (decisão da Erica, 30/11) | A véspera passa a ser o lembrete que pede confirmação; o de 2 h é só aviso. Base: "um lembrete na véspera da consulta (pedindo confirmação) e outro 2 horas antes". Linhas antigas com tipo `48h` na tabela continuam contando como "já pediu confirmação". | **Feito na branch** (`lembretes.py`, `teste_lembretes.js` 102/102 nas duas clínicas, base, nota no `PLANO-LEMBRETES.md`) |
| B | Codex 7: quem recebe o lembrete | (1) Número do Brasil (com ou sem 55) ou, decisão de 02/12, número de fora quando vem com "+" (ou "00") e o código do país, como "WhatsApp: +39 ..."; sem código, vale a regra do Brasil. Descrição com dois números diferentes, ou com um número que não dá para entender, não recebe nada. (2) "Não quero mais lembretes": resposta fixa aprovada e recusa gravada por telefone (linha `parar` na tabela `lembretes`); a rodada pula esse telefone; no copiloto a recusa grava na hora. (3) Em `modo_teste`, o ✔ só vai para evento de número de teste. | **Feito na branch** (`teste_lembretes.js` 131/131) |
| C | Codex 8: desligar de verdade | `preparar_banco.py` grava `config.lembretes = nao` quando `lembretes.ligado` é `false` (e recusa `config_no_banco.lembretes = sim` junto); gerador e `preparar_banco.py` só aceitam `true`/`false`. Desligar e despublicar: `CLINICA-NOVA.md`, seção 5. | **Feito na branch** |
| D | Codex 9: recesso no modo "só fora do horário" | `clinicaAberta` olha também `agenda.regras.bloqueios` (22/12 a 06/01, virando o ano): no recesso a clínica conta como fechada. | **Feito na branch** (`teste_proximo_pacote.js`) |
| E | Codex 10: véspera em feriado prolongado | Busca de 120 h (5 dias, aprovada em 02/12), até 2.500 eventos por página e todas as páginas (`nextPageToken`, até 10). Teste do caso L08 e de duas páginas. | **Feito na branch** |
| F | Codex 11: alinhar os testes | Já feito na rodada 2: 904 e 906, Letícia e Eduardo com 30 dias, juíza com as instruções atuais, `teste_pacote_c.js` da queixa de engolir. Em 02/12: SQL testado de verdade num banco descartável do servidor (12 de 12), registro em `teste-sql-banco-descartavel.md` e banco apagado e conferido. | **Feito** |
| G | Codex 12: duas respostas ao mesmo tempo | **Obrigatório** (Erica, 02/12: "tem que esperar e então responder"). O "Salvar conversa e ficha" só salva e envia se a mensagem respondida ainda é a última da paciente (`ultimo_id`); se chegou mensagem nova no meio, a resposta é descartada, a fila fica inteira e o turno da mensagem nova responde tudo junto. Exceção: se o turno já marcou, remarcou ou cancelou, salva e envia. A gravação da resposta ao lembrete segue a mesma regra. | **Feito na branch** |
| H | Codex 13: documentos iguais ao que roda | `CLINICA-NOVA.md` com os três fluxos, como desligar e voltar atrás; nota de situação no `PLANO-LEMBRETES.md`; `_leia` dos cadastros sem o 48 h. | **Feito na branch** |
| I | Codex 15: usuário limitado do banco | Decisão 3 (02/12): "Entra agora". `clara_app` e `clinica_teste_app` só leem e gravam linhas, só leem a config e não entram em outro banco. Roteiro, cópia da credencial e caminho de volta em `USUARIO-LIMITADO.md` (`usuario_limitado.sh` e `.sql`). Aplicar junto com a publicação: clínica de teste, depois demo. O cabeçalho secreto do Whapi (I2) fica fora. | **Pronto para aplicar** (nada aplicado) |

| J | Caso Numio (02/12): mensagem de empresa | Mensagem de empresa, fornecedor, operadora ou cobrança que não é de paciente vai para a equipe (humano) com a frase "Vou passar para a equipe, que retorna em breve.", sem negar relação com a empresa e sem conselho. Regra nas instruções e no código (sinal forte, como renovação do número da clínica, basta; sinal fraco só vale se a IA passou para a equipe ou recusou). Paciente pedindo nota fiscal ou recibo não entra. Urgência e dor ganham da regra. | **Feito na branch** (`teste_proximo_pacote.js`) |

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

## 4. Decisões da Erica (respostas de 02/12/2026)

1. **Texto da recusa de lembretes:** aprovado.
2. **Banco descartável para o SQL:** aprovado, "contanto que realmente seja apagado". Registrar o resultado no repositório antes de apagar e conferir que sumiu.
3. **Usuários limitados do banco (item I):** "Entra agora" (02/12): aplicar junto com a publicação, clínica de teste primeiro, com cópia da credencial e caminho de volta; o teste único confere a chave nova.
4. **Busca de 5 dias:** aprovada.

Também em 02/12: A, C, D, E e F ok; G obrigatório; número de fora do Brasil aceito com o código do país; caso da empresa (item J).
