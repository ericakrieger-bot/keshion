// Teste do SQL de verdade num banco descartável (Codex item 11, decisão da Erica de 02/12/2026: "contanto que realmente seja apagado").
// Este script só MONTA o arquivo .sql: lê as consultas dos fluxos gerados e escreve cenários com números de teste inventados
// (554199900...), sem nenhum dado de paciente. Quem roda é o passo a passo em teste-sql-banco-descartavel.md.
// Uso (dentro de tecnico/n8n):  python gerar_fluxos.py clinica-demo   e depois   node teste_sql_banco_descartavel.js > /caminho/teste.sql
const fs = require('fs');
const pasta = __dirname + '/gerados/clinica-demo/';
const at = JSON.parse(fs.readFileSync(pasta + 'atendimento.json', 'utf8'));
const lem = JSON.parse(fs.readFileSync(pasta + 'lembretes.json', 'utf8'));
const q = (fluxo, nome) => {
  const n = fluxo.nodes.find(x => x.name === nome);
  if (!n) throw new Error('nó não encontrado: ' + nome);
  return n.parameters.query.trim().replace(/;\s*$/, '');
};
const lit = v => v === null ? 'NULL' : "'" + String(v).replace(/'/g, "''") + "'";
const ex = (nome, params) => 'EXECUTE ' + nome + '(' + params.map(lit).join(', ') + ')';
const checa = (desc, cond) => `SELECT CASE WHEN (${cond}) THEN 'OK   ' ELSE 'FALHA' END || '  ' || ${lit(desc)};`;
// Parâmetros do "Salvar conversa e ficha" ($1 a $22), na ordem do queryReplacement.
const salvar = o => {
  const p = { tel: '', pend: '', texto: 'Resposta da Clara', id: '', bruto: '', nome: '', trat: '', aval: '', aval_ini: '', aval_txt: '', aval_ev: '',
    fech: '', envios: '1', nome_c: '', tel_c: '', aviso: 'nao', seg: '0', motivo: '', recusas: '', compl: 'nao', cancel_op: '', cancel_ev: '', ...o };
  return ex('salvar', [p.tel, p.pend, p.texto, p.id, p.bruto, p.nome, p.trat, p.aval, p.aval_ini, p.aval_txt, p.aval_ev, p.fech, p.envios,
    p.nome_c, p.tel_c, p.aviso, p.seg, p.motivo, p.recusas, p.compl, p.cancel_op, p.cancel_ev]);
};
const INI = '2026-12-10T14:00:00-03:00';
const T = n => '5541999000' + n;   // números de teste inventados
const out = [];
const w = s => out.push(s);
w('\\set ON_ERROR_STOP on');
w('\\pset footer off');
w('\\pset tuples_only on');
w('PREPARE salvar AS ' + q(at, 'Salvar conversa e ficha') + ';');
w('PREPARE gravar AS ' + q(at, 'Lembrete: gravar a resposta') + ';');
w('PREPARE enviados AS ' + q(lem, 'Ler lembretes já enviados') + ';');
w('PREPARE cfg AS ' + q(lem, 'Ler a config dos lembretes') + ';');
// Fichas inventadas.
w(`INSERT INTO pacientes (telefone, ultimo_id, conversa, pendente, lembrete_evento) VALUES
  (${lit(T('01'))}, 'm1', 'Paciente: antes', 'oi', NULL),
  (${lit(T('02'))}, 'm2', 'Paciente: antes', 'quanto custa?\ne aceita cartão?', NULL),
  (${lit(T('03'))}, 'm2', 'Paciente: antes', 'pode ser quinta 10h\nobrigada!', NULL),
  (${lit(T('04'))}, 'm1', '', 'Confirmo', 'e4'),
  (${lit(T('05'))}, 'm2', '', 'Confirmo\nqual o endereço?', 'e5'),
  (${lit(T('06'))}, 'm1', '', 'não quero mais lembretes', NULL),
  (${lit(T('07'))}, NULL, 'Paciente: antes', 'oi', NULL);`);
w(`INSERT INTO lembretes (evento, telefone, inicio, tipo, texto, status) VALUES
  ('e4', ${lit(T('04'))}, ${lit(INI)}, 'vespera', 'Oi! Você confirma?', 'enviado'),
  ('e5', ${lit(T('05'))}, ${lit(INI)}, 'vespera', 'Oi! Você confirma?', 'enviado');`);

w("\\echo '--- Item 12: Salvar conversa e ficha'");
w(salvar({ tel: T('01'), pend: 'oi', id: 'm1', bruto: 'oi' }) + ';');
w(checa('mensagem ainda é a última: salva a conversa e limpa a fila', `(SELECT pendente = '' AND conversa LIKE '%Clara: Resposta da Clara' FROM pacientes WHERE telefone = ${lit(T('01'))})`));
w(salvar({ tel: T('02'), pend: 'quanto custa?', id: 'm1', bruto: 'quanto custa?' }) + ';');
w(checa('chegou mensagem nova no meio: nada é salvo, a fila fica inteira', `(SELECT pendente = E'quanto custa?\\ne aceita cartão?' AND conversa = 'Paciente: antes' FROM pacientes WHERE telefone = ${lit(T('02'))})`));
w(salvar({ tel: T('03'), pend: 'pode ser quinta 10h', id: 'm1', bruto: 'pode ser quinta 10h', aval: 'definir', aval_ini: INI, aval_txt: 'quinta, 10/12, às 14h', aval_ev: 'ev3' }) + ';');
w(checa('mensagem nova no meio, mas o turno já marcou: salva (a agenda já mudou)', `(SELECT avaliacao_evento = 'ev3' AND conversa LIKE '%Clara:%' AND pendente = E'\\nobrigada!' FROM pacientes WHERE telefone = ${lit(T('03'))})`));
w(salvar({ tel: T('07'), pend: 'oi', id: 'm1', bruto: 'oi' }) + ';');
w(checa('#reiniciar no meio (ultimo_id vazio): continua descartando', `(SELECT conversa = 'Paciente: antes' FROM pacientes WHERE telefone = ${lit(T('07'))})`));

w("\\echo '--- Itens 7 e 12: Lembrete: gravar a resposta'");
w(ex('gravar', [T('04'), 'e4', 'confirmado', 'Confirmo', INI, 'm1']) + ';');
w(checa('resposta ao lembrete com a mensagem ainda a última: grava "confirmado" e limpa a ficha', `(SELECT status = 'confirmado' FROM lembretes WHERE evento = 'e4') AND (SELECT lembrete_evento IS NULL FROM pacientes WHERE telefone = ${lit(T('04'))})`));
w(ex('gravar', [T('05'), 'e5', 'confirmado', 'Confirmo', INI, 'm1']) + ';');
w(checa('mensagem nova no meio: não grava (o próximo turno entende de novo)', `(SELECT status = 'enviado' FROM lembretes WHERE evento = 'e5') AND (SELECT lembrete_evento = 'e5' FROM pacientes WHERE telefone = ${lit(T('05'))})`));
w(ex('gravar', [T('06'), 'parar', 'parar', 'não quero mais lembretes', '', 'm1']) + ';');
w(checa('"não quero mais lembretes": grava uma linha "parar" (início vazio não dá erro)', `(SELECT count(*) = 1 FROM lembretes WHERE tipo = 'parar' AND telefone = ${lit(T('06'))} AND evento = 'parar:' || ${lit(T('06'))})`));
w(ex('gravar', [T('06'), 'parar', 'parar', 'já disse, sem lembretes', '', 'm1']) + ';');
w(checa('pedir de novo não duplica a linha "parar"', `(SELECT count(*) = 1 FROM lembretes WHERE tipo = 'parar' AND telefone = ${lit(T('06'))})`));
w(ex('gravar', [T('04'), 'e4', 'confirmado', 'Confirmo', '', 'm1']) + ';');
w(checa('início vazio numa resposta comum não dá erro de data (nullif)', 'true'));

w("\\echo '--- Item 7: Ler lembretes já enviados (quem parou)'");
w(checa('quem pediu para parar aparece em "parados"; os outros não',
  `(SELECT parados::text FROM (${q(lem, 'Ler lembretes já enviados').replace(/\$1::jsonb/g, `'["e4","e5"]'::jsonb`).replace(/\$2::jsonb/g, `'["${T('04')}","${T('05')}","${T('06')}"]'::jsonb`)}) z) = '["${T('06')}"]'`));
w(ex('enviados', ['["e4","e5"]', `["${T('04')}","${T('06')}"]`]) + ';');

w("\\echo '--- Item 7.3: config dos lembretes (modo_teste)'");
w(checa('sem a chave modo_teste no banco: vale modo teste (igual ao Envio)', `(SELECT modo_teste FROM (${q(lem, 'Ler a config dos lembretes')}) z)`));
w("INSERT INTO config (chave, valor) VALUES ('modo_teste', '0');");
w(checa('modo_teste = 0: fora do modo teste', `(SELECT NOT modo_teste FROM (${q(lem, 'Ler a config dos lembretes')}) z)`));
w('EXECUTE cfg;');
w("\\echo '--- fim'");
process.stdout.write(out.join('\n') + '\n');
