// Teste local (sem servidor, sem WhatsApp, sem custo) dos lembretes de consulta (30/11/2026, parte 5 do Pacote antes do piloto).
// Plano: PLANO-LEMBRETES.md. Roda o código dos nós gerados com dados inventados e horários fixos.
// Uso (dentro de tecnico/n8n):  python gerar_fluxos.py clinica-demo   e depois   node teste_lembretes.js [clinica-demo | clinica-teste]
const fs = require('fs');
const slug = process.argv[2] || 'clinica-demo';
const pasta = __dirname + '/gerados/' + slug + '/';
const lem = JSON.parse(fs.readFileSync(pasta + 'lembretes.json', 'utf8'));
const at = JSON.parse(fs.readFileSync(pasta + 'atendimento.json', 'utf8'));
const cli = JSON.parse(fs.readFileSync(__dirname + '/../../clientes/' + slug + '/clinica.json', 'utf8'));
const nosL = Object.fromEntries(lem.nodes.map(n => [n.name, n]));
const nosA = Object.fromEntries(at.nodes.map(n => [n.name, n]));
const ASS = at.name.split(' · ')[0];
function rodar(nos, nome, entrada, refs) {
  const $ = n => ({ first: () => ({ json: refs[n] || {} }), all: () => [{ json: refs[n] || {} }], item: { json: refs[n] || {} } });
  const ent = Array.isArray(entrada) ? entrada : [entrada];
  return new Function('$input', '$', nos[nome].parameters.jsCode)({ first: () => ({ json: ent[0] }), all: () => ent.map(j => ({ json: j })) }, $);
}
const T = [];
const t = (desc, ok, info) => T.push({ desc, ok: !!ok, info });
const tenta = (desc, fn) => { try { fn(); } catch (e) { t(desc, false, 'erro: ' + e.message); } };

// ---------- 1. Hora de mandar? ----------
const CFG = { ligado: 'sim', prefixo: '554199900', local: 'Rua Desembargador Motta, 2000, sala 1404, Batel, Curitiba/PR', aprovador: '554199900991' };
const hora = (iso, extra) => rodar(nosL, 'Hora de mandar?', { ...CFG, ...(extra || {}), agora_teste: iso }, {})[0].json.rodar;
tenta('hora', () => {
  t('quinta às 10h: roda', hora('2026-12-03T10:00:00-03:00') === true);
  t('madrugada (quinta às 3h): não roda', hora('2026-12-03T03:00:00-03:00') === false);
  t('20h em ponto: não roda (só até 19h59)', hora('2026-12-03T20:00:00-03:00') === false);
  t('7h59: não roda', hora('2026-12-03T07:59:00-03:00') === false);
  t('domingo às 10h: não roda', hora('2026-12-06T10:00:00-03:00') === false);
  t('feriado (25/12) às 10h: não roda', hora('2026-12-25T10:00:00-03:00') === false);
  const sab = hora('2026-12-05T10:00:00-03:00');
  t('sábado às 10h: roda só se a clínica abre no sábado', sab === !!cli.horario_atendimento['6']);
  t('lembretes desligados no banco (nao): não roda', hora('2026-12-03T10:00:00-03:00', { ligado: 'nao' }) === false);
});

// ---------- 2. Ler os eventos ----------
const evGoogle = (id, ini, desc, extra) => ({ id, status: 'confirmed', summary: 'Avaliação: Lentes', start: { dateTime: ini }, description: desc,
  created: '2026-11-01T10:00:00-03:00', ...(extra || {}) });
const DESC_CLARA = (nome, tel) => 'Marcado pela ' + ASS + ' pelo WhatsApp. Paciente: ' + nome + '. Telefone de contato: ' + tel + '. WhatsApp: ' + tel;
let lidos;
tenta('eventos', () => {
  lidos = rodar(nosL, 'Ler os eventos', { items: [
    evGoogle('e1', '2026-12-03T14:00:00-03:00', DESC_CLARA('Ana Souza', '554199900101')),
    evGoogle('e2', '2026-12-03T15:00:00-03:00', 'Limpeza. WhatsApp: (41) 99900-2020'),
    evGoogle('e3', '2026-12-03T16:00:00-03:00', 'Sem telefone na descrição'),
    { id: 'e4', status: 'confirmed', start: { date: '2026-12-03' }, description: 'WhatsApp: 554199900404' },
    evGoogle('e5', '2026-12-03T17:00:00-03:00', 'WhatsApp: 554199900505', { status: 'cancelled' }),
    evGoogle('e6', '2026-12-03T18:00:00-03:00', '<b>WhatsApp:</b> 5541999006060', { summary: '✔ Canal' }),
  ] }, { 'Hora de mandar?': { agora_teste: null } })[0].json;
  const ids = lidos.eventos.map(e => e.id).join(',');
  t('só eventos com hora e "WhatsApp:" na descrição (e1, e2, e6)', ids === 'e1,e2,e6', ids);
  t('número sem 55 ganha o 55', lidos.eventos[1].telefone === '5541999002020', lidos.eventos[1].telefone);
  t('nome vem de "Paciente:" da descrição', lidos.eventos[0].nome === 'Ana Souza');
  t('título com ✔ conta como confirmado', lidos.eventos[2].confirmado_titulo === true && lidos.eventos[0].confirmado_titulo === false);
});

