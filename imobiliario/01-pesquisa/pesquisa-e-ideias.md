# Keshion no mercado imobiliário: pesquisa e ideias (20/12/2026)

Apresentação: https://claude.ai/artifact/TmgAPRWFy7A4TtZxSa7TiS (arquivos dos slides em `deck/`).
Material de estudo. Nada do projeto atual foi alterado.

## Resposta curta

Atendente de IA para lead de venda já está lotado. O espaço está no depois da venda e no dia a dia do aluguel.

1. **Pós-venda no WhatsApp para loteadoras e incorporadoras médias** (boleto, IR, obra, assistência). Maior ticket, menor concorrência.
2. **Atendente da locação** para imobiliárias que administram aluguel (cobrança, chamado, renovação). Receita que dura anos.
3. **Reativação de leads parados, cobrada por visita marcada.** Porta de entrada, a mais rápida de testar.

## Mercado

- Cerca de 580 mil corretores registrados no fim de 2024 (CRECI-SC). Há quem fale em 600 a 700 mil (a confirmar).
- Cerca de 70 mil imobiliárias (ADEMI-RJ).
- 2025: 426,2 mil imóveis novos vendidos (+5,4%) e R$ 292,3 bi em lançamentos, recorde no MCMV (CBIC).
- O crédito da poupança caiu 10% no 1º semestre de 2025 (Abrainc). O estoque leva 13,5 meses para vender (Morada.ai).

## Lotado x pouca concorrência

- **Lotado:** SDR ou atendente de IA para lead de venda (Lais, Kenlo LYA, Imobili IA, Hovera, agências), CRM (Jetimob a partir de R$ 269 por usuário, ChatImobi de R$ 75 a 250), anúncio com IA, decoração virtual e cursos.
- **Pouca concorrência:** pós-venda de incorporadora média (Morada.ai e iAgentic atendem as grandes), atendimento da locação no WhatsApp, reativação cobrada por resultado e síndico profissional.

## Brainstorm em três visões (5 ideias cada)

- **Negócio:** pós-venda de loteadora, atendente da locação, reativação de leads, atendente do síndico, pré-análise para correspondente bancário.
- **Experiência:** cadastro de imóvel por áudio, obra acompanhada pelo WhatsApp, chamado com foto, resumo da conversa para o corretor, confirmação automática de visitas.
- **Técnica:** integração com Sienge e Superlógica, feed XML dos portais, copiloto (já existe), painel de resultado no app, laudo de vistoria a partir de fotos.

## Ranking (nota de 1 a 5 em dor, rapidez para testar, diferencial, reaproveitamento e ticket)

| Ideia | Total |
|---|---|
| Pós-venda de loteadora | 22 |
| Atendente da locação | 20 |
| Reativar leads parados | 20 |
| Atendente do síndico | 16 |
| Correspondente bancário | 16 |

As premissas a testar são dor, preço e ciclo de venda. Os preços sugeridos estão "a confirmar": pós-venda com R$ 5 a 10 mil de implantação mais R$ 1,5 a 4 mil por mês, locação a R$ 3 a 8 por contrato por mês, reativação a R$ 50 a 150 por visita.

## Inventário do que a Keshion já tem (41 peças)

Feito em 20/12/2026, só lendo: pasta keshion, PRD e red team de 06/12 e a apresentação "onde estamos". Resultado: 14 servem como estão, 21 servem com ajuste e 6 não servem.

