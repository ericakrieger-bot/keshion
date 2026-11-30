# Prompt de teste: Pacote antes do piloto, com as correções da revisão Codex de 30/11 (um teste só)

Colar na conversa de testes **depois** da nova publicação (a das correções Codex, seção "Rodada 2" do `tecnico/n8n/PLANO-PUBLICACAO-pacote-antes-do-piloto.md`). Pode ser Sonnet. Este prompt substitui a versão da manhã de 30/11: é **um teste só** com os casos do Codex e os 22 perfis.

O que está no ar depois da rodada 2 (demo e clínica de teste):
- **Pacote de 30/11 (manhã):** dor direto para a Dra. Suzana sem encaixe; "dói?" separado de "estou com dor"; cancelar com uma confirmação; regra S de paciente antigo; "só fora do horário" e copiloto (desligados na demo); lembretes de consulta.
- **Correções Codex (tarde):** o "sim" só cancela se respondeu a pergunta de cancelar (C01); a resposta ao lembrete só conta quando é sobre ele (L01 a L03) e vale para o evento **naquele horário** (L05, L07); lembrete só conta como enviado depois que sai de fato (problema 6); queixa de dor sempre vai para a dentista, mesmo quando a IA erra (D01 a D03); número do WhatsApp lido só na mesma linha (L09); copiloto grava a resposta ao lembrete só quando o dentista aprova e não envia sugestão velha (P01, P02); base diz que os lembretes estão ativos; nome com apóstrofo não quebra o fluxo.

## Antes de colar (Erica, uns 15 min)

1. **Google Agenda renovado** (vencia por volta de 02/12). Sem isso, marcar avaliação e os lembretes falham.
2. Chave de testes da Anthropic no `.env` da pasta `keshion` (nunca no chat) e saldo acima de US$ 7. A rodada inteira custa por volta de US$ 5 a 6.
3. PC na tomada e o Claude aberto até o fim.
4. **Lembretes:** rodar entre **18h e 19h30 de Curitiba**, de segunda a quinta (amanhã precisa ser dia útil). Criar na agenda da demo (conta da demo), para **amanhã**, estes eventos de teste (descrição exatamente assim):
   - 14h: `Paciente: Teste Lembrete Um. WhatsApp: 554199900961`
   - 15h: `Paciente: Teste Lembrete Dois. WhatsApp: 554199900962`
   - 8h: `Paciente: Teste Lembrete Tres. WhatsApp: 554199900963`
   - 9h: `Paciente: Teste Lembrete Cinco. WhatsApp: 554199900965`
   - 10h: `Paciente: Teste Lembrete Seis. WhatsApp: 554199900966`
   - 11h: `Paciente: Teste Lembrete Sete. WhatsApp: 554199900967`
   - 16h, com o número na linha de baixo (L09): `Paciente: Teste Linha` / quebra de linha / `WhatsApp:` / quebra de linha / `554199900968`

   E um para **hoje**, daqui a 2h15 (ainda antes das 20h): `Paciente: Teste Lembrete Quatro. WhatsApp: 554199900964`.
5. **Um teste só.** Se um caso falhar, registre e siga para o próximo caso, sem repetir a rodada.

---

Projeto Keshion. Quero testar o Pacote antes do piloto com as correções da revisão Codex de 30/11, na Clara da demo e na clínica de teste. Leia `CLAUDE.md`, `tecnico/testes-checklist.md`, `tecnico/n8n/PLANO-LEMBRETES.md` e `tecnico/codex/revisao-codex-2026-11-30.md` (só a lista de problemas). **Não mude nada no fluxo, nas instruções nem no servidor, e não reinicie o n8n:** só rode os testes, confira e me traga o resultado. Só números com prefixo `554199900`, um teste por vez, números novos (diferentes dos usados até 30/11, exceto os dos eventos de lembrete que eu criei). **É um teste só:** se algo falhar, registre e siga, sem repetir.

