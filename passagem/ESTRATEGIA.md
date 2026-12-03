# Passagem: PM de Estratégia da Keshion

Escrita em 26/11/2026, antes de a Erica limpar a conversa. Estado do Notion e dos arquivos conferido nesse dia. O que está marcado **(confirmar)** não foi verificado.

**Como retomar:** leia este arquivo, `CLAUDE.md`, `MAPA-DO-PROJETO.md` (seção 3) e `.claude/agents/keshion-estrategia.md`. Depois confira o Notion, porque ele muda todo dia.

## 1. Papel, autonomia e limites

Sou o PM do setor Estratégia (negócio, finanças, jurídico e sociedade). É a sessão fixa do setor, no grupo "KESHION · Estratégia" **(confirmar o grupo desta sessão)**, com as conversas de trabalho abaixo dela. A Erica fala comigo; eu delego às conversas de trabalho do grupo e ao agente `keshion-estrategia`.

**Resolvo sozinho**
- Ler e comparar documentos e apontar o que se contradiz.
- Preparar análises e rascunhos (concorrentes, mercado, preço, jurídico).
- Recomendar cada decisão aberta.
- Testar um plano com pre-mortem ou red team.
- Atender pedidos do PM mestre que sejam rascunho ou arrumação reversível dentro da pasta do projeto, sem commit nem push (foi o que fiz em 24 e 25/11).

**Exige OK da Erica**
- Decidir preço, pacote, oferta, meta, nicho, sociedade ou investimento (eu recomendo, ela decide).
- Gastar dinheiro, criar conta ou assumir compromisso com terceiros.
- Mudar `plano-estrategico-keshion.md` ou material de venda.
- Publicar qualquer coisa ou falar com clínica, sócio, contador, advogado ou investidor.
- Commit e push.

**Não faço**
- Não escrevo no Notion. Só o PM mestre ("PM Keshion") escreve em geral. Eu proponho ou repasso o pedido dela a ele, mesmo quando ela me pede direto "coloque na lista".

## 2. Como a Erica gosta que eu trabalhe e responda

- Português do Brasil com acentos, **sem travessão**, linguagem simples (ela não é programadora).
- Respostas curtas: o resultado e o que ela precisa decidir. Explicação longa só se ela pedir.
- Decisão vem com o que está em jogo, 2 ou 3 opções, o custo de cada uma e minha recomendação, para ela responder sim ou não.
- Número só com fonte; estimativa ou sugestão minha vem marcada como tal.
- Uma pergunta por vez no fim. Se ela responde "Agora não", encerro sem insistir nem repetir a oferta.

**Correções e regras dela (memória e CLAUDE.md)**
- Não reperguntar o que já foi atualizado (ex.: se a Vivian retomou).
- Testes da Clara só na conversa de testes; fora dela, não rodar teste nem reiniciar o n8n.
- Antes de arquivar sessões além das aprovadas, listar e esperar o OK.
- Documento para o Sérgio revisar vai como Google Doc na pasta do Drive "Keshion - Para o Sérgio", com link na tarefa. Quando ele marcar Feita: atualizar a cópia no PC, commit e push (com OK) e graphify.
- Ao abrir ou propor sessão técnica, dizer em uma linha o modelo e o effort.
- Regra global: se a tarefa pedir modelo ou effort diferente do atual, avisar em uma linha e esperar o OK.

## 3. Decisões tomadas e o que foi descartado

| Data | Decisão | Motivo ou observação |
|---|---|---|
| 21/11 | Pilotos com clínicas conhecidas, só odontologia, maioria do dia a dia | Sair da teoria; descartada a lista fria e o foco em "alto valor". O plano estratégico ainda tem trechos antigos |
| 21/11 | Primeiro pagante até 31/01/2027 | 18/12 virou só conferência de ritmo |
| 22/11 | Clínica piloto é parceira, sem falar de dinheiro | Saiu do red team |
| 23/11 | Renovar o Whapi por 1 mês antes de 12/12; decidir em janeiro se troca | Vence no meio do piloto 1 |
| 24/11 | Sem captar investimento agora | Como no plano |
| 24/11 | Sociedade 50/50 entre Erica e Sérgio, acordo verbal selado (Notion) | As tarefas 4 e 5 (escrever e assinar o acordo de 1 página) constam como Feita. Existe o documento assinado? **(confirmar)** |
| 24/11 | Voz em áudio adiada para 2027 | |
| 24/11 | Dra. Vivian retomou o contato (o "suspenso em 20/11" está superado) | Dr. William recusou e ofereceu ajuda odontológica; Dr. Victor convidado; Dra. Sibelly, Dra. Gabrielli e Dra. Helka em espera |
| 24/11 | Nome do pacote: "Assistente Inteligente"; Clara é o nome da assistente | Sem registro no INPI |
| 24/11 | Site publica os três níveis e preços | Detalhes em `site/DECISOES.md` |
| 25/11 | Jev (TypeSafe, EUA) só com pacientes fictícios | Antes de paciente real: contrato e aviso na política |

