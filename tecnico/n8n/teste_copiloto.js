// Teste local (sem servidor, sem WhatsApp, sem custo) do modo "só fora do horário" e do copiloto (22/11).
// Roda o código JavaScript dos nós gerados com dados de exemplo e um relógio fixo. O SQL não é executado aqui.
// Uso (dentro de tecnico/n8n):  python gerar_fluxos.py clinica-demo   e depois   node teste_copiloto.js [clinica-demo]
const fs = require('fs');
const slug = process.argv[2] || 'clinica-demo';
const fluxo = JSON.parse(fs.readFileSync(__dirname + '/gerados/' + slug + '/atendimento.json', 'utf8'));
const envio = JSON.parse(fs.readFileSync(__dirname + '/gerados/' + slug + '/envio.json', 'utf8'));
const nos = Object.fromEntries(fluxo.nodes.concat(envio.nodes).map(n => [n.name, n]));
const ASS = fluxo.name.split(' · ')[0];
const DataReal = Date;
function relogio(iso) {   // fixa "agora" (horário UTC; Curitiba = UTC-3)
  const fixo = new DataReal(iso).getTime();
  global.Date = class extends DataReal { constructor(...a) { super(...(a.length ? a : [fixo])); } static now() { return fixo; } };
}
function rodar(nome, entrada, refs, itens) {
  const $ = n => ({ first: () => ({ json: refs[n] || {} }), last: () => ({ json: refs[n] || {} }), item: { json: refs[n] || {} },
    all: () => (Array.isArray(refs[n]) ? refs[n] : [refs[n] || {}]).map(j => ({ json: j })) });
  const inp = { first: () => ({ json: entrada }), all: () => (itens || [entrada]).map(j => ({ json: j })) };
  return new Function('$input', '$', nos[nome].parameters.jsCode)(inp, $).map(x => x.json);
}
const T = [];
const t = (desc, ok, info) => T.push({ desc, ok: !!ok, info });
const tenta = (desc, fn) => { try { fn(); } catch (e) { t(desc, false, 'erro: ' + e.message); } };

// ---------- 1. Decidir caminho (modos por horário) ----------
const APROV = '554199900991', PAC = '554199900990';
const msg = (tel, texto) => ({ rota: 'paciente', telefone: tel, nome: 'Ana', id: 'id1', midia: 'texto', texto, resumo: texto });
const caminho = (agora, ficha, m) => { relogio(agora); try { return rodar('Decidir caminho', ficha, { 'Normalizar mensagem': m || msg(PAC, 'oi') })[0]; } finally { global.Date = DataReal; } };
const ABERTA = '2026-11-24T13:00:00Z';     // terça 10h em Curitiba
const FECHADA = '2026-11-24T23:30:00Z';    // terça 20h30
const SABADO_TARDE = '2026-11-28T17:00:00Z'; // sábado 14h (sábado só até 12h)
const FERIADO = '2026-12-25T14:00:00Z';    // Natal, sexta 11h
const cfg = (no, fora, extra) => ({ cfg_no_horario: no, cfg_fora_do_horario: fora, cfg_aprovador: APROV, numeros_keshion: '', pausado: false, ...extra });
const casos1 = [
  ['sem as chaves (demo hoje): responde sozinha aberta', ABERTA, { cfg_aprovador: APROV }, null, 'texto', 'sim'],
  ['sem as chaves: responde sozinha fechada', FECHADA, { cfg_aprovador: APROV }, null, 'texto', 'sim'],
  ['semana 1 (nao/sim): clínica aberta fica quieta', ABERTA, cfg('nao', 'sim'), null, 'quieto', 'nao'],
  ['semana 1: clínica fechada responde', FECHADA, cfg('nao', 'sim'), null, 'texto', 'sim'],
  ['semana 1: sábado à tarde conta como fechada', SABADO_TARDE, cfg('nao', 'sim'), null, 'texto', 'sim'],
  ['semana 1: feriado conta como fechada', FERIADO, cfg('nao', 'sim'), null, 'texto', 'sim'],
  ['semana 1: 08h00 em ponto já é aberta', '2026-11-24T11:00:00Z', cfg('nao', 'sim'), null, 'quieto', 'nao'],
  ['semana 1: 19h00 em ponto já é fechada', '2026-11-24T22:00:00Z', cfg('nao', 'sim'), null, 'texto', 'sim'],
  ['semana 2 (copiloto/sim): aberta vai para o copiloto', ABERTA, cfg('copiloto', 'sim'), null, 'texto', 'copiloto'],
  ['semana 2: fechada responde sozinha', FECHADA, cfg('copiloto', 'sim'), null, 'texto', 'sim'],
  ['copiloto ligado: mensagem do aprovador é aprovação', ABERTA, cfg('copiloto', 'sim'), msg(APROV, 'ok'), 'aprovacao', 'copiloto'],
  ['copiloto ligado: aprovador vale também com a clínica fechada', FECHADA, cfg('copiloto', 'sim'), msg(APROV, 'ok'), 'aprovacao', 'sim'],
  ['copiloto desligado: aprovador continua como paciente', ABERTA, cfg('sim', 'sim'), msg(APROV, 'oi'), 'texto', 'sim'],
  ['pausada (equipe assumiu) vence o modo quieto', ABERTA, cfg('nao', 'sim', { pausado: true }), null, 'pausado', 'nao'],
  ['valor inválido no banco vale como sim', ABERTA, cfg('talvez', 'sim'), null, 'texto', 'sim'],
  ['#reiniciar da Keshion continua valendo', ABERTA, cfg('nao', 'sim', { numeros_keshion: PAC }), msg(PAC, '#reiniciar'), 'reiniciar', 'nao'],
  ['áudio no modo sim segue para transcrever', FECHADA, cfg('nao', 'sim'), { ...msg(PAC, ''), midia: 'audio' }, 'audio', 'sim'],
  ['áudio no modo nao também fica quieto', ABERTA, cfg('nao', 'sim'), { ...msg(PAC, ''), midia: 'audio' }, 'quieto', 'nao'],
];
for (const [desc, agora, ficha, m, esperado, modo] of casos1) tenta('1 ' + desc, () => {
  const r = caminho(agora, ficha, m);
  t('1 ' + desc, r.caminho === esperado && r.modo === modo, r.caminho + ' / ' + r.modo);
});

