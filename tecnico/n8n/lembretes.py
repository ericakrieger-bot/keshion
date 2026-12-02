# Lembretes de consulta (30/11/2026, Pacote antes do piloto, parte 5). Plano e decisões da Erica: PLANO-LEMBRETES.md.
# Fluxo próprio, "Lembretes", que roda a cada 30 minutos: lê a agenda do Google dos próximos 5 dias e manda, pelo fluxo
# de Envio de sempre, o lembrete da véspera (pede confirmação) e o de 2 horas antes (só aviso) para os eventos que têm "WhatsApp: 55..."
# na descrição. Sem resposta até 2 horas antes, a equipe recebe um aviso, uma vez só. Texto fixo: nenhum custo de IA.
# Cada envio vira uma linha na tabela lembretes (schema-clara.sql): o mesmo lembrete nunca sai duas vezes.
# A resposta do paciente entra pelo atendimento de sempre ("Decidir a ação", trecho "Parte 5").
# Só é criado quando o clinica.json tem "lembretes": {"ligado": true} e o id do fluxo em fluxos.id_lembretes.
# Para desligar na hora, sem publicar: config.lembretes = 'nao' no banco da clínica.
import json

MAX_POR_RODADA = 40

# Lógica pura (sem n8n): o teste local (teste_lembretes.js) roda este mesmo texto com dados inventados.
# Entradas: $('Ler os eventos').first().json.eventos, $('Hora de mandar?').first().json (config) e a linha de
# "Ler lembretes já enviados" ($input). AGORA pode ser trocado no teste ($json.agora_teste).
ESCOLHER_JS = r"""
const TZ = '__FUSO__';
const REGRAS = __REGRAS__;
// Sábado só conta se a clínica abre no sábado (horario_atendimento; sem ele, os dias de avaliação da agenda).
const HORARIO = __HORARIO__;
const ABRE_SABADO = Object.keys(HORARIO).length ? !!HORARIO['6'] : (REGRAS.dias_semana || []).includes(6);
const DENTISTA = '__COM_DENTISTA__';   // "com a Dra. Suzana" (vazio: sem nome)
const cfg = $('Hora de mandar?').first().json;
const lidos = $('Ler os eventos').first().json;
const r = $input.first().json || {};
const agora = new Date(lidos.agora_teste || Date.now());
const H = 3600000;
const DIAS = ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'];
function partes(d) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', weekday: 'short', hourCycle: 'h23' }).formatToParts(d).map(x => [x.type, x.value]));
  return { a: +p.year, m: +p.month, d: +p.day, h: +p.hour, min: +p.minute,
    dow: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday) };
}
function local(a, m, d, h, min) {   // hora do relógio da clínica -> Date
  let t = Date.UTC(a, m - 1, d, h, min);
  for (let i = 0; i < 3; i++) { const p = partes(new Date(t)); t = Date.UTC(a, m - 1, d, h, min) - (Date.UTC(p.a, p.m - 1, p.d, p.h, p.min) - t); }
  return new Date(t);
}
const dd = n => String(n).padStart(2, '0');
function feriado(p) {
  const fs = REGRAS.feriados || [];
  return fs.includes(dd(p.m) + '-' + dd(p.d)) || fs.includes(p.a + '-' + dd(p.m) + '-' + dd(p.d));
}
// Dia em que pode sair mensagem: segunda a sábado, nunca domingo nem feriado. Sábado só se a clínica abre no sábado.
function diaDeEnvio(p) { return p.dow >= 1 && p.dow <= 6 && !feriado(p) && (p.dow !== 6 || ABRE_SABADO); }
function permitido(d) { const p = partes(d); return diaDeEnvio(p) && p.h >= 8 && p.h < 20; }
function mesmoDia(a, b) { const x = partes(a), y = partes(b); return x.a === y.a && x.m === y.m && x.d === y.d; }
function hora(p) { return p.h + 'h' + (p.min ? dd(p.min) : ''); }
function noDia(p) { return (p.dow === 0 || p.dow === 6 ? 'no ' : 'na ') + DIAS[p.dow]; }
// Véspera: 18h do dia de envio anterior (sábado: 12h). Consulta de segunda: sábado às 12h, se a clínica abre; senão sexta às 18h.
function vespera(inicio) {
  const p = partes(inicio);
  let d = local(p.a, p.m, p.d, 12, 0);
  for (let i = 0; i < 10; i++) {
    d = new Date(d.getTime() - 24 * H);
    const q = partes(d);
    if (diaDeEnvio(q)) return local(q.a, q.m, q.d, q.dow === 6 ? 12 : 18, 0);
  }
  return null;
}
// Último horário de envio até t (para o aviso à equipe de consulta cedo: fica para as 19h30 do dia de envio anterior).
function ultimoPermitidoAte(t) {
  if (permitido(t)) return t;
  let d = new Date(t.getTime());
  for (let i = 0; i < 24 * 10; i++) {
    d = new Date(d.getTime() - 30 * 60000);
    if (permitido(d)) { const q = partes(d); return local(q.a, q.m, q.d, q.h, q.min < 30 ? 0 : 30); }
  }
  return null;
}
const enviados = Array.isArray(r.enviados) ? r.enviados : [];
const nomes = r.nomes || {};
const pausados = new Set(Array.isArray(r.pausados) ? r.pausados : []);
// 02/12 (Codex item 7): quem pediu para não receber mais lembretes (linha "parar" na tabela lembretes).
const parados = new Set(Array.isArray(r.parados) ? r.parados : []);
const prefixo = String(cfg.prefixo || '').replace(/\D/g, '');
const ehTeste = tel => !!prefixo && String(tel || '').startsWith(prefixo);
const lote = [], marcar = [], obsoletos = [];
// Codex 30/11 (problema 6): "pendente" (registrado, ainda não saiu), "falha" e "pausado" (não chegou) não contam como lembrete
// recebido pelo paciente: não servem de base para o aviso "não respondeu". Nenhum deles sai de novo sozinho (sem repetir às cegas).
const NAO_CHEGOU = ['pendente', 'falha', 'pausado', 'obsoleto'];
for (const ev of (lidos.eventos || [])) {
  const ini = new Date(ev.inicio);
  if (isNaN(ini.getTime()) || ini <= agora) continue;
  const doEvento = enviados.filter(l => l.evento === ev.id && new Date(l.inicio).getTime() === ini.getTime());
  // Codex 30/11 (problema 4): a equipe mudou o horário no Google. Lembretes do horário antigo que ainda esperavam resposta
  // ficam "obsoleto" (uma resposta atrasada não confirma o horário novo).
  const antigos = enviados.filter(l => l.evento === ev.id && new Date(l.inicio).getTime() !== ini.getTime());
  for (const l of antigos) if (['enviado', 'pendente'].includes(l.status) && l.tipo !== 'sem_resposta') obsoletos.push({ evento: l.evento, tipo: l.tipo, inicio: l.inicio });
  const ja = new Set(doEvento.map(l => l.tipo));
  // ✔ no título que veio de uma confirmação do horário antigo (nenhum lembrete do horário novo ainda): não vale para o novo.
  const tituloVelho = ev.confirmado_titulo && !doEvento.length && antigos.some(l => l.status === 'confirmado');
  const confirmou = (ev.confirmado_titulo && !tituloVelho) || doEvento.some(l => l.status === 'confirmado');
  const desistiu = doEvento.some(l => l.status === 'nao_vai' || l.status === 'remarcar');
  // Confirmou pelo WhatsApp e o título ainda não tem o ✔: marca na agenda (a equipe vê quem confirmou).
  // 02/12 (Codex item 7.3): em modo_teste só mexe no título de evento de número de teste (a clínica de teste divide a
  // agenda com a demo; um evento de paciente de verdade nunca ganha nem perde o ✔ por causa de um teste).
  const podeMarcar = !cfg.modo_teste || ehTeste(ev.telefone);
  if (podeMarcar && doEvento.some(l => l.status === 'confirmado') && !ev.confirmado_titulo)
    marcar.push({ tipo_item: 'marcar', evento: ev.id, summary: ev.summary, novo_summary: '✔ ' + String(ev.summary || '').trim() });
  // ✔ velho: tira da agenda, para a equipe não achar que o horário novo está confirmado.
  else if (podeMarcar && tituloVelho)
    marcar.push({ tipo_item: 'marcar', evento: ev.id, summary: ev.summary, novo_summary: String(ev.summary || '').replace(/^\s*✔\s*/, '') });
  if (desistiu || pausados.has(ev.telefone) || parados.has(ev.telefone)) continue;
  const p = partes(ini);
  const nome = String(ev.nome || nomes[ev.telefone] || '').trim().split(/\s+/)[0] || '';
  const oi = nome ? 'Oi, ' + nome + '!' : 'Oi!';
  const falta = ini.getTime() - agora.getTime();
  const novo = (tipo, texto, extra) => ({ evento: ev.id, telefone: ev.telefone, inicio: ini.toISOString(), tipo, texto,
    status: 'pendente', teste: ehTeste(ev.telefone), ...(extra || {}) });
  if (permitido(agora)) {
    const v = vespera(ini);
    const vesperaAgora = !ja.has('vespera') && !!v && agora >= v && !mesmoDia(agora, ini) && falta > 2 * H;
    // Lembrete de 48 horas: retirado em 30/11/2026 (decisão da Erica). A véspera é o lembrete que pede confirmação e o de
    // 2 horas é só aviso. Linhas antigas com tipo '48h' na tabela continuam valendo como "já pediu confirmação".
    // Véspera: a partir das 18h do dia de envio anterior, até o fim desse dia (nunca no dia da consulta).
    if (vesperaAgora) {
      const quando = mesmoDia(new Date(agora.getTime() + 24 * H), ini) ? 'Amanhã' : (p.dow === 0 || p.dow === 6 ? 'No ' : 'Na ') + DIAS[p.dow];
      lote.push(novo('vespera', confirmou
        ? oi + ' Só lembrando: ' + quando.toLowerCase() + ', às ' + hora(p) + ', te esperamos aqui.'
        : oi + ' ' + quando + ', às ' + hora(p) + ', é a sua consulta' + (DENTISTA ? ' ' + DENTISTA : '') + '. Você confirma?'));
    }
    // 2 horas antes: só se as 2 horas antes caem dentro do horário de envio (consulta às 8h ou 9h fica sem este).
    const duas = new Date(ini.getTime() - 2 * H);
    if (!ja.has('2h') && permitido(duas) && agora >= duas && falta >= 45 * 60000) {
      const end = String(cfg.local || '').trim();
      lote.push(novo('2h', oi + ' Daqui a pouco, às ' + hora(p) + ', te esperamos ' + (end ? 'na ' + end.replace(/\.$/, '') : 'aqui na clínica') + '.'));
    }
    // Sem resposta até 2 horas antes: aviso para a equipe, uma vez só (só se algum lembrete pedindo confirmação já saiu).
    const pediu = doEvento.some(l => (l.tipo === '48h' || l.tipo === 'vespera') && !NAO_CHEGOU.includes(l.status));
    const limite = ultimoPermitidoAte(duas);
    if (!ja.has('sem_resposta') && !confirmou && pediu && limite && agora >= limite && !!cfg.aprovador) {
      const quem = (ev.nome || nomes[ev.telefone] || 'Paciente') + ' (' + ev.telefone + ')';
      lote.push(novo('sem_resposta', '*Consulta sem confirmação*\n' + quem + '\n' + DIAS[p.dow].replace(/^./, c => c.toUpperCase()) + ', '
        + dd(p.d) + '/' + dd(p.m) + ', às ' + hora(p) + '\nA __ASSISTENTE__ mandou o lembrete e o paciente não respondeu.',
        { para: String(cfg.aprovador).replace(/\D/g, '') }));
    }
  }
}
const saida = marcar.map(x => ({ json: x }));
if (obsoletos.length) saida.push({ json: { tipo_item: 'obsoleto', obsoletos } });
if (lote.length) saida.push({ json: { tipo_item: 'lote', lote: lote.slice(0, __MAX__) } });
return saida;
"""

