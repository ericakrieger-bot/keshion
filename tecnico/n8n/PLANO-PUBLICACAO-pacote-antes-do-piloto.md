# Plano de publicação: Pacote antes do piloto (30/11/2026)

Branch `feat/pacote-antes-do-piloto` (pasta `Documents\Claude Code\keshion-wt-pacote`). **Publicado em 30/11, das 08h03 às 08h38 do servidor, com o OK da Erica** (registro em `tecnico/RETOMAR-AQUI.md`). Publicar com import e publish: **nunca reiniciar o n8n**.

## Em 4 linhas

- **O que muda:** as 5 partes do pacote numa publicação só, na clínica de teste primeiro e depois na demo. Banco com 1 tabela nova de lembretes (e a do copiloto, se ainda não existir), 2 colunas na ficha, instruções e base novas, 2 fluxos atualizados e 1 fluxo novo (Lembretes).
- **Risco principal:** o fluxo novo de atendimento lê as colunas novas da ficha. Se o SQL não for aplicado antes, toda mensagem falha. Por isso a ordem abaixo é obrigatória: SQL primeiro.
- **Voltar atrás:** reimportar as cópias de `/opt/keshion/versoes/` (5 minutos). O SQL só acrescenta coisas e pode ficar.
- **Tempo:** de 30 a 40 minutos, com a clínica fechada (sem paciente da demo conversando).

## O que entra

| Parte | O que muda | Onde |
|---|---|---|
| 1. Decisões de 26/11 | Dor vai direto para a Dra. Suzana, sem encaixe; "dói?" separado de "estou com dor"; sem "melhore logo"; cancelar com uma confirmação só (a Clara não pergunta de novo quando a paciente muda de assunto) | instruções, base, "Decidir a ação", frases fixas de urgência |
| 2. Paciente antigo (regra S) | Regra S longa nas instruções | instruções |
| 3. Só fora do horário | Modos `no_horario` e `fora_do_horario` (sim, copiloto ou nao). **Sem as chaves no banco, tudo continua como hoje** | atendimento, envio |
| 4. Copiloto mínimo | O dentista aprova ou corrige pelo WhatsApp. Desligado enquanto as chaves não forem gravadas | atendimento, tabela `copiloto_pendentes` |
| 5. Lembretes de consulta | 48 h, véspera e 2 h antes; aviso à equipe sem resposta; resposta "confirmo / não vou / remarcar" | fluxo novo `Lembretes`, atendimento, tabela `lembretes` |

Ids dos fluxos: demo `ClaraEnvio000001`, `ClaraAtendimento` e **novo** `ClaraLembrete001`; clínica de teste `TesteEnvio000001`, `TesteAtendimento` e **novo** `TesteLembrete001`.

## Antes de começar (Erica)

1. **Google Agenda:** a autorização vence por volta de **02/12**. Renovar antes (`tecnico/servidor/PASSO-A-PASSO-ERICA-GOOGLE-OAUTH.md`). O fluxo de Lembretes depende dela.
2. **Agenda da demo:** olhar os eventos dos próximos 3 dias. Evento com `WhatsApp:` na descrição e número que **não** começa com `554199900` vai receber lembrete de verdade (a demo tem `modo_teste = 0`). Apagar ou corrigir esses eventos antes, ou publicar a demo com os lembretes desligados (passo 3b).
3. Clínica fechada e nenhum teste rodando.

## Passo a passo (conversa técnica, com o OK)

1. **Juntar na main:** merge da branch `feat/pacote-antes-do-piloto` (o RETOMAR-AQUI pode dar conflito com a versão da main: juntar os dois textos).
2. **Gerar:** `python tecnico/n8n/gerar_fluxos.py clinica-teste`, `python tecnico/n8n/gerar_fluxos.py clinica-demo`, `python tecnico/n8n/preparar_banco.py clinica-teste` e `python tecnico/n8n/preparar_banco.py clinica-demo`. Rodar os testes locais (lista no fim) e conferir que todos passam.
3. **Cópias dos fluxos de hoje** (dentro do contêiner do n8n), com a data e a hora no nome:
   `n8n export:workflow --id=TesteAtendimento --output=/opt/keshion/versoes/clinica-teste/TesteAtendimento-20261130-HHMM.json`, e o mesmo para `TesteEnvio000001`, `ClaraAtendimento` e `ClaraEnvio000001`.
   - 3b (só se a agenda da demo tiver número real nos próximos 3 dias): antes do SQL da demo, acrescentar no fim do `banco.sql` da demo `INSERT INTO config (chave, valor) VALUES ('lembretes', 'nao') ON CONFLICT (chave) DO UPDATE SET valor = 'nao';` e ligar depois com `'sim'`.