// ---------- 3. Escolher lembretes ----------
const ev = (id, ini, extra) => ({ id, telefone: '554199900101', inicio: ini, nome: 'Ana Souza', summary: 'Avaliação: Lentes',
  criado: '2026-11-01T10:00:00-03:00', confirmado_titulo: false, ...(extra || {}) });
function escolher(agora, eventos, enviados, extra) {
  const saida = rodar(nosL, 'Escolher lembretes', { enviados: enviados || [], nomes: {}, pausados: [], ...(extra || {}) },
    { 'Hora de mandar?': CFG, 'Ler os eventos': { eventos, agora_teste: agora } }).map(x => x.json);
  const lote = (saida.find(x => x.tipo_item === 'lote') || { lote: [] }).lote;
  return { lote, marcar: saida.filter(x => x.tipo_item === 'marcar'), tipos: lote.map(l => l.tipo).join(',') };
}
const env = (tipo, ini, status, extra) => ({ evento: 'e1', telefone: '554199900101', inicio: ini, tipo, status: status || 'enviado', ...(extra || {}) });
const QUI14 = '2026-12-03T14:00:00-03:00';
const DENT = cli.dentista ? (/^dr\.?\s/i.test(cli.dentista) ? 'com o ' : 'com a ') + cli.dentista : '';
tenta('escolher', () => {
  // 30/11/2026: lembrete de 48 h retirado (decisão da Erica). A véspera é o lembrete que pede confirmação.
  let r = escolher('2026-12-01T14:00:00-03:00', [ev('e1', QUI14)]);
  t('48 h antes: nada sai (lembrete de 48 h retirado)', r.tipos === '', r.tipos);
  r = escolher('2026-12-01T20:00:00-03:00', [ev('e1', QUI14, { criado: '2026-12-01T19:50:00-03:00' })]);
  t('evento novo, dois dias antes: nada sai', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)]);
  t('véspera sem lembrete anterior: sai e pede confirmação', r.tipos === 'vespera' && /Você confirma\?$/.test(r.lote[0].texto), r.tipos);
  t('número de teste marcado como teste', r.lote[0] && r.lote[0].teste === true);
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14, { telefone: '5541988887777' })]);
  t('número real não é teste', r.lote[0] && r.lote[0].teste === false);
  r = escolher('2026-12-01T13:30:00-03:00', [ev('e1', QUI14)]);
  t('48 h e 30 min antes: ainda não sai', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T18:30:00-03:00', [ev('e1', QUI14)], [env('vespera', QUI14)]);
  t('sem envio repetido: a véspera já saiu', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T09:00:00-03:00', [ev('e1', QUI14)]);
  t('manhã da véspera: ainda nada', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T17:30:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14)]);
  t('véspera antes das 18h: ainda não', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14)]);
  t('véspera às 18h: sai', r.tipos === 'vespera', r.tipos);
  t('texto da véspera sem resposta', r.lote[0] && r.lote[0].texto === 'Oi, Ana! Amanhã, às 14h, é a sua consulta' + (DENT ? ' ' + DENT : '') + '. Você confirma?', r.lote[0] && r.lote[0].texto);
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14, 'confirmado')]);
  t('véspera de quem já confirmou: texto sem pergunta', r.lote[0] && r.lote[0].texto === 'Oi, Ana! Só lembrando: amanhã, às 14h, te esperamos aqui.', r.lote[0] && r.lote[0].texto);
  t('confirmou pelo WhatsApp: marca ✔ na agenda', r.marcar.length === 1 && r.marcar[0].evento === 'e1');
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14, { confirmado_titulo: true })], [env('48h', QUI14, 'confirmado')]);
  t('título já com ✔: não marca de novo', r.marcar.length === 0);
  r = escolher('2026-12-03T03:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14)]);
  t('madrugada: nada sai', r.tipos === '', r.tipos);
  r = escolher('2026-12-03T09:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14)]);
  t('dia da consulta de manhã: a véspera perdida não sai mais ("amanhã" estaria errado)', r.tipos === '', r.tipos);
  r = escolher('2026-12-03T12:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14), env('vespera', QUI14)]);
  t('2 h antes, sem resposta: lembrete de 2 h e aviso para a equipe', r.tipos === '2h,sem_resposta', r.tipos);
  t('texto do 2 h com o endereço', r.lote[0] && r.lote[0].texto === 'Oi, Ana! Daqui a pouco, às 14h, te esperamos na ' + CFG.local + '.', r.lote[0] && r.lote[0].texto);
  const av = r.lote[1] || {};
  t('aviso vai para a equipe (aprovador) e diz quem não confirmou', av.para === CFG.aprovador && /Consulta sem confirmação/.test(av.texto) && /Ana Souza/.test(av.texto) && /Quinta, 03\/12, às 14h/.test(av.texto), av.texto);
  r = escolher('2026-12-03T12:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14, 'confirmado'), env('vespera', QUI14, 'confirmado')]);
  t('confirmou: 2 h sai, sem aviso para a equipe', r.tipos === '2h', r.tipos);
  r = escolher('2026-12-03T12:30:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14), env('vespera', QUI14), env('2h', QUI14), env('sem_resposta', QUI14, 'aviso')]);
  t('aviso para a equipe sai uma vez só', r.tipos === '', r.tipos);
  r = escolher('2026-12-03T12:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14, 'nao_vai')]);
  t('disse que não vai: nenhum lembrete a mais', r.tipos === '', r.tipos);
  r = escolher('2026-12-03T12:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14)], { pausados: ['554199900101'] });
  t('paciente com a Dra. no celular (pausado): nada sai', r.tipos === '', r.tipos);
  // Consulta às 8h: as 2 h antes (6h) caem fora do horário: sem o 2 h; o aviso à equipe fica para as 19h30 da véspera.
  const QUI8 = '2026-12-03T08:00:00-03:00';
  r = escolher('2026-12-03T07:00:00-03:00', [ev('e1', QUI8)], [env('vespera', QUI8)]);
  t('consulta às 8h: nada às 7h', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T19:00:00-03:00', [ev('e1', QUI8)], [env('vespera', QUI8)]);
  t('consulta às 8h: às 19h da véspera ainda sem aviso', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T19:30:00-03:00', [ev('e1', QUI8)], [env('vespera', QUI8)]);
  t('consulta às 8h: aviso à equipe às 19h30 da véspera, sem lembrete de 2 h', r.tipos === 'sem_resposta', r.tipos);
  // Consulta de segunda: véspera no sábado às 12h (se a clínica abre no sábado) ou na sexta às 18h.
  const SEG10 = '2026-12-07T10:00:00-03:00';
  const sabado = !!cli.horario_atendimento['6'];
  r = escolher(sabado ? '2026-12-05T12:00:00-03:00' : '2026-12-04T18:00:00-03:00', [ev('e1', SEG10)], [env('48h', SEG10)]);
  t('consulta de segunda: véspera ' + (sabado ? 'no sábado às 12h' : 'na sexta às 18h'), r.tipos === 'vespera', r.tipos);
  t('texto da véspera de segunda diz "Na segunda"', r.lote[0] && /^Oi, Ana! Na segunda, às 10h,/.test(r.lote[0].texto), r.lote[0] && r.lote[0].texto);
  r = escolher(sabado ? '2026-12-05T11:30:00-03:00' : '2026-12-04T17:30:00-03:00', [ev('e1', SEG10)], [env('48h', SEG10)]);
  t('consulta de segunda: meia hora antes da véspera, nada', r.tipos === '', r.tipos);
  // Consulta de segunda às 12h com sábado aberto: o 48 h cairia junto com a véspera de sábado; sai só a véspera.
  if (sabado) {
    r = escolher('2026-12-05T12:00:00-03:00', [ev('e1', '2026-12-07T12:00:00-03:00')]);
    t('segunda às 12h: no sábado às 12h sai só a véspera (sem o 48 h junto)', r.tipos === 'vespera', r.tipos);
  }
  // Feriado: consulta na segunda 28/12; sexta 25/12 é feriado.
  const SEG28 = '2026-12-28T10:00:00-03:00';
  r = escolher(sabado ? '2026-12-26T12:00:00-03:00' : '2026-12-24T18:00:00-03:00', [ev('e1', SEG28)]);
  t('feriado no meio: véspera ' + (sabado ? 'no sábado 26/12' : 'na quinta 24/12') + ' (pula o 25/12)', r.tipos === 'vespera', r.tipos);
  // Remarcou (o início mudou): os lembretes do horário antigo não contam.
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)], [env('48h', '2026-12-01T14:00:00-03:00'), env('vespera', '2026-12-01T14:00:00-03:00')]);
  t('remarcado: a véspera do horário novo sai', r.tipos === 'vespera', r.tipos);
  // Sem nome: "Oi!".
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14, { nome: '' })]);
  t('sem nome: começa com "Oi!"', r.lote[0] && /^Oi! Amanhã/.test(r.lote[0].texto), r.lote[0] && r.lote[0].texto);
  // No máximo 40 por rodada.
  const muitos = Array.from({ length: 50 }, (_, i) => ev('m' + i, QUI14, { telefone: '5541999001' + String(i).padStart(2, '0') }));
  r = escolher('2026-12-02T18:00:00-03:00', muitos);
  t('no máximo 40 por rodada', r.lote.length === 40, r.lote.length);
});

// ---------- 4. Montar os envios ----------
tenta('envios', () => {
  const s = rodar(nosL, 'Montar os envios dos lembretes', [
    { evento: 'e1', telefone: '554199900101', tipo: '48h', texto: 'Oi, Ana!', para: '', teste: true },
    { evento: 'e1', telefone: '554199900101', tipo: 'sem_resposta', texto: '*Consulta sem confirmação*', para: '554199900991', teste: true },
  ], {}).map(x => x.json);
  t('lembrete vai para o paciente, com digitando', s[0].phone === '554199900101' && !s[0].sem_digitar);
  t('aviso vai para a equipe, com ref do paciente (lote de teste)', s[1].phone === '554199900991' && s[1].ref === '554199900101' && s[1].sem_digitar === true);
  const marcar = nosL['Marcar confirmado na agenda'].parameters;
  // 30/11 (Codex): o título novo vem pronto do "Escolher lembretes" (põe o ✔ ou tira o ✔ velho).
  const rM = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14, 'confirmado')]);
  t('marcar confirmado: PATCH com "✔ " no título', marcar.method === 'PATCH' && /novo_summary/.test(marcar.jsonBody)
    && rM.marcar[0] && rM.marcar[0].novo_summary === '✔ ' + rM.marcar[0].summary, rM.marcar[0]);
  const reg = nosL['Registrar os lembretes (sem repetir)'].parameters.query;
  t('registro sem repetir (ON CONFLICT DO NOTHING) e só o que entrou sai', /ON CONFLICT \(evento, tipo, inicio\) DO NOTHING/.test(reg) && /FROM novos/.test(reg));
  t('lote de teste separado do lote real', !!nosL['Número de teste?'] && (lem.connections['Número de teste?'].main || []).length === 2);
});