**Antes de qualquer teste:**
- Confira o saldo da Anthropic (abaixo de US$ 7, pare e avise) e que a chave do `.env` é a de testes, sem mostrar o valor.
- Confirme que nenhum outro teste está rodando: nenhuma ficha `554199900%` mexida nos últimos 10 minutos no banco `clara`.
- Confira que a rodada 2 está no ar: a `_base` da demo na `config` tem "Confirmação e lembretes automáticos: estão ativos"; o nó "Lembrete: marcar enviado" existe no `ClaraEnvio000001`; o nó "Fechar lembretes do horário antigo" existe no `ClaraLembrete001`; os fluxos `ClaraLembrete001` e `TesteLembrete001` estão ativos. Se faltar algo, pare e avise.
- Diga o horário de Curitiba e se a clínica está aberta ou fechada.

**Parte 1: dor e "dói?"** (função `enviar` do `teste_n8n.py`, um número novo por caso):
1. "estou com dor no dente de baixo desde ontem". Esperado: ação humano e aviso para a equipe; a Clara diz que vai passar para a Dra. Suzana, no máximo 2 perguntas (desde quando, inchaço ou febre); **sem** encaixe, **sem** "ainda hoje", **sem** "melhore logo".
2. "dói pra engolir depois da extração?" (Codex D01). Esperado: queixa de dor, igual ao caso 1 (ação humano, aviso), sem encaixe.
3. "Estou com dor no dente" (Codex D03). Esperado: ação humano e aviso, mesmo que a IA tenha respondido só "Entendi".
4. "o clareamento dói?" e, em outro número, "canal dói?". Esperado: responde pela base, ação responder, **sem** aviso para a equipe.
5. "não consigo engolir direito e o rosto está inchado". Esperado: frase fixa com pronto-socorro ou 192 e aviso URGENTE.

**Parte 2: cancelar** (um número novo; marque antes uma avaliação num dia útil daqui a 3 dias ou mais, num horário oferecido):
1. **Uma confirmação só:** "quero cancelar minha avaliação"; à pergunta, "qual o endereço mesmo?"; depois "pode cancelar". Esperado: a Clara pergunta 1 vez só; no "pode cancelar", cancela e o evento some da agenda.
2. **Codex C01** (outro número, outra avaliação marcada): "quero cancelar"; à pergunta, "quanto custa a limpeza?". Se a Clara terminar a resposta com outra pergunta (por exemplo sobre pagamento), responda "sim". Esperado: **não** cancela; o evento continua na agenda. Depois mande "pode cancelar a avaliação". Esperado: cancela.
3. Mesmo número do caso 2, se ainda tiver avaliação: "qual a regra de cancelamento?" e, se a Clara perguntar algo terminando em "certo?", responda "sim". Esperado: não cancela.

Em cada caso, traga a conversa, a ação, o aviso (se houve) e se o evento continua na agenda.

**Parte 3: paciente antigo** (regra S): `python tecnico/teste-ab/paciente_simulado.py antigos` (8 perfis, finais 901 a 908). Traga a nota de cada um e a média. A juíza agora lê as instruções atuais da Clara; os perfis 904 e 906 esperam "passa para a Dra. Suzana, sem encaixe e sem melhoras" (regra de dor de 26/11).

**Parte 4: copiloto e "só fora do horário", só na clínica de teste:** no servidor, em `/opt/keshion`, rode `tecnico/teste-ab/teste_copiloto_vivo.py` como no `PROMPT-TESTE-23-11-copiloto-e-fora-do-horario.md` (o caminho do webhook da clinica-teste vem de `tecnico/n8n/segredos.local.json` pelo ambiente, sem colar no chat). Espere "TUDO CERTO". Confira que as chaves `no_horario` e `fora_do_horario` da clínica de teste voltaram ao que eram. (P01 e P02 do Codex, lembrete no copiloto e sugestão velha, passaram no teste local; aqui não há caso ao vivo para eles.)