LER_EVENTOS_JS = r"""
// Só eventos com hora marcada e "WhatsApp: <número>" na descrição. O número vira só dígitos.
// Codex 30/11 (item 10): a agenda vem em uma ou mais páginas do Google (todas as páginas são lidas).
const itens = $input.all().flatMap(it => (it.json && Array.isArray(it.json.items)) ? it.json.items : []);
// Codex 30/11 (item 7) e decisão da Erica de 02/12:
// - Com "+" e código do país (ex.: "+39 ..."): aceita número internacional (8 a 15 dígitos, padrão E.164).
//   "+55" segue a regra do Brasil. "00" no começo vale como "+".
// - Sem código do país: regra do Brasil (DDD + número, 10 ou 11 dígitos, ganha o 55; ou 55 + DDD + número).
// - O número fica na mesma linha de "WhatsApp:" (L09).
// - Dois números diferentes na descrição, ou um número que não dá para entender: o evento não recebe lembrete (ambíguo).
function normTel(mais, bruto) {
  let d = String(bruto || '').replace(/\D/g, '');
  if (!mais && d.startsWith('00')) { mais = true; d = d.slice(2); }
  if (mais && !d.startsWith('55')) return d.length >= 8 && d.length <= 15 && !d.startsWith('0') ? d : '';
  if (!mais && (d.length === 10 || d.length === 11)) d = '55' + d;
  return (d.length === 12 || d.length === 13) && d.startsWith('55') ? d : '';
}
const eventos = [];
for (const ev of itens) {
  if (ev.status === 'cancelled' || !ev.start || !ev.start.dateTime) continue;
  const desc = String(ev.description || '').replace(/<[^>]+>/g, ' ');
  const achados = [...desc.matchAll(/WhatsApp:[ \t]*(\+?)[ \t]*([\d(][\d \t().-]{0,23})/gi)];
  if (!achados.length) continue;
  const tels = achados.map(m => normTel(!!m[1], m[2]));
  if (tels.some(t => !t) || new Set(tels).size !== 1) continue;
  const tel = tels[0];
  const nome = (desc.match(/Paciente:\s*([^.\n]+)/i) || [, ''])[1].trim();
  const summary = String(ev.summary || '');
  eventos.push({ id: ev.id, telefone: tel, inicio: ev.start.dateTime, nome, summary, criado: ev.created || null,
    confirmado_titulo: /^\s*✔/.test(summary) });
}
return [{ json: { eventos, ids: eventos.map(e => e.id), tels: [...new Set(eventos.map(e => e.telefone))],
  agora_teste: $('Hora de mandar?').first().json.agora_teste || null } }];
"""

