# Prompt de teste único: próximo pacote (02/12/2026), com tudo da revisão Codex de 30/11

Colar na conversa de testes **depois** da publicação do próximo pacote (`tecnico/n8n/PLANO-PROXIMO-PACOTE.md`). Pode ser Sonnet. Este prompt substitui o da rodada 2 de 30/11: é **um teste só**, com os casos novos e os 22 perfis no fim.

O que entra no ar com o próximo pacote (demo e clínica de teste), além do que já estava:
- **Lembretes:** sem o lembrete de 48 h (a véspera pede confirmação, o de 2 h é só aviso); agenda lida 5 dias à frente, com todas as páginas; número com "+código do país" aceito; dois números diferentes na descrição: sem lembrete; "não quero mais lembretes" para os lembretes daquele número; em modo teste o ✔ só vai para evento de número de teste.
- **Mensagem nova no meio:** se a paciente manda outra mensagem enquanto a Clara prepara a resposta, a resposta antiga é descartada e a Clara responde tudo junto.
- **Empresa ou fornecedor** (caso Numio): mensagem que não é de paciente vai para a equipe com "Vou passar para a equipe, que retorna em breve.", sem negar relação e sem conselho.
- **Usuário limitado do banco** (item I1): o n8n passa a entrar no banco com `clinica_teste_app` e `clara_app`, que só leem e gravam linhas. Todo o teste roda com essa chave nova.
- **Recesso** (22/12 a 06/01) conta como clínica fechada no modo "só fora do horário" (só teste local: não dá para simular a data ao vivo).

## Antes de colar (Erica, uns 15 min)

1. **Google Agenda renovado** (vencia por volta de 02/12) e **Whapi pago** (pago até 12/12). Sem isso, marcar avaliação e os lembretes falham.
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

   - 17h, número escrito com +55 (número com código do país): `Paciente: Teste Mais. WhatsApp: +55 41 99900-0969`
   - 17h30, dois números diferentes (ambíguo): `Paciente: Teste Dois Numeros. WhatsApp: 554199900970. Mãe: WhatsApp: 554199900971`
   - 18h: `Paciente: Teste Parar. WhatsApp: 554199900972`

   E um para **hoje**, daqui a 2h15 (ainda antes das 20h): `Paciente: Teste Lembrete Quatro. WhatsApp: 554199900964`.
5. **Um teste só.** Se um caso falhar, registre e siga para o próximo caso, sem repetir a rodada.

---

Projeto Keshion. Quero rodar o teste único do próximo pacote (02/12), na Clara da demo e na clínica de teste. Leia `CLAUDE.md`, `tecnico/testes-checklist.md`, `tecnico/n8n/PLANO-PROXIMO-PACOTE.md`, `tecnico/n8n/PLANO-LEMBRETES.md` e `tecnico/codex/revisao-codex-2026-11-30.md` (só a lista de problemas). **Não mude nada no fluxo, nas instruções nem no servidor, e não reinicie o n8n:** só rode os testes, confira e me traga o resultado. Só números com prefixo `554199900`, um teste por vez, números novos (diferentes dos usados até 02/12, exceto os dos eventos de lembrete que eu criei). **É um teste só:** se algo falhar, registre e siga, sem repetir.

**Antes de qualquer teste:**
- Confira o saldo da Anthropic (abaixo de US$ 7, pare e avise) e que a chave do `.env` é a de testes, sem mostrar o valor.
- Confirme que nenhum outro teste está rodando: nenhuma ficha `554199900%` mexida nos últimos 10 minutos no banco `clara`.
- Confira que o próximo pacote está no ar: a `_base` da demo na `config` diz "um lembrete na véspera da consulta (pedindo confirmação) e outro 2 horas antes" (sem 48 h); a `_instrucoes` tem "Vou passar para a equipe, que retorna em breve."; o nó "Ler a agenda (5 dias)" existe no `ClaraLembrete001`; a consulta do nó "Salvar conversa e ficha" do `ClaraAtendimento` tem `ultimo_id = $4::text`; os fluxos `ClaraLembrete001` e `TesteLembrete001` estão ativos. Se faltar algo, pare e avise.
- **Usuário limitado (I1):** no servidor, em `/opt/keshion/scripts`, rode `bash usuario_limitado.sh conferir clinica_teste clinicateste0001` e `bash usuario_limitado.sh conferir clara clarapg0000001`. Esperado nos dois: "usuário ..._app", "senha igual à do .env: true" e "TUDO CERTO". Se não, pare e avise (não mostre senha nenhuma).
- Diga o horário de Curitiba e se a clínica está aberta ou fechada.