4. **SQL na clínica de teste** (`clinica_teste`), como dono do banco: `psql -v ON_ERROR_STOP=1 ... -d clinica_teste < banco.sql`. Tudo numa transação: se der erro, nada muda. Cria `lembretes` e `copiloto_pendentes` (se faltar), as colunas `lembrete_evento` e `lembrete_em`, e grava instruções e base novas (a versão anterior fica em `config`, com `_anterior_20261130`).
5. **Fluxos da clínica de teste:** import e publish, nesta ordem: `TesteEnvio000001`, `TesteAtendimento`, `TesteLembrete001` (este é novo: o publish liga o relógio de 30 minutos).
6. **Conferência rápida na clínica de teste** (5 min): uma mensagem de um número `554199900` (ex.: "oi, quanto custa a limpeza?") tem resposta em `saidas_teste`; o log do n8n sem erro; a próxima rodada do `TesteLembrete001` (hora cheia ou meia hora, das 8h às 20h) termina sem erro. **Se der erro aqui, parar e voltar atrás na clínica de teste**, sem tocar na demo.
7. **SQL na demo** (`clara`) e **fluxos da demo**, na mesma ordem dos passos 4 e 5.
8. **Conferência na demo:** uma mensagem de teste respondida, log sem erro, uma rodada do `ClaraLembrete001` sem erro.
9. Anotar no `tecnico/RETOMAR-AQUI.md` a hora do servidor e os nomes das cópias. Entregar o prompt de teste (`tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md`) para a conversa de testes.

## Voltar atrás

- **Fluxos:** reimportar as cópias do passo 3 (import e publish, sem reiniciar).
- **Lembretes:** desligar na hora com `UPDATE config SET valor = 'nao' WHERE chave = 'lembretes'` (ou `INSERT`, se não existir), como dono do banco; ou despublicar o fluxo `ClaraLembrete001`.
- **Instruções e base:** `UPDATE config SET valor = (SELECT valor FROM config WHERE chave = '_instrucoes_anterior_20261130') WHERE chave = '_instrucoes';` (e o mesmo para `_base`).
- **Banco:** a tabela e as colunas novas não atrapalham o fluxo antigo; podem ficar.

## Riscos e como ficam cobertos

| Risco | Cobertura |
|---|---|
| Fluxo novo antes do SQL: toda mensagem falha | Ordem obrigatória (SQL antes do import); clínica de teste primeiro |
| SQL novo nunca rodou num Postgres (o PC não tem Postgres) | Transação com parada no erro; a clínica de teste vai antes; o passo 6 roda as consultas novas de verdade |
| Lembrete de verdade para alguém fora do teste | Passo "Antes" 2 e o 3b; o lembrete só sai para evento com `WhatsApp:` na descrição |
| Número bloqueado pelo WhatsApp por mensagens ativas | No máximo 3 lembretes por consulta e 40 por rodada, com "digitando"; só para quem tem consulta marcada |
| Lote real misturado com número de teste | O fluxo separa os dois lotes antes do Envio (testado) |
| Copiloto ou "só fora do horário" ligando sem querer | Só ligam com as chaves `no_horario` e `fora_do_horario` no banco, que este SQL não grava |

## Testes locais (todos passaram em 30/11)

`node teste_pacote_a.js` 42/42 · `node teste_pacote_c.js` 121/121 (demo e teste) · `node teste_validacao_data_hora.js` 61 e 32 · `node teste_jev_sombra.js` 44/44 (gerar antes com `--jev-teste` e `--sem-jev`) · `node teste_copiloto.js` 69/69 (demo e teste) · `node teste_lembretes.js` 70/70 (demo e teste) · `python teste_pacote_c_cadastro.py` 7/7 · `python teste_copiloto_cadastro.py` 19/19.

## Rodada 2: correções da revisão Codex de 30/11 (publicada em 30/11, 14h57 a 15h04 do servidor, com OK da Erica)

Relatório do Codex: `tecnico/codex/revisao-codex-2026-11-30.md`. Corrigidos na branch os problemas 1, 2, 3, 4, 5, 6, 11, 13 e 14 (e o L09). Os itens 7 a 10 ficaram para a Erica decidir (agora ou no próximo pacote).

