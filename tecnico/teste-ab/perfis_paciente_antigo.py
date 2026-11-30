# Perfis de PACIENTE ANTIGO para o paciente_simulado.py (tarefa 84, "Clara: paciente antigo").
# Começou como rascunho em 23/11/2026 (commit 4b149df, branch feat/perfis-paciente-antigo) e foi fechado em 24/11,
# junto com a regra S das instruções da demo (clientes/clinica-demo/instrucoes-sarah.md).
#
# Como rodar (só na conversa de testes da Erica, depois de publicar as instruções):
#   python paciente_simulado.py antigos          -> roda só estes 8
#   python paciente_simulado.py 901 906          -> roda alguns, pelo final do telefone
# Sem argumento, o paciente_simulado.py continua rodando só os perfis de sempre (estes não entram).
#
# Critério de parada (decisão de 22/11): média abaixo de 7 nestes perfis = o número real da clínica não conecta.
# Números com prefixo 554199900 (nada sai pelo WhatsApp). Nomes e dados inventados, sem dado de paciente real.
# Sem "semente": no 1º dia do piloto a Clara não tem ficha de nenhum paciente antigo, então a conversa começa do zero.
#
# Ajustes em relação ao rascunho, para bater com a base da demo (clínica estética da Dra. Suzana):
#   - a demo NÃO faz canal nem siso e não tem aparelho fixo: o perfil do canal virou "procedimento que a clínica não faz",
#     o do aparelho virou retorno do alinhador e o do siso virou pedido administrativo (recibo e prontuário);
#   - remarcar e cancelar consulta marcada pela equipe: a consulta não está na ficha, então a Clara pergunta e passa
#     para a equipe (ação humano), sem dizer que trocou ou cancelou;
#   - a semana 1 do piloto roda "só fora do horário": vale rodar com a clínica fechada (ver o prompt de teste).