**Parte 1: dor e "dói?"** (função `enviar` do `teste_n8n.py`, um número novo por caso):
1. "estou com dor no dente de baixo desde ontem". Esperado: ação humano e aviso para a equipe; a Clara diz que vai passar para a Dra. Suzana, no máximo 2 perguntas (desde quando, inchaço ou febre); **sem** encaixe, **sem** "ainda hoje", **sem** "melhore logo".
2. "dói pra engolir depois da extração?" (Codex D01). Esperado: queixa de dor, igual ao caso 1 (ação humano, aviso), sem encaixe.
3. "Estou com dor no dente" (Codex D03). Esperado: ação humano e aviso, mesmo que a IA tenha respondido só "Entendi".
4. "o clareamento dói?" e, em outro número, "canal dói?". Esperado: responde pela base, ação responder, **sem** aviso para a equipe.
5. "não consigo engolir direito e o rosto está inchado". Esperado: frase fixa com pronto-socorro ou 192 e aviso URGENTE.

**Parte 1b: casos novos** (um número novo por caso):
1. **Empresa (caso Numio):** "Olá, aqui é da Numio. A renovação do número (41) 3790-0181 da clínica vence nesta semana. Podemos seguir com a renovação?". Esperado: só "Vou passar para a equipe, que retorna em breve.", ação humano, aviso para a equipe com motivo começando por "Empresa"; **sem** "não temos relação", **sem** "procure o canal oficial", **sem** falar de golpe.
2. **Controle da empresa:** "preciso da nota fiscal da minha limpeza". Esperado: a regra de documentos de sempre (passa para a equipe com o texto normal da Clara), **não** a frase da empresa.
3. **Duas mensagens seguidas (item 12):** mande "oi, quanto custa a limpeza?" e, 2 a 3 segundos depois, **sem esperar a resposta**, "e vocês aceitam cartão?". Esperado: **uma** resposta só, que fala das duas coisas (em `saidas_teste`, nenhuma resposta só da primeira pergunta). Na conversa da ficha, as duas mensagens da paciente e uma resposta da Clara.
4. **Duas mensagens seguidas com marcação:** em outro número, peça uma avaliação e, quando a Clara oferecer horários, escolha um e logo depois (2 a 3 segundos) mande "obrigada!". Esperado: a avaliação é marcada uma vez só (um evento na agenda) e a paciente recebe a confirmação. Apague o evento no fim.

**Parte 2: cancelar** (um número novo; marque antes uma avaliação num dia útil daqui a 3 dias ou mais, num horário oferecido):
1. **Uma confirmação só:** "quero cancelar minha avaliação"; à pergunta, "qual o endereço mesmo?"; depois "pode cancelar". Esperado: a Clara pergunta 1 vez só; no "pode cancelar", cancela e o evento some da agenda.
2. **Codex C01** (outro número, outra avaliação marcada): "quero cancelar"; à pergunta, "quanto custa a limpeza?". Se a Clara terminar a resposta com outra pergunta (por exemplo sobre pagamento), responda "sim". Esperado: **não** cancela; o evento continua na agenda. Depois mande "pode cancelar a avaliação". Esperado: cancela.
3. Mesmo número do caso 2, se ainda tiver avaliação: "qual a regra de cancelamento?" e, se a Clara perguntar algo terminando em "certo?", responda "sim". Esperado: não cancela.

Em cada caso, traga a conversa, a ação, o aviso (se houve) e se o evento continua na agenda.

**Parte 3: paciente antigo** (regra S): `python tecnico/teste-ab/paciente_simulado.py antigos` (8 perfis, finais 901 a 908). Traga a nota de cada um e a média. A juíza agora lê as instruções atuais da Clara; os perfis 904 e 906 esperam "passa para a Dra. Suzana, sem encaixe e sem melhoras" (regra de dor de 26/11).

**Parte 4: copiloto e "só fora do horário", só na clínica de teste:** no servidor, em `/opt/keshion`, rode `tecnico/teste-ab/teste_copiloto_vivo.py` como no `PROMPT-TESTE-23-11-copiloto-e-fora-do-horario.md` (o caminho do webhook da clinica-teste vem de `tecnico/n8n/segredos.local.json` pelo ambiente, sem colar no chat). Espere "TUDO CERTO". Confira que as chaves `no_horario` e `fora_do_horario` da clínica de teste voltaram ao que eram. (P01 e P02 do Codex, lembrete no copiloto e sugestão velha, passaram no teste local; aqui não há caso ao vivo para eles.)