// ---------- 2. Pedido para a IA no copiloto ----------
tenta('2 copiloto: a IA não vê a agenda e recebe a regra', () => {
  const refs = { 'Ler ficha e instruções (só a última responde)': { telefone: PAC, pendente: 'quero marcar', conversa: '', instrucoes: 'x', base: 'y' },
    'Guardar na fila (ignora repetida)': { tipo: 'texto' } };
  const fb = { calendars: { [Object.keys({ primary: 1 })[0]]: { busy: [] } } };
  const cop = rodar('Montar o pedido para a IA', fb, { ...refs, 'Decidir caminho': { modo: 'copiloto' } })[0];
  const sim = rodar('Montar o pedido para a IA', fb, { ...refs, 'Decidir caminho': { modo: 'sim' } })[0];
  const c = cop.pedido.messages[0].content, s = sim.pedido.messages[0].content;
  t('2 copiloto: a IA não vê a agenda e recebe a regra', cop.copiloto === true && /MODO COPILOTO/.test(c) && !/MODO COPILOTO/.test(s) && sim.copiloto === false, c.slice(0, 80));
});

// ---------- 3. Decidir a ação no copiloto ----------
const FICHA = { telefone: PAC, aprovador: APROV, nome_paciente: 'Ana', ultimo_id: 'x1', conversa: '', pendente: 'quero marcar uma avaliação' };
const decidir = (ia, cop, ficha, agendaOk = true) => rodar('Decidir a ação', ia, { 'Ler ficha e instruções (só a última responde)': { ...FICHA, ...ficha },
  'Montar o pedido para a IA': { agenda_ok: agendaOk, copiloto: cop } })[0];
