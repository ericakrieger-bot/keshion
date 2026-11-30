# Modo "só fora do horário" e copiloto mínimo (21 a 23/11/2026)

Status: **construído e testado no PC** na branch local `feat/copiloto-e-fora-do-horario` (pasta `keshion-wt-copiloto`). Não publicado, sem push.

## Decisões da Erica

- **21/11:** o 1º piloto começa com a Clara respondendo só fora do horário de atendimento. O copiloto entra na semana 2.
- **22/11:** aprovação pelo **WhatsApp pessoal do dentista** (o número `aprovador`), vinda do número da clínica. **Nunca envia sozinha:** espera a aprovação o tempo que for. **Sem agenda no copiloto:** a Clara pergunta dia, período, nome e telefone, e o dentista escreve o horário (opção B, confirmada em 23/11).
- **22/11 (noite), versão mínima:** o copiloto dura 3 dias úteis na semana 2. Sem plano B (secretária, "recebi, já te respondo"). Depois dos 3 dias, a Clara responde sozinha no horário também. O "só fora do horário" entra na publicação de 27/11, junto com a regra de paciente antigo. Prazo do copiloto no Notion: 10/12.

## Como liga e desliga

Duas chaves em `config_no_banco` do `clientes/<slug>/clinica.json` (vão para a tabela `config` do banco):

| Fase | `no_horario` | `fora_do_horario` |
|---|---|---|
| Semana 1 (só fora do horário) | `nao` | `sim` |
| Semana 2, 3 dias úteis (copiloto) | `copiloto` | `sim` |
| Depois | `sim` | `sim` |

`sim` = responde sozinha; `copiloto` = escreve e espera o dentista; `nao` = fica quieta e só guarda a conversa (a equipe responde pelo celular da clínica). Sem as chaves, vale `sim` e `sim` (a demo não muda). Trocar de fase é uma linha de SQL na tabela `config`, sem publicar o fluxo de novo.

O horário fica em `horario_atendimento` no `clinica.json` (obrigatório quando alguma chave não é `sim`). Os feriados de `agenda.regras` contam como fechado.

## Como o dentista aprova

Do número da clínica chega no WhatsApp dele:

> *Aprovar resposta C7* · Maria (final 4521)
> Paciente: quanto custa a limpeza?
> Sugestão da Clara: A limpeza fica entre R$ 280 e R$ 350...
> Responda *ok* para enviar, *não* para não enviar nada, ou escreva o texto exato que vai para a paciente.

- **ok:** a sugestão vai para a paciente. **Texto:** vai o texto do dentista, e ele fica na conversa para a Clara seguir dali. **não:** nada é enviado (ele responde por conta própria).
- Começou com "ok", "sim" ou "não" e continuou (ex.: "ok, mas muda o preço"): a Clara pergunta de novo, para não mandar uma instrução para a paciente.
- Mais de uma esperando: ele começa pelo código ("C7 ok").
- Avisos (urgência, chamar uma pessoa, pedido de marcação) continuam saindo na hora.
- Não envia (e avisa o dentista) quando: a paciente mandou mensagem nova antes (chega uma sugestão nova no lugar), a equipe já respondeu pelo celular, ou ela já recebeu outra resposta depois (sairia fora de ordem).
- Falha técnica no copiloto: a paciente não recebe a frase de espera; só a equipe é avisada.

## Risco e como voltar atrás

🟡 Médio: mexe na entrada das mensagens e no fim do atendimento. Com as chaves ausentes, o caminho é o mesmo de hoje (testes antigos: mesmos resultados). Voltar atrás: chaves em `sim` (efeito na hora) ou reimportar a cópia do fluxo anterior. Antes de ligar, rodar o `banco.sql` (cria a tabela `copiloto_pendentes`).

## Testes

- No PC, sem custo: `node tecnico/n8n/teste_copiloto.js` (67) e `python tecnico/n8n/teste_copiloto_cadastro.py` (19). Os antigos continuam certos (61 + 32, 48, 70, 7 e os do Codex com saída igual).
- **O SQL novo não foi executado** (não há Postgres no PC): fica para o teste ao vivo na clínica de teste, `tecnico/teste-ab/PROMPT-TESTE-23-11-copiloto-e-fora-do-horario.md`.
