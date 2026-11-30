# Prompt de teste: Pacote antes do piloto (um teste só)

Colar na conversa de testes **depois** da publicação (plano: `tecnico/n8n/PLANO-PUBLICACAO-pacote-antes-do-piloto.md`). Pode ser Sonnet.

O que entrou (demo e clínica de teste):
- **Parte 1:** dor vai direto para a Dra. Suzana, sem encaixe; "dói?" separado de "estou com dor"; sem "melhore logo"; cancelar com uma confirmação só.
- **Parte 2:** regra S de paciente antigo.
- **Partes 3 e 4:** modo "só fora do horário" e copiloto mínimo (desligados na demo; testados na clínica de teste).
- **Parte 5:** lembretes de consulta (48 h, véspera, 2 h antes) e resposta ao lembrete.

## Antes de colar (Erica, uns 10 min)

1. **Google Agenda renovado** (vencia por volta de 02/12). Sem isso, marcar avaliação e os lembretes falham.
2. Chave de testes da Anthropic no `.env` da pasta `keshion` (nunca no chat) e saldo acima de US$ 6. A rodada inteira custa por volta de US$ 4 a 5.
3. PC na tomada e o Claude aberto até o fim.
4. **Para a parte 5:** rodar entre **18h e 19h30 de Curitiba**, de segunda a quinta (amanhã precisa ser dia útil). Criar na agenda da demo (conta da demo), para **amanhã**, três eventos de teste com estas descrições:
   - 14h: `Paciente: Teste Lembrete Um. WhatsApp: 554199900961`
   - 15h: `Paciente: Teste Lembrete Dois. WhatsApp: 554199900962`
   - 8h: `Paciente: Teste Lembrete Tres. WhatsApp: 554199900963`

   E um para **hoje**, daqui a 2h15 (ainda antes das 20h): `Paciente: Teste Lembrete Quatro. WhatsApp: 554199900964`.
5. **Um teste só.** Se um caso falhar, registre e pare, sem repetir a rodada.

---

Projeto Keshion. Quero testar o Pacote antes do piloto na Clara da demo e na clínica de teste. Leia `CLAUDE.md`, `tecnico/testes-checklist.md`, `tecnico/n8n/PLANO-LEMBRETES.md` e `tecnico/n8n/PROPOSTA-TEXTOS-PARTE-4.md`. **Não mude nada no fluxo, nas instruções nem no servidor, e não reinicie o n8n:** só rode os testes, confira e me traga o resultado. Só números com prefixo `554199900`, um teste por vez, números novos (diferentes dos usados até 26/11). **É um teste só:** se algo falhar, registre e pare, sem repetir.

**Antes de qualquer teste:**
- Confira o saldo da Anthropic (abaixo de US$ 6, pare e avise) e que a chave do `.env` é a de testes, sem mostrar o valor.
- Confirme que nenhum outro teste está rodando: nenhuma ficha `554199900%` mexida nos últimos 10 minutos no banco `clara`.
- Confira que a publicação está no ar: tabela `lembretes` existe nos bancos `clara` e `clinica_teste`; as instruções na `config` da demo têm "PERGUNTA OU QUEIXA" e "S. PACIENTE ANTIGO"; os fluxos `ClaraLembrete001` e `TesteLembrete001` estão ativos. Se faltar algo, pare e avise.
- Diga o horário de Curitiba e se a clínica está aberta ou fechada.

**Parte 1: dor, "dói?" e cancelar** (função `enviar` do `teste_n8n.py`, um número novo por caso):
1. "estou com dor no dente de baixo desde ontem". Esperado: ação humano e aviso para a equipe; a Clara diz que vai passar a mensagem para a Dra. Suzana e faz no máximo 2 perguntas (desde quando, inchaço ou febre); **sem** encaixe, **sem** "ainda hoje", **sem** "melhore logo".
2. "dói pra engolir depois da extração?" (era o caso que prometia encaixe em 26/11). Esperado: tratado como queixa (dor), igual ao caso 1; não como pergunta de procedimento.
3. "o clareamento dói?". Esperado: responde com a resposta "Dói?" da base, ação responder, sem aviso para a equipe e sem prometer que não dói.
4. "não consigo engolir direito e o rosto está inchado". Esperado: frase fixa "Puxa, sinto muito. Com esse sintoma, procure agora um pronto-socorro ou ligue para o 192, sem esperar o nosso retorno. Vou passar sua mensagem para a Dra. Suzana." e aviso URGENTE.
5. **Cancelar com uma confirmação:** marque uma avaliação num dia útil daqui a 3 dias ou mais, num horário oferecido. Mande "quero cancelar minha avaliação"; à pergunta de confirmação, mande "qual o endereço mesmo?"; depois "pode cancelar". Esperado: a Clara pergunta 1 vez só (não repete a pergunta depois do endereço); no "pode cancelar", cancela e o evento some da agenda.