// ---------- 5. Resposta do paciente ao lembrete (atendimento) ----------
const H = 3600000;
const INI = new Date(Date.now() + 30 * H).toISOString();
const qd = (() => {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: cli.fuso, hour: '2-digit', minute: '2-digit', weekday: 'short', hourCycle: 'h23' })
    .formatToParts(new Date(INI)).map(x => [x.type, x.value]));
  const dow = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday);
  return (dow === 0 || dow === 6 ? 'no ' : 'na ') + ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'][dow] + ', às ' + Number(p.hour) + 'h' + (p.minute !== '00' ? p.minute : '');
})();
const FICHA = { telefone: '554199900101', aprovador: '554199900991', nome_paciente: 'Ana', ultimo_id: 'x1',
  conversa: ASS + ': Oi, Ana! Amanhã, às 14h, é a sua consulta. Você confirma?', lembrete_evento: 'ev9', lembrete_em: new Date(Date.now() - H).toISOString(),
  lembrete: { evento: 'ev9', telefone: '554199900101', inicio: INI, tipo: 'vespera', status: 'enviado' } };
const IA = (acao, m1, extra) => ({ ok: true, acao, mensagem1: m1, mensagem2: '', mensagem3: '', motivo: '', ...(extra || {}) });
const decidir = (pend, ia, ficha, copiloto) => rodar(nosA, 'Decidir a ação', ia,
  { 'Ler ficha e instruções (só a última responde)': { ...FICHA, pendente: pend, ...(ficha || {}) }, 'Montar o pedido para a IA': { agenda_ok: true, copiloto: !!copiloto } })[0].json;