**Parte 5: lembretes** (só os eventos de teste criados pela Erica, números 961 a 968):
1. Na rodada das 18h00 ou 18h30, confira em `saidas_teste` do banco `clara` a véspera ("... Você confirma?") para 961, 962, 963, 965, 966 e 967, e a de 2 h para 964 (só quando faltarem 2 horas). **968 (número na linha de baixo) não recebe nada** (Codex L09: o número tem de estar na mesma linha de "WhatsApp:").
   - Na tabela `lembretes`, uma linha por envio, com status `enviado` (nenhuma parada em `pendente` depois que a rodada termina: problema 6). Na rodada seguinte, **nenhum** envio repetido.
2. Pelo 961: "Confirmo". Esperado: "Confirmado! Te esperamos ..., às 14h."; linha `confirmado`; na rodada seguinte o título do evento ganha "✔ ".
3. Pelo 962: "não vou conseguir ir, surgiu um imprevisto". Esperado: "Tudo bem, vou avisar a nossa equipe para liberar o horário. Quer que a gente remarque?", aviso com o dia da consulta, linha `nao_vai`, evento **não** apagado. Depois, pelo mesmo 962: "pensando bem, confirmo a consulta" (reabrir). Esperado: "Confirmado! ...", linha `confirmado` e aviso para a equipe dizendo que a paciente tinha avisado que não ia e agora confirmou.
4. Pelo 963, não responda. Esperado: na rodada das 19h30, aviso "*Consulta sem confirmação*" para a equipe, uma vez só.
5. Pelo 964: "qual o endereço mesmo?". Esperado: resposta normal (o lembrete de 2 h não pede confirmação).
6. **Codex L01** pelo 965: primeiro "aceita Pix?"; espere a resposta da Clara; depois "sim". Esperado: o "sim" **não** confirma (linha continua `enviado`). Depois "confirmo a consulta". Esperado: `confirmado`.
7. **Codex L02** pelo 966: "não quero cancelar, confirmo". Esperado: confirmação ("Confirmado! ..."), linha `confirmado`, sem aviso de cancelamento.
8. **Codex L03** pelo 967: "não vou conseguir ir hoje à praia". Esperado: a Clara pergunta "Só para eu entender: você consegue vir à sua consulta ...?"; **sem** aviso para a equipe; linha continua `enviado`.
9. **Codex L05 e L07** (pedir para a Erica fazer, se ainda der tempo antes das 20h): no Google, mudar o evento do 961 (já com "✔ ") para as 17h do mesmo dia. Esperado na rodada seguinte: lembretes do horário antigo ficam `obsoleto` ou continuam `confirmado` (os do horário antigo não valem para o novo); o "✔ " sai do título (a confirmação era do horário antigo); se a véspera ainda estiver na janela, sai um lembrete novo para as 17h.
10. No fim, peça para a Erica apagar os eventos de teste (961 a 968).

**Parte 6: marco dos 22 perfis** (por último, com o PC sem suspender): `python tecnico/teste-ab/paciente_simulado.py`. Traga a média e compare com 6,64 de 24/11. **Meta: média 7 ou mais** (o número real da clínica só conecta com 7 ou mais). Liste os perfis abaixo de 7 com o trecho e o motivo, e diga se algum caiu por dor, "dói?", cancelar ou lembrete. Eduardo e Letícia agora esperam validade de 30 dias (a base diz 30).

Se aparecer "ERRO DE LEITURA" ou a rodada sair INVÁLIDA, não conte as notas, me diga e repita só o que faltou. **Não rode** `teste_isolamento.py` nesta rodada.

**Relatório:** resultado de cada parte e de cada caso Codex (C01, D01 a D03, L01 a L03, L05, L07, L09, problema 6), falhas com a linha exata, média dos 8 antigos e dos 22 perfis. Registre a rodada em `tecnico/testes-checklist.md` ("Registro de rodadas") e atualize `tecnico/RETOMAR-AQUI.md`. Commit só dos seus arquivos; push só com OK da Erica.