const casos3 = [
  ['agendar vira chamar uma pessoa', { acao: 'agendar', inicio: '2026-11-26T12:00:00-03:00', mensagem1: 'Pronto, marquei!' }, true, {}, 'humano', /Pedido para marcar/],
  ['remarcar vira chamar uma pessoa', { acao: 'remarcar', mensagem1: 'Troquei.' }, true, { avaliacao_evento: 'ev1' }, 'humano', /Pedido para remarcar/],
  ['cancelar vira chamar uma pessoa (sem pedir confirmação)', { acao: 'cancelar', mensagem1: 'Cancelado.' }, true, { avaliacao_evento: 'ev1', avaliacao_texto: '26/11 às 12:00' }, 'humano', /Pedido para cancelar/],
  ['horário na resposta com agenda fora do ar não vira "sem agenda"', { acao: 'responder', mensagem1: 'Tenho quinta às 9h.' }, true, {}, 'responder', null, false],
  ['urgência continua chamando uma pessoa', { acao: 'responder', mensagem1: 'Puxa.' }, true, { pendente: 'estou com muita dor e sangrando' }, 'humano', /urgência/],
  // 30/11: pendência de cancelar (Pacote E) na ficha não cancela nem volta a perguntar no copiloto: o "sim" vai para o dentista
  ['copiloto com pendência de cancelar: "sim" vira chamar uma pessoa', { acao: 'responder', mensagem1: 'Certo!' }, true,
    { avaliacao_evento: 'ev1', avaliacao_inicio: '2099-12-01T12:00:00-03:00', avaliacao_texto: '01/12 às 12:00', cancelar_evento: 'ev1', cancelar_pedido_em: new Date().toISOString(), cancelar_tentativas: 1, pendente: 'sim' }, 'responder', null],
  ['sem copiloto, agendar continua indo para a agenda', { acao: 'agendar', inicio: '2026-11-26T12:00:00-03:00', mensagem1: 'Marcado.' }, false, {}, 'agenda', null],
];
for (const [desc, ia, cop, ficha, rota, motivo, agendaOk] of casos3) tenta('3 ' + desc, () => {
  const d = decidir(ia, cop, ficha, agendaOk);
  if (ficha.cancelar_evento) t('3 ' + desc + ' (sem cancelar na agenda)', d.rota !== 'agenda' && d.cancel_op !== 'cancelar', d.rota + ' / ' + d.cancel_op);
  t('3 ' + desc, d.rota === rota && (!motivo || motivo.test(d.motivo)), d.rota + ' / ' + d.motivo);
});

// ---------- 4. Resultado no copiloto: a resposta entra marcada na conversa ----------
const resultado = (tipo, ia, cop, ficha) => {
  const ia2 = decidir(ia, cop, ficha);
  return rodar('Resultado · ' + tipo, {}, { 'Decidir a ação': ia2, 'Ler ficha e instruções (só a última responde)': { ...FICHA, ...ficha },
    'Montar o pedido para a IA': { copiloto: cop } })[0];
};
tenta('4 responder no copiloto', () => {
  const r = resultado('responder', { acao: 'responder', mensagem1: 'A limpeza fica entre R$ 280 e R$ 350.' }, true, { pendente: 'quanto custa a limpeza?' });
  t('4 copiloto: conversa leva "[aguardando aprovação]"', r.texto === '[aguardando aprovação] A limpeza fica entre R$ 280 e R$ 350.', r.texto);
  t('4 copiloto: sem avisos, o próximo turno não espera o envio', r.envio_seg === 0, String(r.envio_seg));
});
tenta('4 responder sem copiloto', () => {
  const r = resultado('responder', { acao: 'responder', mensagem1: 'A limpeza fica entre R$ 280 e R$ 350.' }, false, { pendente: 'quanto custa a limpeza?' });
  t('4 sem copiloto: conversa igual a antes (sem marca)', r.texto === 'A limpeza fica entre R$ 280 e R$ 350.' && r.envio_seg > 0, r.texto);
});
tenta('4 humano no copiloto', () => {
  const r = resultado('humano', { acao: 'agendar', mensagem1: 'Vou confirmar o horário com a equipe e já te retorno.' }, true, { pendente: 'quero marcar terça à tarde' });
  const env = JSON.parse(r.envios);
  t('4 copiloto: pedido de marcação gera aviso para a equipe na hora (com ref da paciente)', env.some(e => e.phone === APROV && e.ref === PAC && /Pedido para marcar/.test(e.m1)), r.envios.slice(0, 120));
});

// ---------- 5. Falha técnica no copiloto: nada para a paciente ----------
tenta('5 falha técnica', () => {
  const refs = cop => ({ 'Ler ficha e instruções (só a última responde)': { ...FICHA, pendente: 'oi' }, 'Montar o pedido para a IA': { copiloto: cop } });
  const c = rodar('Falha técnica: avisar', { erro: 'x' }, refs(true));
  const s = rodar('Falha técnica: avisar', { erro: 'x' }, refs(false));
  t('5 copiloto: a paciente não recebe a frase de espera', c[1].m1 === '' && /falha técnica/.test(c[1].registro) && /nada \(modo copiloto\)/.test(c[0].m1), JSON.stringify(c));
  t('5 sem copiloto: continua recebendo a frase de espera', s[1].m1 && s[1].registro === s[1].m1, JSON.stringify(s));
});