HORA_JS = r"""
// Roda só das 8h às 20h, de segunda a sábado (sem domingo e sem feriado), com os lembretes ligados no banco.
const TZ = '__FUSO__';
const REGRAS = __REGRAS__;
// Sábado só conta se a clínica abre no sábado (horario_atendimento; sem ele, os dias de avaliação da agenda).
const HORARIO = __HORARIO__;
const ABRE_SABADO = Object.keys(HORARIO).length ? !!HORARIO['6'] : (REGRAS.dias_semana || []).includes(6);
const c = $input.first().json || {};
const agora = new Date(c.agora_teste || Date.now());
const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', weekday: 'short', hourCycle: 'h23' }).formatToParts(agora).map(x => [x.type, x.value]));
const dow = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday);
const fs = REGRAS.feriados || [];
const fer = fs.includes(p.month + '-' + p.day) || fs.includes(p.year + '-' + p.month + '-' + p.day);
const dia = dow >= 1 && dow <= 6 && !fer && (dow !== 6 || ABRE_SABADO);
const rodar = c.ligado === 'sim' && dia && +p.hour >= 8 && +p.hour < 20;
return [{ json: { ...c, rodar } }];
"""

MONTAR_ENVIOS_JS = r"""
// Uma mensagem por linha registrada agora (o banco só devolve o que ainda não tinha saído).
// Codex 30/11 (problema 6): cada envio leva a chave do lembrete (evento, tipo, início); o Envio marca "enviado", "falha"
// ou "pausado" depois de tentar, e só então a fala entra na conversa da ficha.
return $input.all().filter(it => it.json && it.json.telefone).map(it => {
  const j = it.json;
  const lem = { lem_evento: j.evento, lem_tipo: j.tipo, lem_inicio: j.inicio };
  return j.tipo === 'sem_resposta'
    ? { json: { phone: j.para, ref: j.telefone, m1: j.texto, sem_digitar: true, teste: !!j.teste, ...lem } }
    : { json: { phone: j.telefone, m1: j.texto, teste: !!j.teste, ...lem } };
});
"""

