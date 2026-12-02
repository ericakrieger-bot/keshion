// Teste local (sem servidor, sem WhatsApp, sem custo) do próximo pacote (02/12/2026): mensagem de empresa ou fornecedor
// (caso Numio), recesso como clínica fechada (item 9), turno descartado quando chega mensagem nova (item 12) e
// lembretes.ligado só aceita true/false (item 8). Plano: PLANO-PROXIMO-PACOTE.md.
// Uso (dentro de tecnico/n8n):  python gerar_fluxos.py clinica-demo   e depois   node teste_proximo_pacote.js [clinica-demo | clinica-teste]
const fs = require('fs');
const slug = process.argv[2] || 'clinica-demo';
const pasta = __dirname + '/gerados/' + slug + '/';
const at = JSON.parse(fs.readFileSync(pasta + 'atendimento.json', 'utf8'));
const nosA = Object.fromEntries(at.nodes.map(n => [n.name, n]));
const ger = fs.readFileSync(__dirname + '/gerar_fluxos.py', 'utf8');
const prep = fs.readFileSync(__dirname + '/preparar_banco.py', 'utf8');
function rodar(nome, entrada, refs, DataFalsa) {
  const $ = n => ({ first: () => ({ json: refs[n] || {} }), all: () => [{ json: refs[n] || {} }], item: { json: refs[n] || {} } });
  const ent = Array.isArray(entrada) ? entrada : [entrada];
  return new Function('$input', '$', 'Date', nosA[nome].parameters.jsCode)({ first: () => ({ json: ent[0] }), all: () => ent.map(j => ({ json: j })) }, $, DataFalsa || Date);
}
const T = [];
const t = (desc, ok, info) => T.push({ desc, ok: !!ok, info });
const tenta = (desc, fn) => { try { fn(); } catch (e) { t(desc, false, 'erro: ' + e.message); } };

// ---------- 1. Empresa ou fornecedor (caso Numio) ----------
const FRASE = 'Vou passar para a equipe, que retorna em breve.';
const FICHA = { telefone: '554199900777', aprovador: '554199900991', nome_paciente: '', ultimo_id: 'x1', conversa: '', lembrete_evento: null, lembrete: null };
const IA = (acao, m1, extra) => ({ ok: true, acao, mensagem1: m1, mensagem2: '', mensagem3: '', motivo: '', ...(extra || {}) });
const decidir = (pend, ia, copiloto) => rodar('Decidir a ação', ia,
  { 'Ler ficha e instruções (só a última responde)': { ...FICHA, pendente: pend }, 'Montar o pedido para a IA': { agenda_ok: true, copiloto: !!copiloto } })[0].json;
const NUMIO = 'Olá, aqui é da Numio. A renovação do número (41) 3790-0181 da clínica vence nesta semana. Podemos seguir com a renovação?';
tenta('empresa', () => {
  let d = decidir(NUMIO, IA('responder', 'Não temos relação com a Numio. Procure o canal oficial da empresa.'));
  t('Numio: a IA negou relação e deu conselho; vira humano com a frase neutra', d.rota === 'humano' && d.mensagem1 === FRASE && !d.mensagem2, [d.rota, d.mensagem1]);
  t('Numio: motivo diz que é empresa', /^Empresa ou fornecedor/.test(d.motivo), d.motivo);
  d = decidir(NUMIO, IA('responder', 'Oi! Como posso te ajudar com a sua consulta?'));
  t('Numio: renovação do número da clínica basta sozinha (sinal forte)', d.rota === 'humano' && d.mensagem1 === FRASE, [d.rota, d.mensagem1]);
  d = decidir('Bom dia, sou representante comercial da DentalMax e gostaria de apresentar nossos produtos.', IA('responder', 'Bom dia! No momento não temos interesse.'));
  t('representante comercial: humano com a frase neutra', d.rota === 'humano' && d.mensagem1 === FRASE, [d.rota, d.mensagem1]);
  d = decidir('Segue a fatura do mês da internet da clínica, CNPJ 12.345.678/0001-90.', IA('humano', 'Vou verificar aqui e já te retorno.'));
  t('fatura com CNPJ e IA passou para a equipe: troca pelo texto neutro', d.rota === 'humano' && d.mensagem1 === FRASE, [d.rota, d.mensagem1]);
  d = decidir('Oi, tudo bem?', IA('humano', 'Vou passar para a nossa equipe.', { motivo: 'Empresa: cobrança de software' }));
  t('a IA marcou o motivo "Empresa:": frase neutra e o motivo dela fica', d.mensagem1 === FRASE && d.motivo === 'Empresa: cobrança de software', [d.mensagem1, d.motivo]);
  d = decidir(NUMIO, IA('responder', 'Ok'), true);
  t('copiloto: também vai para a equipe com a frase neutra', d.rota === 'humano' && d.mensagem1 === FRASE, [d.rota, d.mensagem1]);
  // Controles: paciente de verdade não entra na regra.
  d = decidir('Preciso da nota fiscal da minha limpeza com o CNPJ da clínica.', IA('humano', 'Vou verificar aqui e já te retorno.'));
  t('controle: paciente pedindo nota fiscal com CNPJ segue a resposta da IA', d.mensagem1 === 'Vou verificar aqui e já te retorno.' && !/^Empresa/.test(d.motivo), [d.mensagem1, d.motivo]);
  d = decidir('Qual o número da clínica para eu ligar?', IA('responder', 'É o (41) 3790-0181.'));
  t('controle: paciente perguntando o número da clínica', d.rota === 'responder' && d.mensagem1 === 'É o (41) 3790-0181.', [d.rota, d.mensagem1]);
  d = decidir('Meu plano odontológico vence mês que vem, vocês atendem particular?', IA('responder', 'Atendemos particular, sim.'));
  t('controle: paciente falando do próprio plano', d.rota === 'responder' && d.mensagem1 === 'Atendemos particular, sim.', [d.rota, d.mensagem1]);
  d = decidir('Aqui é da Numio, estou com muita dor de dente e o rosto inchado', IA('responder', 'Que pena!'));
  t('controle: urgência ganha da regra de empresa', /pronto/.test(d.mensagem1) && d.mensagem1 !== FRASE, d.mensagem1);
});
tenta('empresa nas instruções', () => {
  const ins = fs.readFileSync(__dirname + '/../../clientes/clinica-demo/instrucoes-sarah.md', 'utf8');
  t('instruções: regra de empresa com a frase neutra, sem negar relação e sem conselho', ins.includes(FRASE) && /não é de paciente/.test(ins) && /canal oficial/.test(ins));
});