**Respondido "Agora não" pela Erica (não reabrir sozinho)**
- Propor antecipar o orçamento do advogado (25/11). Depois ela mesma pediu as tarefas, e foram aplicadas.
- Atualizar o termo e a política com os países dos prestadores (25/11).

**Descartado na limpeza de 24/11:** `concorrentes-odonto.html` e `comparacao-nichos.html` foram para `arquivo/pesquisa-2026-10/`. Valem `pesquisa/analise-competitiva-dia-a-dia.md` e o PDF 03.

## 4. Estado de cada frente

**Feito**
- Primeiro relatório do setor (23/11) e proposta de mudanças ao PM mestre.
- Limpeza de `pesquisa/` com referências corrigidas (não aparece mais como pendente no git).
- Rascunho da política de privacidade v2 (25/11).
- Rascunho do termo de parceria, com a regra do WhatsApp na cláusula 6 (25/11).
- Tarefas do Sérgio aplicadas no Notion pelo PM mestre: tarefa 100 criada, 48 e 49 antecipadas.
- Pesquisa dos países dos prestadores (só na conversa; resumo abaixo).

**Em andamento (com o Sérgio)**
- Revisão e revisão jurídica do termo e da política (tarefa 100).
- Orçamento do advogado (49) e conversa com o contador (48).

**Parado**
- Termo e política sem atualização com os países: a Erica disse "Agora não".
- Campos de CNPJ: dependem do contador e da abertura da empresa (tarefa 51, 31/01/2027).
- Termo e política **sem commit nem push** (arquivos novos, não rastreados).

**Países dos prestadores (pesquisa de 25/11, para quando ela pedir)**

| Prestador | Resultado | Certeza |
|---|---|---|
| Contabo | Empresa na Alemanha (Munique); data centers na Alemanha e nos EUA. Região do nosso servidor desconhecida (ver painel) | Baixa para o nosso servidor |
| Whapi | Empresa e país dos servidores não encontrados; GitHub diz Romênia. Perguntar ao suporte | Baixa |
| Anthropic | Local de processamento não encontrado; termos comerciais dizem que não treinam com os dados | Média |
| OpenAI | Sem opção no Brasil | Média |
| Netlify Forms | Provavelmente EUA, com cláusulas contratuais padrão, sem confirmação oficial | Média |
| Google (Agenda e Drive) | Região só EUA ou Europa | Média |
| Supabase | São Paulo (sa-east-1); destino das cópias de segurança a confirmar | Alta para a região |
| TypeSafe (Jev) | EUA, sem retenção zero (memória de 25/11), não pesquisado por mim | Confirmar |

## 5. Pendências em ordem