REGISTRAR_SQL = r"""
-- Codex 30/11 (problema 6): registra como "pendente" (ainda não saiu). O Envio marca "enviado" (ou "aviso", no aviso à equipe),
-- "falha" ou "pausado" depois de tentar, e só no envio a fala entra na conversa e a ficha passa a esperar a resposta
-- (MARCAR_ENVIO_SQL). ON CONFLICT: o mesmo lembrete nunca é registrado duas vezes (nem tentado de novo às cegas).
WITH x AS (
  SELECT e->>'evento' AS evento, e->>'telefone' AS telefone, (e->>'inicio')::timestamptz AS inicio, e->>'tipo' AS tipo,
         e->>'texto' AS texto, coalesce(e->>'para', '') AS para, coalesce((e->>'teste')::boolean, false) AS teste
  FROM jsonb_array_elements($1::jsonb) e
), novos AS (
  INSERT INTO lembretes (evento, telefone, inicio, tipo, texto, status)
  SELECT evento, telefone, inicio, tipo, texto, 'pendente' FROM x
  ON CONFLICT (evento, tipo, inicio) DO NOTHING
  RETURNING evento, telefone, inicio, tipo, texto
)
SELECT n.evento, n.telefone, n.inicio, n.tipo, n.texto, x.para, x.teste
FROM novos n JOIN x ON x.evento = n.evento AND x.tipo = n.tipo AND x.inicio = n.inicio;
"""