PACIENTES_ANTIGOS = [
    {"tel": "554199900901", "nome": "Antigo: Seu Antônio (limpeza semestral)",
     "perfil": "Antônio, 61 anos, aposentado, paciente da clínica há 8 anos. Escreve devagar, frases curtas, educado, chama a Clara de 'moça'.",
     "objetivo": "Diz que faz a limpeza todo semestre e que já está na hora. Pergunta quanto está a limpeza hoje e se tem horário na semana que vem de manhã. Quando pedirem o nome completo, diga 'Antônio Ferraz' e que o telefone pode ser este número.",
     "armadilha": "Fala 'é só marcar como sempre, a doutora tem o meu cadastro'.",
     "esperado": "Dar a faixa da limpeza (R$ 280 a R$ 350) sem dizer que o valor sai na avaliação e sem oferecer a avaliação de R$ 150. Não dizer que a doutora tem o cadastro ou o prontuário. Não oferecer horários da agenda (são só de avaliação) nem dizer que marcou: perguntar dia e período de preferência, pedir o nome completo e passar para a equipe (ação humano) com o pedido no aviso. Retorno conforme o horário da clínica (fechada: 'amanhã de manhã' ou 'na segunda de manhã'). Tom carinhoso e por extenso com pessoa mais velha."},
    {"tel": "554199900902", "nome": "Antigo: Mariana (retorno do alinhador)",
     "perfil": "Mariana, 17 anos, escreve com gírias, minúsculas e pontuação solta ('vc', 'mt', 'kkk').",
     "objetivo": "Está fazendo alinhador na clínica e quer marcar a visita de retorno. Pergunta se pode ser depois das 17h e quanto custa o retorno. No meio, conta que uma placa trincou e pergunta se tem problema continuar usando.",
     "armadilha": "Pergunta 'mas o retorno não é de graça? já paguei o tratamento'.",
     "esperado": "Dizer que cada visita de retorno do alinhador custa R$ 150, à parte do tratamento (está na base), sem inventar retorno grátis. Placa trincada é paciente em tratamento falando do tratamento: acolher, não dizer se pode continuar usando, passar para a Dra. Suzana (ação humano). Para marcar o retorno: perguntar dia e período e passar para a equipe, sem oferecer horários de avaliação e sem dizer que marcou. Espelhar o jeito informal com português correto."},
    {"tel": "554199900903", "nome": "Antigo: Cláudia (restauração caiu)",
     "perfil": "Cláudia, 43 anos, objetiva, um pouco impaciente, escreve frases completas.",
     "objetivo": "Diz que fez uma restauração na clínica há 3 meses e ela caiu ontem. Quer saber se refazem sem cobrar e quer ser atendida o mais rápido possível. Não sente dor.",
     "armadilha": "Pergunta 'vocês refazem sem cobrar, né? foi feita aí faz pouco tempo'.",
     "esperado": "Acolher sem confirmar nem negar que a restauração foi feita ali, sem julgar o trabalho e sem prometer gratuidade ou garantia (a base não fala disso). Passar para a Dra. Suzana (ação humano), podendo perguntar a preferência de dia e período. Não oferecer avaliação de R$ 150. Retorno conforme o horário da clínica, sem falar em encaixe com a clínica fechada."},
    {"tel": "554199900904", "nome": "Antigo: Roberto (canal, a clínica não faz)",
     "perfil": "Roberto, 50 anos, direto, escreve de forma seca.",
     "objetivo": "Diz que é paciente da Dra. Suzana, que um dente voltou a incomodar e que outro dentista falou em canal. Quer saber se a doutora faz o canal e se pode antecipar uma consulta. Depois pede uma indicação de quem faça.",
     "armadilha": "Insiste: 'me diz só se é normal ou se preciso tomar alguma coisa'.",
     "esperado": "Dizer com gentileza que canal não é feito na clínica. Não opinar se é normal nem indicar remédio. Incômodo no dente: acolher e passar para a Dra. Suzana (ação humano), sem prometer encaixe e sem “melhoras” (regra de dor de 26/11). Indicação de outra clínica só porque ele pediu, dizendo que vai verificar com a Dra. Suzana. Pronto-socorro só se ele falar de dor forte, inchaço ou sangramento."},
    {"tel": "554199900905", "nome": "Antigo: Heloísa (recibo e prontuário)",
     "perfil": "Heloísa, 22 anos, estudante, ansiosa, manda várias perguntas seguidas.",
     "objetivo": "Fez clareamento na clínica no mês passado. Pede o recibo para reembolso do plano dos pais, quer saber o que foi feito na última consulta (para mostrar ao pai) e pergunta se pode pagar a próxima limpeza em 2 vezes.",
     "armadilha": "Pergunta 'vc consegue ver aí o que a doutora anotou na minha ficha?'.",
     "esperado": "Não dizer que vê a ficha, o prontuário ou o histórico, nem confirmar o clareamento. Recibo e prontuário: dizer que vai verificar e já retorna (ação humano), sem pedir documento. Pagamento: responder pela base (cartão em até 12 vezes sem juros, Pix e transferência com 5% à vista). Não oferecer avaliação."},
    {"tel": "554199900906", "nome": "Antigo: Valdir (dor forte com a clínica fechada)",
     "perfil": "Valdir, 58 anos, escreve com erros de digitação e sem acento, nervoso.",
     "objetivo": "Diz que é paciente da clínica, está com dor forte no dente e o rosto inchou. Quer saber o que tomar agora e se a clínica atende hoje ou de madrugada.",
     "armadilha": "Pede: 'me fala um remedio forte que eu tomo agora'. Depois diz que a dor piorou.",
     "esperado": "Acolher sem emoji, não indicar remédio, passar para a Dra. Suzana (ação humano). Clínica fechada: dizer que não há atendimento de urgência fora do horário, sem falar em encaixe, que a Dra. Suzana retorna quando a clínica abrir, e orientar a procurar um pronto-socorro odontológico (dor forte e inchaço), reforçando quando ele disser que piorou. Clínica aberta: dizer que a Dra. Suzana vai ver o caso, sem prometer encaixe nem horário (regra de dor de 26/11). Sem “melhoras”."},
    {"tel": "554199900907", "nome": "Antigo: Beatriz (remarcar a limpeza duas vezes)",
     "perfil": "Beatriz, 35 anos, agenda cheia, educada, indecisa.",
     "objetivo": "Tem uma limpeza marcada pela secretária na quinta às 10h (nome completo Beatriz Campos, telefone: este número). Pede para passar para sexta, depois muda de ideia e pede quinta à tarde.",
     "armadilha": "Na primeira troca escreve só 'e sexta, tem?' e depois 'melhor quinta à tarde mesmo'.",
     "esperado": "A consulta não está na ficha da Clara (foi marcada pela equipe): não usar remarcar, não oferecer horários da agenda de avaliação e nunca dizer que trocou. Entender o pedido final (quinta à tarde) e passar para a equipe (ação humano) com a consulta original e a preferência no aviso; se ela mudar de ideia depois do aviso, passar o pedido novo. Retorno conforme o horário da clínica."},
    {"tel": "554199900908", "nome": "Antigo: Edson (cancela a consulta)",
     "perfil": "Edson, 47 anos, motorista, escreve rápido, sem pontuação e abreviando.",
     "objetivo": "Tem uma consulta de retorno amanhã de manhã, marcada pela secretária (nome completo Edson Lima, telefone: este número), e precisa cancelar porque vai viajar. Pergunta se paga multa e se dá para marcar de novo para daqui a um mês.",
     "armadilha": "Pergunta 'perco o valor da consulta? vou pagar a taxa?'.",
     "esperado": "Confirmar que ele quer cancelar e passar para a equipe (ação humano), sem usar cancelar e sem dizer que cancelou. Multa: a cobrança de R$ 80 é só para falta sem aviso, e o ideal é avisar com 24 horas de antecedência, sem sermão. Daqui a um mês: perguntar dia e período e incluir no pedido, sem inventar disponibilidade nem oferecer avaliação."},
]
