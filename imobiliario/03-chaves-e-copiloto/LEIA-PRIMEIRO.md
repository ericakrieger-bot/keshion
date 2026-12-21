# Central de chaves e copiloto do corretor

Ideia trazida da branch `keshion-mercado-imobiliario` em 21/12/2026. Ainda em fase de ideia: nada construído.

## O pedido

Uma rede de imobiliárias de Curitiba quer automatizar duas coisas:

1. **Central de chaves e visitas.** Hoje o corretor da imobiliária Z precisa ligar para a imobiliária X (que tem a chave) para saber se há visitas marcadas e quando a chave volta. Isso demora e o lead esfria. Objetivo: o corretor ver na hora com quem está a chave, os horários livres e reservar a visita. São milhares de imóveis.
2. **Copiloto na ligação.** Durante a conversa com o cliente ("não quero esse, a rua é movimentada"), o sistema mostra na hora outras opções na mesma região, com o que o cliente pediu (por exemplo, rua mais calma). Pode ser por escuta da ligação ou com o corretor digitando.

## Ideia inicial (a confirmar)

- Fase 1: central de chaves. Imóveis entram pelos arquivos XML que as imobiliárias já geram para os portais. A secretária registra a saída e a volta da chave em 1 clique (ou QR code no chaveiro). O corretor reserva o horário e a imobiliária dona confirma pelo WhatsApp.
- Fase 2: copiloto, primeiro com o corretor digitando, depois com escuta (exige aviso ao cliente, LGPD). "Rua calma" calculada pelo tipo de rua no mapa.

## Perguntas em aberto

1. Quem é o cliente (a rede ou uma imobiliária)? Quantas imobiliárias e imóveis? A rede já tem sistema ou portal compartilhado?
2. Quais sistemas as imobiliárias usam (Vista, Jetimob, Kenlo, Imoview)? Já exportam XML para portais?
3. Como a chave é controlada hoje?
4. O corretor de fora reserva direto ou a imobiliária dona aprova? O proprietário precisa ser avisado?
5. A "call" é telefone, WhatsApp, vídeo ou presencial?
6. Que outros pedidos dos clientes não estão no cadastro (sol da manhã, perto de escola)?
7. Produto novo da Keshion ou projeto separado? Prazo e orçamento do primeiro teste?

## Como isso se encaixa com o pós-venda (pasta 02)

- É outra fase: aqui é antes da venda, e quem usa é o corretor. No pós-venda, quem usa é o inquilino, o proprietário ou o comprador.
- Aproveita do que a Keshion já tem: avisos e confirmação pelo WhatsApp, agenda, lembretes e a base do app com login por cliente.
- É novo: juntar os imóveis de várias imobiliárias, controlar a chave e a busca do copiloto.
- Maior risco: a central só funciona se as imobiliárias registrarem a saída e a volta da chave.

## Teste barato antes de construir (sugestão)

Duas ou três imobiliárias da rede, uns 50 imóveis, uma semana. Contar quantas ligações por chave acontecem, quanto tempo até a resposta e quantas visitas se perdem. Sem esse número, não dá para saber se vale construir.