// ---------- 6. Pedido de aprovação para o dentista ----------
tenta('6 pedido de aprovação', () => {
  const envios = [{ phone: APROV, ref: PAC, m1: '*Chamar uma pessoa*', sem_digitar: true }, { phone: PAC, m1: 'Oi Ana!', m2: 'A limpeza fica entre R$ 280 e R$ 350.', m3: '' }];
  const prep = rodar('Preparar a sugestão (copiloto)', {}, { 'Salvar conversa e ficha': { telefone: PAC, envios: JSON.stringify(envios) },
    'Ler ficha e instruções (só a última responde)': { ...FICHA, pendente: 'quanto custa a limpeza?' }, 'Decidir a ação': { nome_paciente: 'Ana' } })[0];
  t('6 sugestão guardada igual ao texto da conversa', prep.texto === 'Oi Ana! A limpeza fica entre R$ 280 e R$ 350.', prep.texto);
  const um = rodar('Montar o pedido de aprovação', { codigo: 7, pendentes: 1 }, { 'Preparar a sugestão (copiloto)': prep });
  const ped = um.find(e => /Aprovar resposta/.test(e.m1 || ''));
  t('6 aviso da equipe sai junto, primeiro', um[0].m1 === '*Chamar uma pessoa*', JSON.stringify(um[0]));
  t('6 pedido vai ao aprovador, com código, pergunta e sugestão', ped && ped.phone === APROV && ped.ref === PAC && /C7/.test(ped.m1) && /quanto custa a limpeza/.test(ped.m1) && /R\$ 280/.test(ped.m1) && /final 0990/.test(ped.m1), ped && ped.m1);
  t('6 nenhuma mensagem vai para a paciente', !um.some(e => e.phone === PAC), JSON.stringify(um));
  const dois = rodar('Montar o pedido de aprovação', { codigo: 8, pendentes: 2 }, { 'Preparar a sugestão (copiloto)': prep });
  t('6 com 2 esperando, ensina a usar o código', /comece pelo código \(ex\.: "C8 ok"\)/.test(dois[dois.length - 1].m1), dois[dois.length - 1].m1);
});

// ---------- 7. Resposta do dentista ----------
const P7 = { codigo: 7, telefone: PAC, nome: 'Ana', texto: 'A limpeza fica entre R$ 280 e R$ 350.', envio: JSON.stringify({ m1: 'A limpeza fica entre R$ 280 e R$ 350.', m2: '', m3: '' }) };
const P9 = { codigo: 9, telefone: '554199900992', nome: 'Bruno', texto: 'Atendemos sábado até 12h.', envio: JSON.stringify({ m1: 'Atendemos sábado até 12h.', m2: '', m3: '' }) };
const entender = (texto, lista, nova = 1) => rodar('Entender a resposta do dentista', { nova, lista }, { 'Decidir caminho': { telefone: APROV, texto } });
const casos7 = [
  ['"ok" com uma esperando aprova', 'ok', [P7], 'aprovada', 7],
  ['"Ok!" aprova', 'Ok!', [P7], 'aprovada', 7],
  ['"pode enviar" aprova', 'pode enviar', [P7], 'aprovada', 7],
  ['"👍" aprova', '👍', [P7], 'aprovada', 7],
  ['"não" descarta', 'não', [P7], 'descartada', 7],
  ['"Não envia" descarta', 'Não envia', [P7], 'descartada', 7],
  ['texto vira correção', 'Oi Ana! A limpeza custa R$ 300 e dura uns 40 minutos.', [P7], 'corrigida', 7],
  ['"ok, mas muda o preço" pergunta de novo (não envia)', 'ok, mas muda o preço para 300', [P7], 'responder'],
  ['"Sim, temos horário na terça" pergunta de novo (não envia)', 'Sim, temos horário na terça', [P7], 'responder'],
  ['duas esperando e sem código: pede o código', 'ok', [P7, P9], 'responder'],
  ['"C9 ok" aprova a C9', 'C9 ok', [P7, P9], 'aprovada', 9],
  ['"ok c7" aprova a C7', 'ok c7', [P7, P9], 'aprovada', 7],
  ['"*C9* não" descarta a C9', '*C9* não', [P7, P9], 'descartada', 9],
  ['"C9 Atendemos sábado das 8h às 12h." corrige a C9', 'C9 Atendemos sábado das 8h às 12h.', [P7, P9], 'corrigida', 9],
  ['código que não existe: avisa', 'C3 ok', [P7], 'responder'],
  ['nada esperando: avisa', 'ok', [], 'responder'],
  ['áudio ou foto (sem texto): pede texto', '', [P7], 'responder'],
];
for (const [desc, texto, lista, acao, codigo] of casos7) tenta('7 ' + desc, () => {
  const r = entender(texto, lista)[0];
  t('7 ' + desc, r.acao === acao && (codigo == null || r.codigo === codigo) && r.aprovador === APROV, JSON.stringify(r).slice(0, 160));
});
tenta('7 correção', () => {
  const r = entender('C9 Atendemos sábado das 8h às 12h.', [P7, P9])[0];
  t('7 correção leva o texto do dentista sem o código', r.final === 'Atendemos sábado das 8h às 12h.' && JSON.parse(r.envio).m1 === r.final, r.final);
  const ok = entender('ok', [P7])[0];
  t('7 aprovação leva a sugestão como texto final', ok.final === P7.texto && ok.envio === P7.envio, ok.final);
});
tenta('7 reenvio do mesmo id não faz nada', () => t('7 reenvio do mesmo id não faz nada', entender('ok', [P7], 0).length === 0));
tenta('7 resposta ao dentista leva ref de paciente (modo teste)', () => {
  const r = entender('C3 ok', [P7])[0];
  t('7 resposta ao dentista leva ref de paciente (modo teste)', r.ref === PAC, r.ref);
});

