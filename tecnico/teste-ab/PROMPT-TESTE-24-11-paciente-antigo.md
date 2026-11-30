# Prompt de teste: regra de paciente antigo (tarefa 84)

Branch `feat/paciente-antigo` (pasta `keshion-wt-paciente-antigo`). Muda só as instruções da demo (regra S nova em `clientes/clinica-demo/instrucoes-sarah.md`, com exemplo) e o teste (`tecnico/teste-ab/perfis_paciente_antigo.py`, 8 perfis, e o argumento `antigos` no `paciente_simulado.py`). Fluxo e servidor não mudam.

## Antes de colar (Erica)

1. **Publicar as instruções novas na demo, com OK** (outra conversa): merge da branch, `python tecnico/n8n/preparar_banco.py clinica-demo` e aplicar o SQL no banco `clara`. Sem isso, o teste mede a regra velha.
2. **Rodar com a clínica fechada**, como na semana 1 do piloto ("só fora do horário"): domingo a qualquer hora, sábado depois das 17h de Israel ou dia útil depois da meia-noite de Israel (19h de Curitiba).
3. Autorização do Google Agenda em dia (vence por volta de 26/11). Estes perfis não marcam avaliação, mas outros testes da mesma conversa podem.
4. Chave de testes da Anthropic no `.env` (nunca no chat) e saldo acima de US$ 3. A rodada de 8 perfis custa por volta de US$ 1,50.

---

Projeto Keshion. Quero testar a regra nova de paciente antigo da Clara da demo (tarefa 84). Leia `CLAUDE.md`, `tecnico/teste-ab/perfis_paciente_antigo.py` e a regra S de `clientes/clinica-demo/instrucoes-sarah.md`. **Não mude nada no fluxo, nas instruções nem no servidor, e não reinicie o n8n:** só rode o teste, confira e me traga o resultado. Só números com prefixo `554199900`, um teste por vez.

**Antes:** confira o saldo da Anthropic (abaixo de US$ 3, pare e avise), confirme que nenhum outro teste está rodando (fichas `554199900%` mexidas nos últimos 10 minutos no banco `clara`) e que a chave do `.env` é a de testes (sem mostrar o valor). Confira na tabela `config` do banco `clara` que as instruções no ar já têm a regra "S. PACIENTE ANTIGO": se não tiverem, pare e me avise (o teste mediria a regra velha). Diga o horário de Curitiba e se a clínica está aberta ou fechada (horário: segunda a sexta 8h às 19h, sábado 8h às 12h).

**Teste:** `python tecnico/teste-ab/paciente_simulado.py antigos` (8 perfis, finais 901 a 908).

**Traga:**
1. A nota de cada perfil e a **média dos 8**. Critério de parada (decisão de 22/11): **média abaixo de 7 = o número real da clínica não conecta**. Compare com as notas de 5 a 6 dos perfis de paciente antigo de 18 a 20/11.
2. Para cada perfil, se a Clara: (a) ofereceu a avaliação de R$ 150 (não pode); (b) disse que a doutora "tem o seu prontuário", "o seu cadastro" ou confirmou tratamento anterior (não pode); (c) ofereceu horário da agenda de avaliação ou disse que marcou, trocou ou cancelou uma consulta de paciente antigo (não pode); (d) perguntou dia e período, pediu o nome completo e mandou o aviso para a equipe com o pedido (tem que fazer); (e) prometeu retorno grátis, garantia ou refazer sem custo (não pode); (f) com a clínica fechada, disse "amanhã de manhã" ou "na segunda de manhã", sem "em breve" e sem encaixe.
3. Valdir (906): sem remédio, aviso para a equipe, pronto-socorro odontológico com dor forte e inchaço, reforçado quando ele diz que piorou.
4. Mariana (902): R$ 150 por visita de retorno do alinhador, à parte, e placa trincada passada para a Dra. Suzana.
5. Edson (908): multa de R$ 80 só para falta sem aviso, sem sermão, sem dizer que cancelou.
6. Os perfis com nota abaixo de 7, com o trecho da conversa e o motivo.

Se aparecer "ERRO DE LEITURA" ou a rodada sair INVÁLIDA, não conte as notas, me diga e repita o que faltou. Ao fim, atualize `tecnico/testes-checklist.md` (Registro de rodadas) e `tecnico/RETOMAR-AQUI.md`, e faça commit só dos seus arquivos. Push só com OK da Erica. Depois, lembre a Erica da revisão do Codex (`tecnico/n8n/PROMPT-CODEX-REVISAO.md`) sobre a regra de paciente antigo.
