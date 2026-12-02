# Teste do SQL num banco descartável (02/12/2026)

Codex item 11 (F do `PLANO-PROXIMO-PACOTE.md`). Aprovado pela Erica em 02/12, "contanto que realmente seja apagado", com OK direto na sessão técnica.

## O que foi feito

1. No Postgres do servidor, criado o banco temporário `teste_sql_descartavel_20261202`, só com a **estrutura** das tabelas do banco `clara` (`pg_dump -s`, sem nenhum dado). Conferido: 0 linhas em `pacientes` antes do teste.
2. Rodado o arquivo montado por `teste_sql_banco_descartavel.js` (consultas copiadas dos fluxos gerados da demo, com fichas inventadas de números `554199900...`). Nada mexeu na demo, na clínica de teste nem no n8n, que não foi reiniciado.
3. Resultado registrado aqui (abaixo) **antes** de apagar.
4. Banco apagado e conferido (seção "Apagado").

Para repetir: `python gerar_fluxos.py clinica-demo`, `node teste_sql_banco_descartavel.js > teste.sql` e os mesmos passos, sempre com OK da Erica e apagando no fim.

## Resultado: 12 de 12 certos

```
OK     mensagem ainda é a última: salva a conversa e limpa a fila
OK     chegou mensagem nova no meio: nada é salvo, a fila fica inteira
OK     mensagem nova no meio, mas o turno já marcou: salva (a agenda já mudou)
OK     #reiniciar no meio (ultimo_id vazio): continua descartando
OK     resposta ao lembrete com a mensagem ainda a última: grava "confirmado" e limpa a ficha
OK     mensagem nova no meio: não grava (o próximo turno entende de novo)
OK     "não quero mais lembretes": grava uma linha "parar" (início vazio não dá erro)
OK     pedir de novo não duplica a linha "parar"
OK     início vazio numa resposta comum não dá erro de data (nullif)
OK     quem pediu para parar aparece em "parados"; os outros não
OK     sem a chave modo_teste no banco: vale modo teste (igual ao Envio)
OK     modo_teste = 0: fora do modo teste
```

Saída do psql: código 0 (o arquivo roda com `ON_ERROR_STOP`, então qualquer erro de SQL pararia o teste).

O que isso confirma no Postgres de verdade (não só no teste local): a regra "mensagem nova no meio" (item 12) no `Salvar conversa e ficha` e no `Lembrete: gravar a resposta`; a linha `parar` cabe na tabela `lembretes` como ela é hoje (sem coluna nova, a chave única `evento, tipo, inicio` impede duplicar); `nullif` no início vazio não dá erro de data; a leitura de quem parou; e o `modo_teste` da config dos lembretes.

## Apagado

02/12/2026, 06h40 do servidor: `dropdb teste_sql_descartavel_20261202` com código 0. Conferido em seguida: a lista de bancos voltou a ser só `clara, clinica_teste, n8n, postgres, template0, template1`, a consulta pelo nome do banco temporário devolve 0, e o arquivo `/tmp/teste_sql_descartavel.sql` do servidor também foi apagado (o commit anterior diz "13 de 13" por engano de contagem: são 12 verificações).