// ---------- 8. Envio depois da decisão ----------
const envio8 = (d, aplicada, pausada) => rodar('Montar o envio aprovado', { aplicada, pausada }, { 'Entender a resposta do dentista': { aprovador: APROV, ...d } });
tenta('8 aprovada', () => {
  const r = envio8({ acao: 'aprovada', codigo: 7, telefone: PAC, nome: 'Ana', envio: P7.envio }, 1, false);
  t('8 aprovada: vai para a paciente e confirma ao dentista', r.length === 2 && r[0].phone === PAC && r[0].m1 === P7.texto && r[1].phone === APROV && /✅ C7 enviada/.test(r[1].m1), JSON.stringify(r));
});
tenta('8 corrigida', () => {
  const r = envio8({ acao: 'corrigida', codigo: 7, telefone: PAC, nome: 'Ana', envio: JSON.stringify({ m1: 'Texto do dentista', m2: '', m3: '' }) }, 1, false);
  t('8 corrigida: a paciente recebe o texto do dentista', r[0].phone === PAC && r[0].m1 === 'Texto do dentista' && /com o seu texto/.test(r[1].m1), JSON.stringify(r));
});
tenta('8 descartada', () => {
  const r = envio8({ acao: 'descartada', codigo: 7, telefone: PAC, nome: 'Ana' }, 1, false);
  t('8 descartada: nada para a paciente', r.length === 1 && r[0].phone === APROV && /não enviei/.test(r[0].m1), JSON.stringify(r));
});
tenta('8 equipe já respondeu', () => {
  const r = envio8({ acao: 'aprovada', codigo: 7, telefone: PAC, nome: 'Ana', envio: P7.envio }, 1, true);
  t('8 equipe já respondeu pelo celular: não envia', r.length === 1 && r[0].phone === APROV && /já respondeu/.test(r[0].m1), JSON.stringify(r));
});
tenta('8 obsoleta', () => {
  const r = rodar('Montar o envio aprovado', { aplicada: 1, obsoleta: true, pausada: false }, { 'Entender a resposta do dentista': { aprovador: APROV, acao: 'aprovada', codigo: 7, telefone: PAC, nome: 'Ana', envio: P7.envio } });
  t('8 paciente já recebeu outra resposta depois: não envia', r.length === 1 && r[0].phone === APROV && /fora de ordem/.test(r[0].m1), JSON.stringify(r));
});
tenta('8 já resolvida', () => {
  const r = envio8({ acao: 'aprovada', codigo: 7, telefone: PAC, nome: 'Ana', envio: P7.envio }, 0, false);
  t('8 segunda resposta para o mesmo código: não envia de novo', r.length === 1 && r[0].phone === APROV && /já não está esperando/.test(r[0].m1), JSON.stringify(r));
});