tenta('respostas', () => {
  let d = decidir('Confirmo', IA('responder', 'Perfeito, te esperamos!'));
  t('"Confirmo": resposta fixa e grava confirmado', d.lembrete_op === 'confirmado' && d.rota === 'responder' && d.mensagem1 === 'Confirmado! Te esperamos ' + qd + '.', d.mensagem1);
  d = decidir('👍', IA('responder', 'Ótimo!'));
  t('"👍" conta como confirmação', d.lembrete_op === 'confirmado');
  d = decidir('vou sim, obrigada', IA('responder', 'Que bom!'));
  t('"vou sim, obrigada" confirma', d.lembrete_op === 'confirmado');
  d = decidir('sim, confirmo! qual o endereço?', IA('responder', 'Confirmado! O endereço é Rua X.'));
  t('"sim, confirmo! qual o endereço?": grava e a IA responde a pergunta', d.lembrete_op === 'confirmado' && d.mensagem1 === 'Confirmado! O endereço é Rua X.');
  d = decidir('qual o endereço mesmo?', IA('responder', 'É na Rua X.'));
  t('dúvida: a IA responde e o lembrete segue esperando', d.lembrete_op === '' && d.mensagem1 === 'É na Rua X.');
  d = decidir('não vou conseguir ir, surgiu um imprevisto', IA('responder', 'Que pena!'));
  t('consulta da equipe, "não vou": avisa a equipe com a frase aprovada', d.lembrete_op === 'nao_vai' && d.rota === 'humano'
    && d.mensagem1 === 'Tudo bem, vou avisar a nossa equipe para liberar o horário. Quer que a gente remarque?' && /não vai/.test(d.motivo), d.motivo);
  d = decidir('quero remarcar', IA('remarcar', 'Claro!'));
  t('consulta da equipe, "quero remarcar": nunca vai para a agenda, passa para a equipe', d.lembrete_op === 'remarcar' && d.rota === 'humano' && /Qual dia e período/.test(d.mensagem1), d.rota + ' / ' + d.mensagem1);
  d = decidir('quero remarcar', IA('responder', 'Claro! Qual dia e período ficam melhores para você?'));
  t('consulta da equipe, remarcar com pergunta da IA (regra S): mantém a pergunta e avisa a equipe', d.rota === 'humano' && d.mensagem1 === 'Claro! Qual dia e período ficam melhores para você?');
  const minha = { avaliacao_evento: 'ev9', avaliacao_texto: '03/12 às 14:00', avaliacao_inicio: INI };
  d = decidir('não vou poder ir', IA('responder', 'Que pena!'), minha);
  // 30/11 (Codex, problema 4): o lembrete não é gravado como "não vai" enquanto o cancelamento espera a confirmação
  // (se ela decidir manter, os lembretes continuam; se cancelar, o evento sai da agenda).
  t('avaliação da assistente, "não vou": segue o cancelar de hoje (uma confirmação), sem fechar o lembrete', d.lembrete_op === '' && d.rota === 'responder'
    && /quer cancelar a sua avaliação/.test(d.mensagem1) && d.cancel_op === 'definir', d.lembrete_op + ' / ' + d.mensagem1);
  d = decidir('Confirmo', IA('responder', 'Ok'), minha);
  t('avaliação da assistente, "Confirmo": confirmado', d.lembrete_op === 'confirmado' && d.rota === 'responder');
  d = decidir('Confirmo', IA('responder', 'Ok'), { lembrete_em: new Date(Date.now() - 25 * H).toISOString() });
  t('lembrete de mais de 24 h: não conta como resposta', d.lembrete_op === '');
  d = decidir('Confirmo', IA('responder', 'Ok'), { lembrete: { ...FICHA.lembrete, status: 'confirmado' } });
  t('lembrete já respondido: não grava de novo', d.lembrete_op === '');
  d = decidir('Confirmo', IA('responder', 'Ok'), {}, true);
  t('modo copiloto: segue o copiloto normal', d.lembrete_op === '');
  d = decidir('não vou, estou com muita dor e o rosto inchado', IA('responder', 'Que pena'));
  t('urgência vence: frase fixa de dor', d.rota === 'humano' && /^Puxa, sinto muito/.test(d.mensagem1), d.mensagem1);
  const lado = (at.connections['Decidir a ação'].main[0] || []).map(c => c.node);
  t('caminho lateral grava a resposta (Respondeu ao lembrete?)', lado.includes('Respondeu ao lembrete?') && !!nosA['Lembrete: gravar a resposta']);
  t('gravar a resposta não para o fluxo se der erro', nosA['Lembrete: gravar a resposta'].onError === 'continueRegularOutput');
  t('ficha lê o lembrete esperando', /AS lembrete\b/.test(nosA['Ler ficha e instruções (só a última responde)'].parameters.query));
});