| Peça | Situação | O que muda |
|---|---|---|
| Servidor próprio, n8n, Postgres e backup | Serve | Nada |
| Motor de conversa (fila, resposta única, áudio, foto) | Serve | Nada |
| Copiloto e "só fora do horário" | Serve | Nada (estão desligados no servidor) |
| Gerador de fluxos e banco por cliente | Ajuste | Campos de imóvel, contrato e corretor |
| Avisos à equipe e pausa quando humano assume | Ajuste | Gatilhos novos |
| Agenda Google sem marcar em cima | Ajuste | Avaliação vira visita |
| Confirmação e lembretes | Ajuste | Lembrete de visita, vencimento de parcela |
| Regra do paciente antigo | Ajuste | Cliente da base, começo da reativação |
| Testes (22 perfis, juíza, média 7) | Ajuste | Perfis novos |
| Instruções da Clara, base e regras de dor | Não serve | Refazer |
| App Next.js e Supabase com isolamento por cliente | Serve | Nada |
| Aba Conversas | Serve | Nada |
| Aba Reativar | Serve | É a aposta 3 |
| Protótipo v7 e visual | Serve | Nada |
| Aba Agenda do dia | Ajuste | Visitas ou chamados |
| Aba Pacientes | Ajuste | Clientes e Imóveis |
| Aba Orçamentos e lembretes 3/10/17/30 | Ajuste | Propostas ou parcelas |
| Painel de reais recuperados | Ajuste | Visitas, parcelas pagas, chamados |
| Whapi (não oficial) | Ajuste | API oficial antes de volume |
| Jev em sombra | Ajuste | Perguntas novas, contrato de privacidade |
| Piloto com parceiro, em etapas | Serve | Nada |
| Diagnóstico grátis, implantação e mensalidade por resultado | Serve | Nada |
| Estrutura e cronograma do piloto | Ajuste | Metas novas |
| Questionário e cadastro em 12 passos | Ajuste | Perguntas novas |
| Mensagens de abordagem | Ajuste | Reescrever |
| Termo de parceria | Ajuste | Sem saúde; com renda, documentos e CRECI |
| Planos, preço e oferta de fundador | Ajuste | Valores sobem |
| PRD, red team e pré-mortem | Ajuste | Suposições novas |
| Material do piloto e PDFs 01 a 05 | Não serve | Só o formato |
| Cliente ideal, jornada e análise competitiva | Não serve | Refazer |
| Rede de dentistas e pilotos em conversa | Não serve | Rede nova |
| Logo, kit, cores e frase de marca | Serve | Nada |
| Nome "Assistente Inteligente" | Serve | Nada |
| Domínio, e-mail e assinatura | Serve | Nada |
| Agentes PM e especialistas, daily e executor | Serve | Atualizar contexto |
| Notion, Central do Sérgio e Drive | Serve | Nada |
| Site | Ajuste | Texto novo |
| Política e aviso de privacidade | Ajuste | Sem saúde |
| Painel de marketing e calendário | Ajuste | Pautas novas |
| Plano estratégico e startup canvas | Não serve | Refazer |
| Demo da Dra. Suzana e nome "Clara" | Não serve | Imobiliária fictícia |

**Perde:** rede de dentistas e pilotos, base odontológica testada, material e site de clínica, demo pronta, foco.
**Ganha:** ticket maior, sem dado de saúde, pouca concorrência no pós-venda e na locação, o que ficou pela metade serve igual, aprendizado de publicar e testar.
**Caminho do meio (a decidir):** manter a demo da clínica e criar uma imobiliária fictícia ao lado, em banco separado, e decidir depois das 10 conversas.

## Riscos

- **WhatsApp:** desde 15/01/2026 a IA de uso geral é proibida; atendimento, venda e agendamento continuam permitidos.
- **CRECI:** só o corretor pode intermediar.
- **LGPD:** a base de contatos precisa de permissão.
- **Grandes concorrentes:** podem copiar a ideia.

## Plano de 14 dias

1. Dias 1 e 2: decisões e lista de 20 contatos.
2. Dias 3 a 7: 10 conversas.
3. Dias 8 e 9: escolher o nicho.
4. Dias 10 a 12: demo com dados fictícios.
5. Dias 13 e 14: propor 2 pilotos parceiros.

## Perguntas para Erica e Sérgio

- O que acontece com as clínicas?
- Quem do setor vocês conhecem?
- Por qual região começar?
- Alguém tem CRECI?
- Preferem ticket alto ou venda rápida?
- Qual é o orçamento até o primeiro cliente pagante?
- Topam cobrar por resultado?
- A marca muda?

## Fontes

- https://www.creci-sc.gov.br/p/noticias/qualificados-conectados-e-estrategicos-o-novo-perfil-dos-corretores-de-imoveis-brasileiros/2785/
- https://ademi.org.br/brasil-e-o-segundo-pais-com-maior-numero-de-corretores-de-imoveis-no
- https://cbic.org.br/mercado-imobiliario-fechou-quarto-trimestre-de-2025-com-recordes-em-lancamentos-e-vendas/
- https://www.abrainc.org.br/dados-de-mercado/indicadores-publicacoes/2025/setembro/2trimestre-2025
- https://morada.ai/ · https://lais.ai/ · https://chatimobi.com/
- https://iagentic.com.br/blog/integracao-sienge-mega-erp-construtoras-whatsapp-agentes-ia
- https://oneanalytic.com.br/blog/ia-para-imobiliaria
- https://agilize.app/blog/chatbot-e-agente-de-ia-no-whatsapp-o-que-a-meta-permite-e-proibe-em-2026