**O que muda:**
- **Cancelar (1):** o "sim" só cancela se a última pergunta da assistente foi sobre cancelar (ou sobre a avaliação pendente com a data); "certo?" sobre outro assunto não cancela.
- **Lembrete (2 e 4):** "sim" vale só logo depois do próprio lembrete; depois de outro assunto, só confirmação clara ("confirmo"). Negação antes das palavras-chave ("não quero cancelar, confirmo" é confirmação). "Não vou à praia hoje" vira pergunta ("Só para eu entender: você consegue vir à sua consulta ...?", texto novo que precisa do OK da Erica). A resposta vale para o evento **naquele horário** (evento + início). Horário mudado pela equipe no Google: os lembretes antigos viram `obsoleto` e o "✔" antigo sai do título. "Não vou" seguido de "confirmo" em 24 h reabre (confirmado e aviso à equipe).
- **Lembrete enviado de verdade (6):** o fluxo de Lembretes registra como `pendente`; o Envio marca `enviado`, `falha` ou `pausado` depois de tentar, e só então a fala entra na conversa e a ficha passa a esperar a resposta. Falha não é repetida sozinha (a Keshion recebe o alerta de sempre).
- **Dor (3):** queixa de dor ("estou com dor", "dói pra engolir depois da extração", "dói quando mastigo") vai para a dentista mesmo se a IA respondeu; promessa de encaixe, horário ou "melhoras" troca pela frase fixa. "O clareamento dói?" continua resposta normal.
- **Copiloto (5):** a resposta ao lembrete fica guardada junto da sugestão e só é gravada quando o dentista aprova (ok ou texto corrigido) e a mensagem sai. Mensagem nova da paciente depois da sugestão torna a sugestão velha (não sai; vem sugestão nova).
- **Número da agenda (L09):** "WhatsApp:" e o número na mesma linha; número com "+" de fora do Brasil é ignorado.
- **Testes e base (11 e 13):** perfis 904 e 906 sem encaixe e sem "melhoras"; Eduardo e Letícia com validade de 30 dias; a juíza lê as instruções atuais. A base da demo diz que os lembretes estão ativos (48 h, véspera, 2 h antes; cancelamento de consulta da equipe vai para a equipe). Texto novo: precisa do OK da Erica.
- **Apóstrofo (14):** nomes com apóstrofo (dentista, assistente, cidade) entram com o apóstrofo tipográfico (’) no código gerado.

**Banco:** nenhuma tabela ou coluna nova. Os status novos (`pendente`, `falha`, `pausado`, `obsoleto`) cabem na coluna `status` (texto, sem restrição). O `preparar_banco.py` só regrava a base (a anterior fica em `_base_anterior_<data>`).

**Passo a passo (igual ao da manhã, mais curto):**
1. Juntar na main e gerar: `gerar_fluxos.py` e `preparar_banco.py` das duas clínicas; rodar os testes locais.
2. Cópias dos fluxos de agora (os 6, incluindo `TesteLembrete001` e `ClaraLembrete001`) em `/opt/keshion/versoes/<slug>/` com data e hora.
3. Clínica de teste: SQL (`banco.sql`), depois import e publish na ordem `TesteEnvio000001`, `TesteAtendimento`, `TesteLembrete001` (`chown node` no arquivo antes do import). Conferência: uma mensagem de teste e uma rodada do `TesteLembrete001` sem erro.
4. Demo: o mesmo com `clara` e os fluxos `Clara...`. **Ordem importa:** Envio antes do Lembretes (o Lembretes novo registra `pendente` e conta com o Envio novo para marcar `enviado`). Se o Lembretes novo rodar com o Envio antigo, os lembretes ficam `pendente` e a ficha não espera resposta.
5. Anotar no RETOMAR-AQUI e entregar o prompt de teste (`tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md`, versão da rodada 2).

**Riscos que ficam (documentados):** duas consultas do mesmo número na mesma rodada: a ficha aponta a última enviada; mudança de horário pela equipe com resposta da paciente nos 30 minutos antes da próxima rodada; o SQL novo (Envio, Lembretes e aprovação do copiloto) não rodou num Postgres local: a clínica de teste vai primeiro.

**Testes locais da rodada 2 (todos passaram em 30/11):** `teste_lembretes.js` 102/102 · `teste_pacote_c.js` 136/136 · `teste_copiloto.js` 77/77 (demo e teste) · `teste_pacote_a.js` 42/42 · `teste_validacao_data_hora.js` 32 · `teste_jev_sombra.js` 44/44 · `teste_pacote_c_cadastro.py` 10/10 · `teste_copiloto_cadastro.py` 19/19.