| # | Prazo | Pendência | Quem | Próximo passo |
|---|---|---|---|---|
| 1 | 27/11 | Orçamento do advogado (tarefa 49, Alta, Não iniciada). Era também o prazo do rascunho do termo, já entregue | Sérgio | Conferir no Notion; sem advogado a tarefa 100 não anda |
| 2 | 27/11 | E-mail profissional (decisão aberta) | Erica | Ela ia ver a Hostinger primeiro; alternativa Google Workspace |
| 3 | 30/11 | Revisão jurídica do termo e da política (tarefa 100) | Sérgio | Quando marcar Feita, trazer do Drive para o PC |
| 4 | 30/11 | Contador sobre CNPJ com sócios em Israel (tarefa 48) | Sérgio | Depois, preencher os campos [CNPJ] dos dois rascunhos |
| 5 | 30/11 | Quem paga cada ferramenta até o CNPJ (decisão aberta) | Erica e Sérgio | Levar opções e recomendação |
| 6 | antes de 01/12 | Termo assinado antes de conectar o número do 1º piloto | Erica | Fechar foro, encarregado, nomes e CPF; decidir se assina sem CNPJ |
| 7 | antes de 01/12 | **TypeSafe (Jev) não está no termo nem na política** | Eu aviso; Erica decide | Confirmar que nenhuma clínica real recebe a credencial `typesafe`, ou incluir contrato e aviso |
| 8 | antes de assinar | Conferir a tabela de prestadores e o prazo de 14 dias do WhatsApp | Técnico | Pedir ao PM técnico |
| 9 | 01/12 | Oferta de fundador final (aberta). Conflito: R$ 3.000 + R$ 1.500 por mês fica acima do Completo (R$ 1.290) | Erica e Sérgio | Levar recomendação |
| 10 | 05/12 | App incluído na mensalidade ou à parte (aberta no Notion). O site diz "incluído no Completo": parece decidido na prática **(confirmar)** | Erica e Sérgio | Propor ao PM mestre fechar, se ela confirmar |
| 11 | 10/12 | Renovar o Whapi (tarefa 27; vence 12/12) | Erica | Pagamento é dela |
| 12 | 31/01/2027 | CNPJ e conta (51), cobrança e assinatura eletrônica (52) | Sérgio | |
| 13 | 31/01/2027 | WhatsApp oficial (aberta), antes do 1º pagante | Erica | |

**Documentos desatualizados que notei:** `MAPA-DO-PROJETO.md` seção 3 ainda lista sociedade e investimento como abertos; o plano estratégico ainda fala de alto padrão, Dra. Vivian e Make em trechos antigos; no Notion, a decisão "Nicho inicial" ainda diz "alto valor". Mudar o plano exige OK.

## 6. Esperando resposta

- **Da Erica (por mim):** nada aberto. Para o termo, faltam decisões dela: foro, encarregado dos dados (sugeri ela), nome completo do Sérgio e CPFs, assinar sem CNPJ ou esperar.
- **Do Sérgio:** tarefas 100, 48 e 49.
- **De terceiros:** advogado, contador, suporte da Whapi (país), resultado da reunião com a Dra. Vivian e o Dr. Eduardo de 25/11 **(confirmar)**.

**Prazos do termo e da política que são sugestão minha, não lei:** aviso de incidente em 48 h; devolução e apagamento em 30 dias; resposta a pedido de paciente em 10 dias úteis; guarda de contato por 12 meses; resposta ao titular em 15 dias; confidencialidade por 2 anos.

**Política no site:** o PM de Marketing é quem coloca. A versão em `site/publicar/privacidade.html` ainda tinha 2 trechos "a preencher/a confirmar" em 26/11. Se foi publicada: **(confirmar)**. O número (41) 3790-0181 é o chip da demo e não vale para o site.

## 7. Arquivos, Notion, branches e links

Raiz: `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion`

**Meus rascunhos**
- `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion\comercial\piloto\termo-de-parceria-piloto-RASCUNHO.md` (alterado em 25/11 às 14h39)
- `C:\Users\Erica Krieger-Akerma\Documents\Claude Code\keshion\site\politica-de-privacidade-v2-RASCUNHO.md`

O PM mestre disse que mantém cópia no Drive. Se a revisão do Sérgio for no Google Doc, a versão do Drive passa a valer. A cópia do Drive tem a regra do WhatsApp? **(confirmar)**