// ---------- 2. Recesso conta como clínica fechada (item 9) ----------
const fixa = iso => { const ms = new Date(iso).getTime(); return class extends Date { constructor(...a) { if (a.length) super(...a); else super(ms); } static now() { return ms; } }; };
const caminho = iso => rodar('Decidir caminho', { cfg_no_horario: 'sim', cfg_fora_do_horario: 'copiloto', cfg_aprovador: '554199900991', numeros_keshion: '' },
  { 'Normalizar mensagem': { telefone: '554199900101', texto: 'oi', midia: 'texto' } }, fixa(iso))[0].json;
tenta('recesso', () => {
  let c = caminho('2026-12-14T10:00:00-03:00');
  t('controle: segunda 14/12 às 10h, clínica aberta', c.aberta === true && c.modo === 'sim', [c.aberta, c.modo]);
  c = caminho('2026-12-28T10:00:00-03:00');
  t('H01: segunda 28/12 às 10h (recesso) conta como fechada', c.aberta === false && c.modo === 'copiloto', [c.aberta, c.modo]);
  c = caminho('2027-01-05T10:00:00-03:00');
  t('recesso que vira o ano: terça 05/01/2027 ainda fechada', c.aberta === false, c.aberta);
  c = caminho('2027-01-07T10:00:00-03:00');
  t('controle: quinta 07/01/2027 (depois do recesso) aberta', c.aberta === true, c.aberta);
});

// ---------- 3. Turno descartado quando chega mensagem nova (item 12) ----------
tenta('mensagem nova no meio', () => {
  const q = nosA['Salvar conversa e ficha'].parameters.query;
  t('item 12: só salva e envia se a mensagem ainda é a última, ou se a agenda já mudou', /AND \(ultimo_id = \$4::text OR \$8::text IN \('definir', 'limpar'\)\)/.test(q), q.slice(0, 200));
  t('item 12: ainda descarta depois de #reiniciar', /ultimo_id IS NOT NULL/.test(q));
});

// ---------- 4. lembretes.ligado só true/false (item 8) ----------
tenta('ligado', () => {
  t('item 8: gerar_fluxos recusa lembretes.ligado que não é true/false', /isinstance\(_lig, bool\)/.test(ger));
  t('item 8: preparar_banco recusa lembretes.ligado que não é true/false', /isinstance\([^)]*ligado[^)]*, bool\)|isinstance\(_lig, bool\)/.test(prep));
});

let ok = 0;
for (const x of T) { console.log((x.ok ? 'OK   ' : 'FALHA') + '  ' + x.desc + (x.ok || x.info === undefined ? '' : '  -> ' + JSON.stringify(x.info))); if (x.ok) ok++; }
console.log('\n' + ok + ' de ' + T.length + ' testes do próximo pacote certos (' + slug + ')');
process.exit(ok === T.length ? 0 : 1);
