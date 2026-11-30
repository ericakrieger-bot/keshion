# Prompt para a conversa de testes: modo "só fora do horário" e copiloto (23/11)

Colar na conversa de testes **depois** que a publicação for feita com OK da Erica (ver "Antes" abaixo). Pode ser Sonnet. Um teste por vez.

---

Projeto Keshion. Leia `tecnico/testes-checklist.md` e `tecnico/n8n/PLANO-COPILOTO.md`. Teste o modo "só fora do horário" e o copiloto mínimo, publicados a partir da branch `feat/copiloto-e-fora-do-horario`. Não reinicie o n8n. Rode um teste por vez e só com números de prefixo `554199900`.

**Antes (confirme que foi feito; se não foi, pare e avise):**
1. `banco.sql` novo aplicado nos bancos `clara` e `clinica_teste` (cria a tabela `copiloto_pendentes`; não muda as outras).
2. Fluxos novos da demo e da clínica de teste importados e publicados (import e publish), com cópia dos anteriores.
3. Nenhum outro teste rodando.

**Testes, nesta ordem:**

1. **Copiloto e modo quieto, ao vivo, só na clínica de teste.** No servidor, em `/opt/keshion`: copie `tecnico/teste-ab/teste_copiloto_vivo.py` e rode `python3 teste_copiloto_vivo.py <caminho do webhook da clinica-teste>` (o caminho está em `tecnico/n8n/segredos.local.json`, passe pelo ambiente, sem colar no chat). Ele muda `no_horario`/`fora_do_horario` só durante o teste, devolve os valores antigos no fim e apaga as fichas de teste. Confere: modo quieto (guarda e não responde), sugestão esperando, "ok", correção, "não", pedido de marcação sem evento na agenda, duas pacientes com código, sugestão substituída, sugestão obsoleta depois de resposta automática e reenvio do mesmo id. Espere "TUDO CERTO". Cada FALHA: copie a linha e o que veio depois da seta.
2. **Regressão do fluxo, demo sem as chaves (deve agir como antes):** `teste_n8n.py` (56 mensagens) e uma rodada de `paciente_simulado.py` (22 perfis). PC sem suspender.
3. **Isolamento:** `teste_isolamento.py`.
4. Conferir à mão que a agenda da demo não ganhou evento de teste.

**Relatório:** resultado de cada teste, falhas com a linha exata, e se as chaves `no_horario`/`fora_do_horario` da clínica de teste voltaram ao que eram. Registre a rodada em `tecnico/testes-checklist.md` ("Registro de rodadas").