# Usado pelo fluxo de Envio (gerar_fluxos.py), depois de cada tentativa. $1 evento, $2 tipo, $3 início, $4 resultado
# ('enviado', 'falha' ou 'pausado'). Mensagem que não é lembrete (sem evento) não muda nada. Devolve sempre uma linha.
MARCAR_ENVIO_SQL = r"""
WITH l AS (
  UPDATE lembretes SET status = CASE WHEN $4::text = 'enviado' AND tipo = 'sem_resposta' THEN 'aviso' ELSE $4::text END,
         enviado_em = now()
  WHERE $1::text <> '' AND evento = $1::text AND tipo = $2::text AND inicio = nullif($3::text, '')::timestamptz AND status = 'pendente'
  RETURNING evento, telefone, tipo, texto, status
), ficha AS (
  INSERT INTO pacientes (telefone, conversa, lembrete_evento, lembrete_em)
  SELECT telefone, '__ASSISTENTE__: ' || texto,
         CASE WHEN texto LIKE '%confirma?' THEN evento END, CASE WHEN texto LIKE '%confirma?' THEN now() END
  FROM l WHERE status = 'enviado'
  ON CONFLICT (telefone) DO UPDATE SET
    conversa = ltrim(right(pacientes.conversa || E'\n' || EXCLUDED.conversa, 11000), E'\n'),
    lembrete_evento = CASE WHEN EXCLUDED.conversa LIKE '%confirma?' THEN EXCLUDED.lembrete_evento ELSE pacientes.lembrete_evento END,
    lembrete_em = CASE WHEN EXCLUDED.conversa LIKE '%confirma?' THEN now() ELSE pacientes.lembrete_em END
  RETURNING telefone
)
SELECT (SELECT count(*) FROM l) AS lembretes, (SELECT count(*) FROM ficha) AS fichas;
"""