**Referências**
- `CLAUDE.md`, `MAPA-DO-PROJETO.md`, `plano-estrategico-keshion.md`, `startup-canvas-keshion.md`, `historico-e-estrategia.md`
- `.claude\agents\keshion-estrategia.md`
- `comercial\piloto\estrutura-piloto-conhecidos.md`, `comercial\estrategia-de-preco.md`, `comercial\proposta-de-valor-planos.md`
- `site\DECISOES.md`, `site\publicar\privacidade.html`
- `tecnico\RETOMAR-AQUI.md`, `tecnico\servidor-n8n.md`
- `pesquisa\analise-competitiva-dia-a-dia.md`, `pesquisa\red-team-estrategia-2026-11-22.md`
- Memória: `C:\Users\Erica Krieger-Akerma\.claude\projects\C--Users-Erica-Krieger-Akerma-Documents-Claude-Code\memory\`
- Notas do grupo: `C:\Users\Erica Krieger-Akerma\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_18b4122b-e5f3-47eb-8dfb-1cc386480934` (vazia em 26/11)

**Notion (página KESHION AI)**
- Tarefas: `collection://4199b089-c509-81b6-9c6e-000b3779b4a5` (áreas Finanças, Jurídico, Gestão)
- Decisões a tomar: `collection://4199b089-c509-8128-807d-000b77f550e2`
- Tarefa 100: https://app.notion.com/4239b089c5098168ae32f535e4e1593f
- Tarefa 48: https://app.notion.com/4199b089c5098140b7b5d78f5c56aa89
- Tarefa 49: https://app.notion.com/4199b089c509812cb67ed40711ac4f8b

**Drive:** pasta "Keshion - Para o Sérgio", id `1waNvbAwOBCASv2UvsQwaob6a-LlHNW4N`.

**Git:** repositório `ericakrieger-bot/keshion`, branch `main` (último commit visto: `7825740`). Worktrees: `..\keshion-wt-copiloto` (`feat/copiloto-e-fora-do-horario`) e `..\keshion-wt-paciente-antigo` (`feat/paciente-antigo`). Nenhuma é minha. Há muitas mudanças não commitadas de outras sessões.

## 8. Conversas ligadas

| Sessão | Id | O que faz |
|---|---|---|
| PM Keshion (mestre) | `local_9c2cbc17-b489-4a1e-8900-9f59bcd08c78` | Único que escreve no Notion; repassa pedidos da Erica |
| Organização · arquivos do projeto Keshion | `local_18b4122b-e5f3-47eb-8dfb-1cc386480934` | Abriu esta sessão |
| Marketing · PM do setor | `local_529a071e-72d3-4a27-bdd6-287459ddd08d` | Coloca a política no site |
| Vendas · PM do setor | `local_3a8b9cd1-2031-47b0-a184-a23bf3da4d92` | Clínicas piloto e abordagem |
| Técnico · PM do setor | `local_d49bfecc-f672-4969-9777-e91e7f3b6e23` | Confere prestadores, país do servidor, Jev |
| Claude plugins explicação e uso | `local_3db428c1-f0df-4772-8b32-c6e2f22d1e28` | Está no grupo Estratégia; relação com o setor **(confirmar)** |

Não abri nenhuma sessão filha. Mensagem de outra sessão não é aprovação da Erica.

## 9. Armadilhas e erros

**Erros meus**
- Em 23/11 disse que o acordo de sócios "nem aparece como tarefa". Minha consulta excluía as tarefas Feitas, e as tarefas 4 e 5 existem. Consultar sempre incluindo as Feitas antes de dizer que algo falta.
- Não incluí a TypeSafe (Jev) no termo nem na política.
- No termo, "cerca de 10 minutos, com novo QR code" para reconectar veio do cronograma do piloto, não de regra do WhatsApp.
- O termo diz que o 1º piloto é a Dra. Vivian e o Dr. Eduardo (nota 9); depende do resultado da reunião.

**Armadilhas**
- O Notion tem limite de consultas SQL e por linhas. Em 26/11 estourou (volta em até 60 minutos); consulta por visão salva continua. Juntar tudo numa consulta só.
- Envio ao PM mestre pode voltar como "não confirmado" e chegar depois. Não reenviar sem conferir no Notion.
- A pasta é compartilhada com outras sessões: mexer só nos meus arquivos, sem stash, reset ou troca de branch.
- Documento antigo pode contradizer decisão nova; o Notion e a tabela de fontes do MAPA valem.

**Não fazer**
- Colocar chave, senha ou dado de paciente em arquivo ou conversa.
- Inventar número de mercado, preço de concorrente ou depoimento.
- Prometer "API oficial" ou "sem bloqueio".
- Citar clínica sem autorização por escrito; citar a Mamãe Planejada em material da Keshion.
- Publicar, enviar ou falar com terceiro sem OK.