// ---------- 9. Fluxo de envio: pedido de aprovação de paciente de teste não sai pelo WhatsApp ----------
tenta('9 modo teste pelo ref', () => {
  const r = rodar('Montar mensagens', {}, { 'Modo teste?': { teste: false, prefixo: '554199900' },
    'Recebe pedido de envio': [{ phone: '972500000000', ref: PAC, m1: 'Aprovar resposta C7', sem_digitar: true }] });
  const r2 = rodar('Montar mensagens', {}, { 'Modo teste?': { teste: false, prefixo: '554199900' },
    'Recebe pedido de envio': [{ phone: '972500000000', ref: '5541988887777', m1: 'Aprovar resposta C7', sem_digitar: true }] });
  t('9 aprovação de paciente de teste fica em saidas_teste', r[0].teste === true && r2[0].teste === false, JSON.stringify([r[0].teste, r2[0].teste]));
});

// ---------- 10. Ligações do fluxo ----------
tenta('10 ligações', () => {
  const c = fluxo.connections;
  const destinos = (n, i) => ((c[n] || {}).main || [])[i] || [];
  const sw = nos['Tipo de mensagem'].parameters.rules.values.map(v => v.outputKey);
  t('10 "aprovacao" e "quieto" ligados nas saídas certas',
    destinos('Tipo de mensagem', sw.indexOf('aprovacao')).some(x => x.node === 'Ler respostas esperando aprovação') &&
    destinos('Tipo de mensagem', sw.indexOf('quieto')).some(x => x.node === 'Guardar sem responder (a equipe atende)'), sw.join(','));
  t('10 depois de salvar, o envio passa pelo "Copiloto?"', destinos('Salvar conversa e ficha', 0).some(x => x.node === 'Copiloto?') &&
    !destinos('Salvar conversa e ficha', 0).some(x => x.node === 'Montar os envios') &&
    destinos('Copiloto?', 0)[0].node === 'Preparar a sugestão (copiloto)' && destinos('Copiloto?', 1)[0].node === 'Montar os envios');
  t('10 o nó "quieto" não chama a IA nem envia', !(c['Guardar sem responder (a equipe atende)']));
});

// ---------- 11. Codex 30/11 (problema 5): lembrete no copiloto (P01) e aprovação velha (P02) ----------
const INI_L = new Date(Date.now() + 30 * 3600000).toISOString();
const FICHA_L = { lembrete_evento: 'evL', lembrete_em: new Date(Date.now() - 3600000).toISOString(),
  conversa: ASS + ': Olá! Lembrete da sua consulta amanhã. Você confirma?',
  lembrete: { evento: 'evL', telefone: PAC, inicio: INI_L, tipo: 'vespera', status: 'enviado', texto: 'Olá! Lembrete da sua consulta amanhã. Você confirma?' } };