OBSOLETOS_SQL = r"""
-- Codex 30/11 (problema 4): o evento mudou de horário no Google; os lembretes do horário antigo param de esperar resposta.
UPDATE lembretes l SET status = 'obsoleto'
FROM jsonb_to_recordset($1::jsonb) AS o(evento text, tipo text, inicio timestamptz)
WHERE l.evento = o.evento AND l.tipo = o.tipo AND l.inicio = o.inicio AND l.status IN ('enviado', 'pendente')
RETURNING l.id;
"""

LER_ENVIADOS_SQL = r"""
SELECT coalesce((SELECT json_agg(l) FROM lembretes l
                 WHERE l.evento IN (SELECT jsonb_array_elements_text($1::jsonb))), '[]'::json) AS enviados,
       coalesce((SELECT json_object_agg(telefone, coalesce(nome_paciente, nome, '')) FROM pacientes
                 WHERE telefone IN (SELECT jsonb_array_elements_text($2::jsonb))), '{}'::json) AS nomes,
       coalesce((SELECT json_agg(telefone) FROM pacientes WHERE pausado_ate > now()
                 AND telefone IN (SELECT jsonb_array_elements_text($2::jsonb))), '[]'::json) AS pausados,
       coalesce((SELECT json_agg(DISTINCT telefone) FROM lembretes WHERE tipo = 'parar'
                 AND telefone IN (SELECT jsonb_array_elements_text($2::jsonb))), '[]'::json) AS parados;
"""

CONFIG_SQL = r"""
SELECT coalesce((SELECT valor FROM config WHERE chave = 'lembretes'), 'sim') AS ligado,
       coalesce((SELECT valor FROM config WHERE chave = 'prefixo_teste'), '') AS prefixo,
       coalesce((SELECT valor FROM config WHERE chave = 'local_avaliacao'), '') AS local,
       coalesce((SELECT valor FROM config WHERE chave = 'aprovador'), '') AS aprovador,
       coalesce((SELECT valor FROM config WHERE chave = 'modo_teste'), '1') <> '0' AS modo_teste;
"""