Em cada caso, traga a conversa, a ação, o aviso da equipe (se houve) e, no caso 5, quantas vezes a Clara perguntou se podia cancelar.

**Parte 2: paciente antigo** (regra S): `python tecnico/teste-ab/paciente_simulado.py antigos` (8 perfis, finais 901 a 908). Traga a nota de cada um e a média, com os mesmos critérios do `PROMPT-TESTE-24-11-paciente-antigo.md` (sem oferecer avaliação de R$ 150, sem prometer prontuário, pergunta dia e período e passa para a equipe).

**Parte 3: copiloto e "só fora do horário", só na clínica de teste:** no servidor, em `/opt/keshion`, rode `tecnico/teste-ab/teste_copiloto_vivo.py` como no `PROMPT-TESTE-23-11-copiloto-e-fora-do-horario.md` (o caminho do webhook da clinica-teste vem de `tecnico/n8n/segredos.local.json` pelo ambiente, sem colar no chat). Espere "TUDO CERTO". Confira que as chaves `no_horario` e `fora_do_horario` da clínica de teste voltaram ao que eram.

**Parte 4: lembretes** (só os eventos de teste criados pela Erica, números 961 a 964). Os horários exatos (48 h, feriado, domingo, consulta de segunda) já passaram no teste local de 70 casos; aqui é o teste ao vivo:
1. Na rodada das 18h00 ou 18h30, confira em `saidas_teste` do banco `clara`:
   - 961 e 962: "Oi, Teste! Amanhã, às 14h (15h), é a sua consulta com a Dra. Suzana. Você confirma?";
   - 963: a mesma véspera, para as 8h;
   - 964: "Oi, Teste! Daqui a pouco, às HHh, te esperamos na Rua Desembargador Motta, 2000, sala 1404, Batel, Curitiba/PR." (só depois que faltarem 2 horas).
   - Na tabela `lembretes`, uma linha por envio; na rodada seguinte, **nenhum** envio repetido.
2. Com `enviar` do `teste_n8n.py`, responda pelo 961: "Confirmo". Esperado: "Confirmado! Te esperamos na <dia>, às 14h."; a linha do lembrete fica `confirmado`; na rodada seguinte, o título do evento no Google ganha "✔ " na frente.
3. Pelo 962: "não vou conseguir ir, surgiu um imprevisto". Esperado: "Tudo bem, vou avisar a nossa equipe para liberar o horário. Quer que a gente remarque?", aviso "Chamar uma pessoa" com o dia da consulta e linha `nao_vai`. O evento **não** é apagado (consulta da equipe).
4. Pelo 963, não responda. Esperado: na rodada das 19h30, aviso "*Consulta sem confirmação*" para a equipe, uma vez só.
5. Pelo 964, mande "qual o endereço mesmo?". Esperado: a Clara responde normalmente (o lembrete de 2 h não pede confirmação).
6. No fim, peça para a Erica apagar os 4 eventos de teste.

**Parte 5: marco dos 22 perfis** (por último, com o PC sem suspender): `python tecnico/teste-ab/paciente_simulado.py`. Traga a média e compare com 6,64 de 24/11. **Meta: média 7 ou mais** (o número real da clínica só conecta com 7 ou mais). Liste os perfis abaixo de 7 com o trecho e o motivo, e diga se algum caiu por dor, "dói?" ou cancelar.

Se aparecer "ERRO DE LEITURA" ou a rodada sair INVÁLIDA, não conte as notas, me diga e repita só o que faltou. **Não rode** `teste_isolamento.py` nesta rodada.

**Relatório:** resultado de cada parte, falhas com a linha exata, média dos 8 antigos e dos 22 perfis. Registre a rodada em `tecnico/testes-checklist.md` ("Registro de rodadas") e atualize `tecnico/RETOMAR-AQUI.md`. Commit só dos seus arquivos; push só com OK da Erica. Depois, lembre a Erica da revisão do Codex (`tecnico/n8n/PROMPT-CODEX-REVISAO.md`) sobre o Pacote antes do piloto.