// ---------- 6. Pedido para a IA ----------
tenta('pedido', () => {
  const ped = rodar(nosA, 'Montar o pedido para a IA', { calendars: {} }, {
    'Ler ficha e instruções (só a última responde)': { ...FICHA, pendente: 'qual o endereço?', instrucoes: '', base: '', modelo: 'x' },
    'Guardar na fila (ignora repetida)': { tipo: 'texto' }, 'Decidir caminho': { modo: 'sim' } })[0].json.pedido.messages[0].content;
  t('a IA sabe do lembrete esperando resposta', /LEMBRETE DE CONSULTA ESPERANDO RESPOSTA/.test(ped) && /marcada pela equipe/.test(ped));
  t('cancelar esperando: a IA não pergunta de novo (decisão de 26/11)', !/no fim, pergunte de novo/.test(nosA['Montar o pedido para a IA'].parameters.jsCode));
});

// ---------- 7. Codex 30/11: casos da revisão (L01 a L09, problema 6) ----------
tenta('codex respostas', () => {
  const comPix = { conversa: FICHA.conversa + '\nPaciente: Vocês aceitam pagamento?\n' + ASS + ': Você prefere Pix?' };
  let d = decidir('sim, prefiro Pix', IA('responder', 'Pode ser Pix, sim.'), comPix);
  t('Codex L01 "sim, prefiro Pix" (depois de outra pergunta) não confirma a consulta', d.lembrete_op === '' && d.mensagem1 === 'Pode ser Pix, sim.', d.lembrete_op + ' / ' + d.mensagem1);
  d = decidir('confirmo', IA('responder', 'Ok'), comPix);
  t('Codex L01 controle: "confirmo" claro depois de outro assunto ainda confirma', d.lembrete_op === 'confirmado', d.lembrete_op);
  d = decidir('sim', IA('responder', 'Ótimo, Pix então.'), comPix);
  t('Codex L01 "sim" solto depois de outra pergunta não confirma', d.lembrete_op === '', d.lembrete_op);
  d = decidir('não vou conseguir ir hoje à praia', IA('responder', 'Que pena!'));
  t('Codex L02 "não vou conseguir ir hoje à praia" não vira "não vai" e a assistente pergunta', d.lembrete_op === '' && d.rota === 'responder'
    && /consegue vir à sua consulta/.test(d.mensagem1 + ' ' + d.mensagem2), d.lembrete_op + ' / ' + d.mensagem1 + ' / ' + d.mensagem2);
  d = decidir('não vou conseguir ir hoje à praia', IA('responder', 'Que pena! E a consulta, você consegue vir?'));
  t('Codex L02 se a IA já perguntou, a pergunta dela fica (sem pergunta dobrada)', d.mensagem1 === 'Que pena! E a consulta, você consegue vir?' && !d.mensagem2, d.mensagem2);
  const minha = { avaliacao_evento: 'ev9', avaliacao_texto: '03/12 às 14:00', avaliacao_inicio: INI };
  d = decidir('Não quero cancelar, confirmo minha consulta', IA('responder', 'Combinado!'), minha);
  t('Codex L03 "Não quero cancelar, confirmo" confirma (não vira desistência nem cancelar)', d.lembrete_op === 'confirmado' && d.rota === 'responder' && d.cancel_op !== 'definir', d.lembrete_op + ' / ' + d.rota + ' / ' + d.cancel_op);
  d = decidir('não vou desmarcar, pode deixar', IA('responder', 'Combinado!'));
  t('Codex L03 "não vou desmarcar" não é "não vai"', d.lembrete_op !== 'nao_vai', d.lembrete_op);
  d = decidir('sim, a clínica aceita Pix?', IA('responder', 'Aceitamos Pix.'));
  t('Codex L04 "sim, a clínica aceita Pix?" não confirma', d.lembrete_op === '' && d.mensagem1 === 'Aceitamos Pix.', d.lembrete_op);
  d = decidir('sim, confirmo! qual o endereço?', IA('responder', 'Confirmado! O endereço é Rua X.'));
  t('Codex L04 controle: "sim, confirmo! qual o endereço?" confirma', d.lembrete_op === 'confirmado');
  const outraHora = new Date(new Date(INI).getTime() + 2 * H).toISOString();
  d = decidir('confirmo', IA('responder', 'Ok'), { avaliacao_evento: 'ev9', avaliacao_texto: '03/12 às 16:00', avaliacao_inicio: outraHora });
  t('Codex L05 avaliação mudou de horário depois do lembrete: "confirmo" não confirma o horário velho', d.lembrete_op === '' && !/Confirmado! Te esperamos/.test(d.mensagem1), d.lembrete_op + ' / ' + d.mensagem1);
  d = decidir('Confirmo', IA('responder', 'Ok'));
  t('Codex: a resposta leva evento e início do lembrete (grava só esse horário)', d.lembrete_evento === 'ev9' && d.lembrete_inicio === INI, d.lembrete_inicio);
  const sqlG = nosA['Lembrete: gravar a resposta'].parameters;
  t('Codex: gravar a resposta filtra por evento + início', /inicio = nullif\(\$5::text, ''\)::timestamptz/.test(sqlG.query) && /lembrete_inicio/.test(sqlG.options.queryReplacement));
  t('02/12 (item 12): gravar a resposta só vale se a mensagem ainda é a última (ultimo_id)', /ultimo_id = \$6::text/.test(sqlG.query)
    && /first\(\)\.json\.ultimo_id \]/.test(sqlG.options.queryReplacement));
  // Reabrir: disse que não ia (consulta da equipe) e depois confirma com clareza.
  const reab = { lembrete: { ...FICHA.lembrete, status: 'nao_vai' } };
  d = decidir('ok', IA('responder', 'Certo.'), reab);
  t('Codex reabrir: "ok" depois de "não vou" não muda nada', d.lembrete_op === '', d.lembrete_op);
  d = decidir('na verdade vou sim, confirmo a consulta', IA('responder', 'Certo.'), reab);
  t('Codex reabrir: "confirmo a consulta" depois de "não vou" confirma e avisa a equipe', d.lembrete_op === 'confirmado' && d.rota === 'humano'
    && /^Confirmado! Te esperamos/.test(d.mensagem1) && /agora confirmou/.test(d.motivo), d.rota + ' / ' + d.motivo);
  t('Codex reabrir: "não vai" e "remarcar" mantêm a ficha apontando o lembrete', /WHEN \$3::text IN \('nao_vai', 'remarcar'\) THEN lembrete_evento/.test(sqlG.query));
});
tenta('codex agenda', () => {
  // L07: a equipe mudou o evento para 04/12; o título ainda tem o ✔ da confirmação do horário antigo.
  const SEX14 = '2026-12-04T14:00:00-03:00';
  let r = escolher('2026-12-03T18:00:00-03:00', [ev('e1', SEX14, { confirmado_titulo: true, summary: '✔ Consulta' })], [env('vespera', QUI14, 'confirmado')]);
  t('Codex L07 horário novo com ✔ velho: sai a véspera do horário novo, pedindo confirmação', r.tipos === 'vespera' && /Você confirma\?$/.test(r.lote[0].texto), r.tipos);
  t('Codex L07 o ✔ velho sai do título', r.marcar.length === 1 && r.marcar[0].novo_summary === 'Consulta', r.marcar);
  r = escolher('2026-12-02T14:00:00-03:00', [ev('e1', SEX14, { confirmado_titulo: true, summary: '✔ Consulta' })], []);
  t('Codex L07 controle: ✔ posto pela equipe (sem lembrete antigo) vale como confirmado', r.tipos === '' && r.marcar.length === 0, r.tipos);
  const saida = rodar(nosL, 'Escolher lembretes', { enviados: [env('48h', QUI14, 'enviado'), env('48h', SEX14, 'pendente')], nomes: {}, pausados: [] },
    { 'Hora de mandar?': CFG, 'Ler os eventos': { eventos: [ev('e1', SEX14)], agora_teste: '2026-12-02T14:00:00-03:00' } }).map(x => x.json);
  const obs = saida.find(x => x.tipo_item === 'obsoleto');
  t('Codex problema 4: lembrete do horário antigo esperando resposta fica "obsoleto"', !!obs && obs.obsoletos.length === 1 && obs.obsoletos[0].inicio === QUI14, obs);
  t('Codex problema 4: nó que fecha os lembretes do horário antigo, ligado à 3ª saída', /status = 'obsoleto'/.test(nosL['Fechar lembretes do horário antigo'].parameters.query)
    && ((lem.connections['Enviar ou marcar?'].main[2] || []).map(c => c.node)).includes('Fechar lembretes do horário antigo'));
  // Problema 6: lembrete que não chegou (falha, pausado, pendente) não conta para o aviso "não respondeu".
  r = escolher('2026-12-03T12:00:00-03:00', [ev('e1', QUI14)], [env('48h', QUI14, 'falha'), env('vespera', QUI14, 'pausado')]);
  t('Codex problema 6: lembretes que não chegaram não geram aviso "não respondeu" (e não saem de novo)', r.tipos === '2h', r.tipos);
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)]);
  t('Codex problema 6: lembrete novo sai como "pendente"', r.lote[0] && r.lote[0].status === 'pendente', r.lote[0] && r.lote[0].status);
});
tenta('codex eventos', () => {
  const ler = items => rodar(nosL, 'Ler os eventos', { items }, { 'Hora de mandar?': {} })[0].json.eventos;
  const base = { id: 'x', status: 'confirmed', start: { dateTime: QUI14 } };
  let e = ler([{ ...base, description: 'WhatsApp: 554199900211\n2026' }]);
  t('Codex L09 número com "2026" na linha de baixo: aceito e certo', e.length === 1 && e[0].telefone === '554199900211', e);
  e = ler([{ ...base, description: 'WhatsApp: (41) 99900-2110' }]);
  t('Codex L09 número sem 55: ganha o 55', e.length === 1 && e[0].telefone === '5541999002110', e);
  // 02/12 (decisão da Erica): número internacional vale quando vem com "+" e o código do país.
  e = ler([{ ...base, description: 'WhatsApp: +1 415 555 0100' }]);
  t('02/12 número internacional com +código do país: aceito', e.length === 1 && e[0].telefone === '14155550100', e);
  e = ler([{ ...base, description: 'WhatsApp: +39 347 123 4567' }]);
  t('02/12 número da Itália (+39): aceito', e.length === 1 && e[0].telefone === '393471234567', e);
  e = ler([{ ...base, description: 'WhatsApp: 0039 347 123 4567' }]);
  t('02/12 "00" no começo vale como "+"', e.length === 1 && e[0].telefone === '393471234567', e);
  e = ler([{ ...base, description: 'WhatsApp: +55 41 99900-2110' }]);
  t('02/12 "+55" segue a regra do Brasil', e.length === 1 && e[0].telefone === '5541999002110', e);
  e = ler([{ ...base, description: 'WhatsApp: 347 123 4567 890' }]);
  t('02/12 número sem código do país que não é do Brasil: recusado', e.length === 0, e);
  e = ler([{ ...base, description: 'WhatsApp: 554199900211. Mãe: WhatsApp: 554199900212' }]);
  t('02/12 (item 7) dois números diferentes: sem lembrete (ambíguo)', e.length === 0, e);
  e = ler([{ ...base, description: 'WhatsApp: 554199900211. Lembrete para WhatsApp: (41) 99900-211' }]);
  t('02/12 (item 7) o mesmo número escrito duas vezes: aceito', e.length === 1 && e[0].telefone === '554199900211', e);
  e = ler([{ ...base, description: 'WhatsApp: 554199900211. Outro: WhatsApp: 12345' }]);
  t('02/12 (item 7) um número que não dá para entender: sem lembrete', e.length === 0, e);
});
tenta('02/12 agenda de 5 dias, várias páginas e recusa de lembretes', () => {
  // Item 10: duas páginas do Google (o n8n entrega uma página por item) são lidas juntas.
  const pags = [{ items: [evGoogle('p1', QUI14, 'WhatsApp: 554199900301')], nextPageToken: 'abc' },
                { items: [evGoogle('p2', QUI14, 'WhatsApp: 554199900302')] }];
  const e = rodar(nosL, 'Ler os eventos', pags, { 'Hora de mandar?': {} })[0].json.eventos;
  t('02/12 (item 10) duas páginas da agenda: lê os eventos das duas', e.map(x => x.id).join(',') === 'p1,p2', e.map(x => x.id));
  const ag = nosL['Ler a agenda (5 dias)'];
  t('02/12 (item 10) busca de 120 h (5 dias) com todas as páginas (pageToken)', !!ag && /120 \* 3600000/.test(ag.parameters.url)
    && ag.parameters.options.pagination.pagination.parameters.parameters[0].name === 'pageToken'
    && /nextPageToken/.test(ag.parameters.options.pagination.pagination.completeExpression), ag && ag.parameters.url);
  t('02/12 (item 10) as conexões usam o nó novo', (lem.connections['Rodar agora?'].main[0] || []).some(c => c.node === 'Ler a agenda (5 dias)')
    && !!lem.connections['Ler a agenda (5 dias)']);
  // L08: clínica sem sábado, consulta segunda 23/11, sexta 20/11 feriado: a véspera é quinta 19/11 às 18h (88 h antes).
  const quinta = new Date('2026-11-19T18:00:00-03:00').getTime(), seg = new Date('2026-11-23T10:00:00-03:00').getTime();
  t('02/12 (Codex L08) a busca de 120 h enxerga a consulta na hora da véspera de quinta', seg - quinta <= 120 * 3600000, (seg - quinta) / 3600000);
  // Item 7: quem pediu para não receber mais lembretes não recebe.
  let r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)], [], { parados: ['554199900101'] });
  t('02/12 (item 7) pediu para parar os lembretes: nada sai', r.tipos === '', r.tipos);
  r = escolher('2026-12-02T18:00:00-03:00', [ev('e1', QUI14)], [], { parados: ['554199900999'] });
  t('02/12 (item 7) controle: outro número parou, este recebe', r.tipos === 'vespera', r.tipos);
  t('02/12 (item 7) a leitura dos enviados traz quem parou', /tipo = 'parar'/.test(nosL['Ler lembretes já enviados'].parameters.query));
});
tenta('02/12 (item 7.3) modo teste: ✔ só em evento de número de teste', () => {
  const comCfg = (cfgExtra, tel) => rodar(nosL, 'Escolher lembretes', { enviados: [env('vespera', QUI14, 'confirmado', { telefone: tel })], nomes: {}, pausados: [] },
    { 'Hora de mandar?': { ...CFG, ...cfgExtra }, 'Ler os eventos': { eventos: [ev('e1', QUI14, { telefone: tel })], agora_teste: '2026-12-02T18:00:00-03:00' } })
    .map(x => x.json).filter(x => x.tipo_item === 'marcar');
  t('02/12 modo teste + número de paciente real: não mexe no título', comCfg({ modo_teste: true }, '5541988887777').length === 0);
  t('02/12 modo teste + número de teste: marca o ✔', comCfg({ modo_teste: true }, '554199900101').length === 1);
  t('02/12 fora do modo teste: número real ganha o ✔', comCfg({ modo_teste: false }, '5541988887777').length === 1);
  t('02/12 a leitura da config traz o modo_teste', /chave = 'modo_teste'/.test(nosL['Ler a config dos lembretes'] ? nosL['Ler a config dos lembretes'].parameters.query : JSON.stringify(lem.nodes.filter(n => /config/i.test(n.name)).map(n => n.parameters.query))));
});
tenta('02/12 recusa de lembretes (atendimento)', () => {
  const textoParar = 'Tudo bem, não mando mais lembretes. Se precisar, é só chamar aqui.';
  for (const frase of ['não quero mais receber lembretes', 'pode parar de mandar lembrete', 'por favor, sem lembretes', 'não precisa mandar lembrete', 'pare com os lembretes']) {
    const d = decidir(frase, IA('responder', 'Ok!'));
    t('02/12 "' + frase + '": resposta fixa e grava "parar"', d.lembrete_op === 'parar' && d.rota === 'responder' && d.mensagem1 === textoParar, [d.lembrete_op, d.rota, d.mensagem1]);
  }
  let d = decidir('não quero mais lembretes', IA('responder', 'Ok!'), { lembrete_evento: null, lembrete: null, conversa: '' });
  t('02/12 recusa sem lembrete esperando resposta também grava', d.lembrete_op === 'parar' && d.mensagem1 === textoParar, d.lembrete_op);
  d = decidir('não quero mais lembretes', IA('responder', 'Ok!'), {}, true);
  t('02/12 recusa no copiloto grava na hora (não espera a aprovação)', d.lembrete_op === 'parar' && !d.lembrete_copiloto, [d.lembrete_op, d.lembrete_copiloto]);
  d = decidir('obrigada pelo lembrete, confirmo', IA('responder', 'Ok!'));
  t('02/12 controle: "obrigada pelo lembrete, confirmo" confirma (não para)', d.lembrete_op === 'confirmado', d.lembrete_op);
  d = decidir('não vou conseguir ir', IA('responder', 'Ok!'));
  t('02/12 controle: "não vou conseguir ir" não para os lembretes', d.lembrete_op === 'nao_vai', d.lembrete_op);
  const q = nosA['Lembrete: gravar a resposta'].parameters.query;
  t('02/12 SQL grava a recusa uma vez só por telefone', /'parar:' \|\| \$1::text/.test(q) && /ON CONFLICT \(evento, tipo, inicio\) DO NOTHING/.test(q));
});
tenta('codex envio', () => {
  const env2 = JSON.parse(fs.readFileSync(pasta + 'envio.json', 'utf8'));
  const nE = Object.fromEntries(env2.nodes.map(n => [n.name, n]));
  const dest = (a, o) => (((env2.connections[a] || {}).main || [])[o] || []).map(c => c.node);
  t('Codex problema 6: envio de teste e envio aceito marcam "enviado"', dest('Guardar saída de teste', 0).includes('Lembrete: marcar enviado')
    && dest('Enviar pelo WhatsApp (digitando)', 0).includes('Lembrete: marcar enviado'));
  t('Codex problema 6: falha do WhatsApp marca "falha"', dest('Avisar a Keshion da falha', 0).includes('Lembrete: marcar falha'));
  t('Codex problema 6: paciente pausada marca "pausado"', dest('Paciente pausada?', 0).includes('Lembrete: marcar pausado'));
  t('Codex problema 6: marcar não para o envio (erro segue)', ['Lembrete: marcar enviado', 'Lembrete: marcar falha', 'Lembrete: marcar pausado'].every(n => nE[n].onError === 'continueRegularOutput'));
  const q = nE['Lembrete: marcar enviado'].parameters.query;
  t('Codex problema 6: a fala entra na conversa só quando o lembrete foi enviado', /FROM l WHERE status = 'enviado'/.test(q) && /status = 'pendente'/.test(q));
  t('Codex problema 6: registrar grava "pendente" e não mexe na conversa', /'pendente' FROM x/.test(nosL['Registrar os lembretes (sem repetir)'].parameters.query)
    && !/INSERT INTO pacientes/.test(nosL['Registrar os lembretes (sem repetir)'].parameters.query));
  const m = rodar(nosL, 'Montar os envios dos lembretes', [{ evento: 'e1', telefone: '554199900101', inicio: QUI14, tipo: '48h', texto: 'Oi', para: '', teste: true }], {}).map(x => x.json);
  t('Codex problema 6: cada envio leva a chave do lembrete', m[0].lem_evento === 'e1' && m[0].lem_tipo === '48h' && m[0].lem_inicio === QUI14, m[0]);
});

let ok = 0;
for (const x of T) { console.log((x.ok ? 'OK   ' : 'FALHA') + '  ' + x.desc + (x.ok || x.info === undefined ? '' : '  -> ' + JSON.stringify(x.info))); if (x.ok) ok++; }
console.log('\n' + ok + ' de ' + T.length + ' testes dos lembretes certos (' + slug + ')');
process.exit(ok === T.length ? 0 : 1);
