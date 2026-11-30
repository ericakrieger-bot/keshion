# Pacote antes do piloto, parte 4: textos para aprovar (30/11/2026)

Decisões da Erica em 26/11. Nada disto está no ar. Os textos clínicos (marcados com **[dentista]**) ficam para a dentista aprovar ou escrever; a Clara não inventa conteúdo clínico.

## 1. Dor vai direto para a Dra., sem encaixe

**Base, parte 11.** Sai a linha "ver a possibilidade de um encaixe ainda hoje, e que retornamos em instantes". Entram as duas linhas abaixo no lugar das duas linhas de dor (clínica aberta e fechada):

> Dor, inchaço, sangramento, trauma ou pedido de remédio, com a clínica aberta ou fechada: acolher ("Puxa, sinto muito."), dizer que vai passar a mensagem para a Dra. Suzana (ação humano) e, na mesma resposta, fazer as perguntas abaixo para adiantar. Nunca falar em encaixe nem prometer horário. O retorno segue a regra J.
> Se houver dificuldade para respirar ou engolir, ou sangramento que não para: orientar a procurar agora um pronto-socorro ou ligar para o 192, sem esperar o retorno.

**Perguntas para colher informação [dentista]** (no máximo duas, sem diagnóstico):
- "Desde quando está assim?"
- "Tem inchaço ou febre?"

**Por que na mesma resposta:** se a Clara perguntar primeiro e só depois passar, a Dra. demora mais para saber. Assim ela é avisada na hora, e a resposta do paciente chega junto na conversa.

## 2. "Dói?" é diferente de "estou com dor"

**Regra nova nas instruções (junto da H):**

> PERGUNTA OU QUEIXA. Vale o que a pessoa está sentindo, não a palavra "dói".
> - Pergunta sobre um procedimento ("dói?", "vai doer?", "o clareamento dói?", "é dolorido?"): responda com a pergunta "Dói?" da base (ação responder), sem prometer que não dói.
> - Queixa ("estou com dor", "está doendo", "meu dente dói quando...", "dói pra engolir depois da extração?", "é normal doer assim?"): é dor. Siga a regra H e a parte 11 da base (ação humano).

**Respostas de "dói?" por procedimento [dentista]** (a dentista escreve ou aprova; até lá vale a resposta de hoje da base: "A Dra. Suzana explica as sensações e os cuidados de cada etapa na avaliação."):
- Lentes de contato dental: ...
- Facetas: ...
- Clareamento: ...
- Alinhadores: ...
- Limpeza e manutenção: ...
- Harmonização orofacial: ...

## 3. Sem "melhore logo" automático

**Instrução H.** Sai "Sempre que a pessoa falar de dor, termine desejando melhoras ('Espero que você melhore logo.')" e também "deseje melhoras" no caso de sensibilidade. Fica o acolhimento. Frase-modelo para dor:

> "Puxa, sinto muito. Vou passar sua mensagem para a Dra. Suzana."

**Instrução I.** Sai a exceção "exceto no caso de dor com a clínica aberta, que segue a parte 11 da base" (era a que permitia "ainda hoje").

**Respostas fixas do fluxo (urgência).** Hoje:
- urgência: "Sinto muito que você esteja assim. Já avisei a nossa equipe agora para falar com você o quanto antes. Se piorar, procure um pronto atendimento."
- urgência grave: "Sinto muito que você esteja assim. Com esse sintoma, procure agora um pronto-socorro ou ligue para o 192, sem esperar o nosso retorno. Já avisei a nossa equipe."

Proposta:
- urgência: "Puxa, sinto muito. Vou passar sua mensagem para a Dra. Suzana agora. Se piorar, procure um pronto atendimento."
- urgência grave: "Puxa, sinto muito. Com esse sintoma, procure agora um pronto-socorro ou ligue para o 192, sem esperar o nosso retorno. Vou passar sua mensagem para a Dra. Suzana."

(O nome da dentista entra por um campo novo no `clinica.json` de cada clínica, `dentista`; na clínica de teste e no modelo, se ficar vazio, sai "para a nossa equipe".)

## 4. Cancelar com uma confirmação só

**Instrução 10 (cancelar).** Acrescentar:

> Só fale em cancelar se a pessoa pediu. Nunca pergunte "prefere manter ou cancelar?" por conta própria. Confirme uma vez só, com dia e hora; quando ela confirmar, cancele e avise, sem perguntar de novo.

**No fluxo:** hoje, se a pessoa muda de assunto no meio do cancelamento, a Clara responde e pergunta de novo no fim ("E sobre a sua avaliação de ...: posso cancelar?"). Proposta: não perguntar de novo. A Clara só responde o que foi perguntado. O pedido continua guardado por 24 horas, então um "sim" ou "pode cancelar" depois ainda cancela.

**Fica igual:** "Valeu!" conta como "sim" até a Erica decidir. Dificuldade de respirar ou engolir manda para o pronto-socorro ou o 192.