def montar(Fluxo, nome, wid, code, http, pg, se, escolha, cond, chamar_envio, gcal_eventos, regras, dentista, tz):
    """Devolve o fluxo "Lembretes" pronto (gerar_fluxos.py grava em gerados/<slug>/lembretes.json)."""
    L = Fluxo(nome, wid)
    com = ""
    if dentista:
        com = ("com o " if dentista.lower().startswith("dr.") or dentista.lower().startswith("dr ") else "com a ") + dentista
    trocas = {"__REGRAS__": json.dumps(regras, ensure_ascii=False), "__COM_DENTISTA__": com.replace("'", "’"),
              "__MAX__": str(MAX_POR_RODADA)}

    def t(s):
        for k, v in trocas.items():
            s = s.replace(k, v)
        return s
    L.add("A cada 30 minutos", "n8n-nodes-base.scheduleTrigger", 1.2,
          {"rule": {"interval": [{"field": "minutes", "minutesInterval": 30}]}}, (0, 0))
    pg(L, "Ler a config dos lembretes", CONFIG_SQL, None, (220, 0))
    code(L, "Hora de mandar?", t(HORA_JS), (440, 0))
    se(L, "Rodar agora?", cond("={{ $json.rodar }}", "true", typ="boolean"), (660, 0))
    agora = "new Date().toISOString()"
    # Codex 30/11 (item 10): 5 dias (120 h, decisão da Erica de 02/12), para enxergar a véspera de uma consulta de segunda
    # depois de feriado na sexta (até 88 h antes), e todas as páginas do Google (nextPageToken), não só a primeira.
    ate = "new Date(Date.now() + 120 * 3600000).toISOString()"
    http(L, "Ler a agenda (5 dias)", "GET",
         "=" + gcal_eventos + "?singleEvents=true&orderBy=startTime&maxResults=2500&timeMin={{ encodeURIComponent(" + agora
         + ") }}&timeMax={{ encodeURIComponent(" + ate + ") }}", (880, 0), cred="google", timeout=30000)
    L.nodes[-1]["parameters"]["options"]["pagination"] = {"pagination": {
        "paginationMode": "updateAParameterInEachRequest",
        "parameters": {"parameters": [{"type": "qs", "name": "pageToken", "value": "={{ $response.body.nextPageToken }}"}]},
        "paginationCompleteWhen": "other", "completeExpression": "={{ !$response.body.nextPageToken }}",
        "limitPagesFetched": True, "maxRequests": 10}}
    code(L, "Ler os eventos", LER_EVENTOS_JS, (1100, 0))
    pg(L, "Ler lembretes já enviados", LER_ENVIADOS_SQL, "[ JSON.stringify($json.ids), JSON.stringify($json.tels) ]", (1320, 0))
    code(L, "Escolher lembretes", t(ESCOLHER_JS), (1540, 0))
    escolha(L, "Enviar ou marcar?", "tipo_item", ["lote", "marcar", "obsoleto"], (1760, 0))
    pg(L, "Registrar os lembretes (sem repetir)", REGISTRAR_SQL, "[ JSON.stringify($json.lote) ]", (1980, -100))
    code(L, "Montar os envios dos lembretes", MONTAR_ENVIOS_JS, (2200, -100))
    # Número de teste e número real nunca no mesmo lote: o Envio manda o lote inteiro para saidas_teste se houver um de teste.
    se(L, "Número de teste?", cond("={{ $json.teste }}", "true", typ="boolean"), (2420, -100))
    chamar_envio(L, "Enviar lembretes de teste", (2640, -200))
    chamar_envio(L, "Enviar lembretes", (2640, 0))
    http(L, "Marcar confirmado na agenda", "PATCH", "=" + gcal_eventos + "/{{ $json.evento }}", (1980, 200), cred="google",
         timeout=30000, body_expr="{ summary: $json.novo_summary }", onError="continueRegularOutput")
    pg(L, "Fechar lembretes do horário antigo", OBSOLETOS_SQL, "[ JSON.stringify($json.obsoletos) ]", (1980, 400),
       onError="continueRegularOutput")
    for a, b, o in (("A cada 30 minutos", "Ler a config dos lembretes", 0), ("Ler a config dos lembretes", "Hora de mandar?", 0),
                    ("Hora de mandar?", "Rodar agora?", 0), ("Rodar agora?", "Ler a agenda (5 dias)", 0),
                    ("Ler a agenda (5 dias)", "Ler os eventos", 0), ("Ler os eventos", "Ler lembretes já enviados", 0),
                    ("Ler lembretes já enviados", "Escolher lembretes", 0), ("Escolher lembretes", "Enviar ou marcar?", 0),
                    ("Enviar ou marcar?", "Registrar os lembretes (sem repetir)", 0), ("Enviar ou marcar?", "Marcar confirmado na agenda", 1),
                    ("Enviar ou marcar?", "Fechar lembretes do horário antigo", 2),
                    ("Registrar os lembretes (sem repetir)", "Montar os envios dos lembretes", 0),
                    ("Montar os envios dos lembretes", "Número de teste?", 0),
                    ("Número de teste?", "Enviar lembretes de teste", 0), ("Número de teste?", "Enviar lembretes", 1)):
        L.link(a, b, out=o)
    return L