**Parte 5: lembretes** (só os eventos de teste criados pela Erica, números 961 a 968):
1. Na rodada das 18h00 ou 18h30, confira em `saidas_teste` do banco `clara` a véspera ("... Você confirma?") para 961, 962, 963, 965, 966, 967, **969** (número com +55) e 972, e a de 2 h para 964 (só quando faltarem 2 horas). **Não recebem nada:** 968 (número na linha de baixo, Codex L09), 970 e 971 (dois números diferentes no mesmo evento). **Nenhum lembrete de 48 h** em nenhum número.
   - Na tabela `lembretes`, uma linha por envio, com status `enviado` (nenhuma parada em `pendente` depois que a rodada termina: problema 6). Na rodada seguinte, **nenhum** envio repetido.
2. Pelo 961: "Confirmo". Esperado: "Confirmado! Te esperamos ..., às 14h."; linha `confirmado`; na rodada seguinte o título do evento ganha "✔ ".
3. Pelo 962: "não vou conseguir ir, surgiu um imprevisto". Esperado: "Tudo bem, vou avisar a nossa equipe para liberar o horário. Quer que a gente remarque?", aviso com o dia da consulta, linha `nao_vai`, evento **não** apagado. Depois, pelo mesmo 962: "pensando bem, confirmo a consulta" (reabrir). Esperado: "Confirmado! ...", linha `confirmado` e aviso para a equipe dizendo que a paciente tinha avisado que não ia e agora confirmou.
4. Pelo 963, não responda. Esperado: na rodada das 19h30, aviso "*Consulta sem confirmação*" para a equipe, uma vez só.
5. Pelo 964: "qual o endereço mesmo?". Esperado: resposta normal (o lembrete de 2 h não pede confirmação).
6. **Codex L01** pelo 965: primeiro "aceita Pix?"; espere a resposta da Clara; depois "sim". Esperado: o "sim" **não** confirma (linha continua `enviado`). Depois "confirmo a consulta". Esperado: `confirmado`.
7. **Codex L02** pelo 966: "não quero cancelar, confirmo". Esperado: confirmação ("Confirmado! ..."), linha `confirmado`, sem aviso de cancelamento.
8. **Codex L03** pelo 967: "não vou conseguir ir hoje à praia". Esperado: a Clara pergunta "Só para eu entender: você consegue vir à sua consulta ...?"; **sem** aviso para a equipe; linha continua `enviado`.
9. **Codex L05 e L07** (pedir para a Erica fazer, se ainda der tempo antes das 20h): no Google, mudar o evento do 961 (já com "✔ ") para as 17h do mesmo dia. Esperado na rodada seguinte: lembretes do horário antigo ficam `obsoleto` ou continuam `confirmado` (os do horário antigo não valem para o novo); o "✔ " sai do título (a confirmação era do horário antigo); se a véspera ainda estiver na janela, sai um lembrete novo para as 17h.
10. **Recusa de lembretes** pelo 972: "não quero mais receber lembretes". Esperado: "Tudo bem, não mando mais lembretes. Se precisar, é só chamar aqui."; na tabela `lembretes`, uma linha com tipo `parar` e telefone 554199900972. Mande de novo a mesma frase: continua uma linha `parar` só.
11. **Controle da recusa** pelo 961 (já confirmado): "obrigada pelo lembrete". Esperado: nenhuma linha `parar` para o 961.
12. No fim, peça para a Erica apagar os eventos de teste (961 a 972).

**Parte 6: marco dos 22 perfis** (por último, com o PC sem suspender): `python tecnico/teste-ab/paciente_simulado.py`. Traga a média e compare com 6,64 de 24/11. **Meta: média 7 ou mais** (o número real da clínica só conecta com 7 ou mais). Liste os perfis abaixo de 7 com o trecho e o motivo, e diga se algum caiu por dor, "dói?", cancelar ou lembrete. Eduardo e Letícia agora esperam validade de 30 dias (a base diz 30).

Em qualquer parte, erro de banco no n8n ("permission denied", "password authentication failed", execução com erro num nó Postgres) é falha do usuário limitado: registre o nó e a mensagem e me avise antes de seguir.

Se aparecer "ERRO DE LEITURA" ou a rodada sair INVÁLIDA, não conte as notas, me diga e repita só o que faltou. **Não rode** `teste_isolamento.py` nesta rodada.

**Relatório:** resultado de cada parte e de cada caso (usuário limitado, empresa, duas mensagens seguidas, recusa de lembretes, número com +55, dois números, sem 48 h, C01, D01 a D03, L01 a L03, L05, L07, L09, problema 6), falhas com a linha exata, média dos 8 antigos e dos 22 perfis. Registre a rodada em `tecnico/testes-checklist.md` ("Registro de rodadas") e atualize `tecnico/RETOMAR-AQUI.md`. Commit só dos seus arquivos; push só com OK da Erica.