tenta('11 P01 "sim" ao lembrete no copiloto: não grava agora, guarda para a aprovação', () => {
  const d = decidir({ acao: 'responder', mensagem1: 'Que bom!' }, true, { ...FICHA_L, pendente: 'sim' });
  const lem = d.lembrete_copiloto ? JSON.parse(d.lembrete_copiloto) : {};
  t('11 P01 "sim" ao lembrete no copiloto: não grava agora, guarda para a aprovação',
    d.lembrete_op === '' && lem.op === 'confirmado' && lem.evento === 'evL' && lem.inicio === INI_L && d.rota === 'responder' && /^Confirmado!/.test(d.mensagem1),
    JSON.stringify([d.lembrete_op, d.lembrete_copiloto, d.rota, d.mensagem1]));
});
tenta('11 P01 "não vou" no copiloto (avaliação da assistente) vai para a equipe, sem abrir o cancelar', () => {
  const d = decidir({ acao: 'responder', mensagem1: 'Ok.' }, true, { ...FICHA_L, avaliacao_evento: 'evL', avaliacao_inicio: INI_L, pendente: 'não vou conseguir ir' });
  const lem = d.lembrete_copiloto ? JSON.parse(d.lembrete_copiloto) : {};
  t('11 P01 "não vou" no copiloto (avaliação da assistente) vai para a equipe, sem abrir o cancelar',
    d.rota === 'humano' && lem.op === 'nao_vai' && d.lembrete_op === '' && d.cancel_op !== 'cancelar', JSON.stringify([d.rota, d.lembrete_copiloto, d.cancel_op]));
});
tenta('11 P01 sem copiloto continua gravando na hora', () => {
  const d = decidir({ acao: 'responder', mensagem1: 'Que bom!' }, false, { ...FICHA_L, pendente: 'sim' });
  t('11 P01 sem copiloto continua gravando na hora', d.lembrete_op === 'confirmado' && !d.lembrete_copiloto, JSON.stringify([d.lembrete_op, d.lembrete_copiloto]));
});
tenta('11 P01 a sugestão leva a operação do lembrete e o pedido ao dentista não mostra isso', () => {
  const envios = [{ phone: PAC, m1: 'Confirmado! Te esperamos amanhã.', m2: '', m3: '' }];
  const lc = JSON.stringify({ op: 'confirmado', evento: 'evL', inicio: INI_L });
  const prep = rodar('Preparar a sugestão (copiloto)', {}, { 'Salvar conversa e ficha': { telefone: PAC, envios: JSON.stringify(envios) },
    'Ler ficha e instruções (só a última responde)': { ...FICHA, pendente: 'sim' }, 'Decidir a ação': { nome_paciente: 'Ana', lembrete_copiloto: lc } })[0];
  const env = JSON.parse(prep.envio);
  const pedido = rodar('Montar o pedido de aprovação', { codigo: 7, pendentes: 1 }, { 'Preparar a sugestão (copiloto)': { ...prep, aprovador: APROV } });
  const txt = pedido.map(x => x.m1).join('\n');
  t('11 P01 a sugestão leva a operação do lembrete e o pedido ao dentista não mostra isso',
    env.lem && env.lem.op === 'confirmado' && /Confirmado!/.test(txt) && !/object|evL|confirmado"/.test(txt), prep.envio + ' / ' + txt);
});
tenta('11 P01 texto corrigido pelo dentista mantém a operação do lembrete', () => {
  const PL = { ...P7, envio: JSON.stringify({ m1: 'Confirmado!', m2: '', m3: '', lem: { op: 'confirmado', evento: 'evL', inicio: INI_L } }) };
  const r = entender('Confirmado, Ana! Até amanhã às 9h.', [PL])[0];
  const env = JSON.parse(r.envio || '{}');
  t('11 P01 texto corrigido pelo dentista mantém a operação do lembrete', r.acao === 'corrigida' && env.m1 === 'Confirmado, Ana! Até amanhã às 9h.' && env.lem && env.lem.op === 'confirmado', JSON.stringify(r));
});
tenta('11 P01 o SQL da aprovação grava o lembrete só quando a resposta sai', () => {
  const q = nos['Aplicar a decisão do dentista'].parameters.query;
  t('11 P01 o SQL da aprovação grava o lembrete só quando a resposta sai',
    /UPDATE lembretes l SET status = d\.lem->>'op'/.test(q) && /IN \('aprovada', 'corrigida'\) AND NOT e\.obsoleta AND NOT e\.pausada/.test(q)
    && /l\.inicio = \(d\.lem->>'inicio'\)::timestamptz/.test(q), q.slice(0, 120));
});
tenta('11 P02 mensagem nova da paciente torna a sugestão velha', () => {
  const q = nos['Aplicar a decisão do dentista'].parameters.query;
  t('11 P02 o SQL olha a fila (pendente) e a linha nova da paciente', /coalesce\(p\.pendente, ''\) <> '' AS fila/.test(q) && /Doutora\|Paciente:/.test(q), '');
  const r = rodar('Montar o envio aprovado', { aplicada: 1, obsoleta: true, nova_msg: true, pausada: false },
    { 'Entender a resposta do dentista': { aprovador: APROV, acao: 'aprovada', codigo: 7, telefone: PAC, nome: 'Ana', envio: P7.envio } });
  t('11 P02 o dentista fica sabendo que vem sugestão nova e nada vai para a paciente',
    r.length === 1 && r[0].phone === APROV && /mandou mensagem nova/.test(r[0].m1), JSON.stringify(r));
});

const ok = T.filter(x => x.ok).length;
for (const x of T) console.log((x.ok ? 'OK      ' : 'FALHOU  ') + x.desc + (x.ok ? '' : '  -> ' + x.info));
console.log(ok + ' de ' + T.length + ' testes do copiloto e do modo fora do horário certos (' + slug + ')');
process.exit(ok === T.length ? 0 : 1);
