# Gera os fluxos de atendimento de UMA clínica para o n8n (importar com "n8n import:workflow").
# Uso: python gerar_fluxos.py <slug>   (lê clientes/<slug>/clinica.json; sem slug, usa clinica-demo)
# Saída: gerados/<slug>/envio.json e gerados/<slug>/atendimento.json (fora do Git: contêm o caminho secreto).
# Nenhuma chave aqui nem no clinica.json: os fluxos apontam para credenciais já criadas no n8n (só o id).
# Cada clínica tem os próprios fluxos, o próprio banco e as próprias credenciais (Whapi, Google, Postgres).
import json, uuid, pathlib, sys, urllib.parse

PASTA = pathlib.Path(__file__).parent
RAIZ = PASTA.parent.parent
SLUG = sys.argv[1] if len(sys.argv) > 1 else "clinica-demo"
_ARQ = RAIZ / "clientes" / SLUG / "clinica.json"
if not _ARQ.exists():
    sys.exit("Não achei " + str(_ARQ) + ". Copie clientes/_modelo/clinica.json para a pasta da clínica e preencha.")
CLI = json.loads(_ARQ.read_text(encoding="utf-8"))
if CLI.get("slug") != SLUG:
    sys.exit("O campo slug de " + str(_ARQ) + " precisa ser '" + SLUG + "' (igual ao nome da pasta).")

def _faltando(o, caminho=""):
    if isinstance(o, dict):
        return [x for k, v in o.items() if not k.startswith("_") for x in _faltando(v, caminho + "." + k)]
    if isinstance(o, str) and caminho.endswith(".numeros_keshion"):
        return ["numeros_keshion"] if "PREENCHER" in o else []   # vazio é o certo em clínica real (C7, 19/11)
    return [caminho[1:]] if isinstance(o, str) and ("PREENCHER" in o or not o.strip()) else []
if _faltando(CLI):
    sys.exit("Ainda falta preencher em " + str(_ARQ) + ": " + ", ".join(_faltando(CLI)))
CRED = {k: {v["tipo"]: {"id": v["id"], "name": v["nome"]}} for k, v in CLI["credenciais_n8n"].items()}
for _k in ("anthropic", "openai", "whapi", "google", "pg"):
    if _k not in CRED:
        sys.exit("Falta a credencial '" + _k + "' em credenciais_n8n de " + str(_ARQ) + ".")
ID_ENVIO = CLI["fluxos"]["id_envio"]
ID_ATEND = CLI["fluxos"]["id_atendimento"]
# Lembretes de consulta (30/11, parte 5 do Pacote antes do piloto): fluxo próprio, só quando ligado no clinica.json.
# Codex 30/11 (item 8): só booleano de verdade (a palavra "false" entre aspas seria lida como ligado).
_lig = (CLI.get("lembretes") or {}).get("ligado", False)
if not isinstance(_lig, bool):
    sys.exit("lembretes.ligado precisa ser true ou false (sem aspas) em clientes/" + SLUG + "/clinica.json")
LEMBRETES = _lig
ID_LEMBRETES = CLI["fluxos"].get("id_lembretes") or ""
SEMENTE_WEBHOOK = CLI["fluxos"].get("semente_webhook") or (SLUG + "-webhook")
# O caminho do webhook funciona como senha: fica só em segredos.local.json (fora do Git), uma entrada por clínica.
_SEG = PASTA / "segredos.local.json"
_seg = json.loads(_SEG.read_text(encoding="utf-8")) if _SEG.exists() else {}
WEBHOOK_PATH = (_seg.get(SLUG) or {}).get("webhook_path")
if not WEBHOOK_PATH:
    sys.exit("Falta o caminho do webhook de '" + SLUG + "' em tecnico/n8n/segredos.local.json "
             "(formato {\"" + SLUG + "\": {\"webhook_path\": \"...\"}}, fora do Git).")
BASE_URL = CLI["servidor"].rstrip("/")             # trocar quando o domínio keshion.com entrar
CANAL_WHAPI = CLI["whapi"]["canal"]                # só aceita mensagens deste canal
# Alerta de falha do WhatsApp: só para a Keshion, sem texto do paciente, pelo canal da Keshion (decisão 17/11).
_ALERTA = json.loads((PASTA / "alerta-keshion.json").read_text(encoding="utf-8"))
AVISO_FALHA_ENVIO = _ALERTA["numero"]
CRED["alerta"] = {_ALERTA["whapi"]["tipo"]: {"id": _ALERTA["whapi"]["id"], "name": _ALERTA["whapi"]["nome"]}}
TZ = CLI["fuso"]
CIDADE = CLI["cidade"]
ASSISTENTE = CLI["nome_assistente"]
CALENDARIO = CLI["agenda"].get("calendario") or "primary"
DURACAO_MS = int(CLI["duracao_avaliacao_min"]) * 60000
# Regras da agenda que o próprio fluxo confere antes de criar ou mudar um evento (revisão Codex 17/11).
REGRAS_AGENDA = CLI["agenda"].get("regras")
if not REGRAS_AGENDA:
    sys.exit("Falta agenda.regras em " + str(_ARQ) + " (dias_semana, horarios, antecedencia_max_dias, bloqueios, feriados).")

# ---------- validações (revisão Codex 17/11: uma cópia mal feita não pode sobrescrever outra clínica) ----------
import re
_erros = []
for _campo, _valor in (("nome_assistente", ASSISTENTE), ("cidade", CIDADE), ("whapi.canal", CANAL_WHAPI),
                       ("fuso", TZ), ("agenda.calendario", CALENDARIO)):
    if re.search(r"['\"\\`$\n\r{}]", _valor):   # vão para dentro de código JavaScript e SQL
        _erros.append(_campo + " não pode ter aspas, crase, barra invertida, cifrão, chaves ou quebra de linha")
if not re.fullmatch(r"[A-Za-z]+(/[A-Za-z_+-]+)+", TZ):
    _erros.append("fuso precisa ser um fuso IANA, ex.: America/Sao_Paulo")
if not (15 <= DURACAO_MS // 60000 <= 240):
    _erros.append("duracao_avaliacao_min precisa estar entre 15 e 240")
for _campo in ("id_atendimento", "id_envio"):
    if not re.fullmatch(r"[A-Za-z0-9]{16}", CLI["fluxos"][_campo]):
        _erros.append("fluxos." + _campo + " precisa ter exatamente 16 letras ou números")
_r = REGRAS_AGENDA
if not (isinstance(_r.get("dias_semana"), list) and _r["dias_semana"] and all(isinstance(x, int) and 0 <= x <= 6 for x in _r["dias_semana"])):
    _erros.append("agenda.regras.dias_semana precisa ser uma lista de 0 a 6 (0 = domingo)")
if not (isinstance(_r.get("horarios"), list) and _r["horarios"] and all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(x)) for x in _r["horarios"])):
    _erros.append("agenda.regras.horarios precisa ser uma lista como [\"09:00\", \"14:00\"]")
if not (isinstance(_r.get("antecedencia_max_dias"), int) and 1 <= _r["antecedencia_max_dias"] <= 365):
    _erros.append("agenda.regras.antecedencia_max_dias precisa ser um número de 1 a 365")
if not isinstance(_r.get("antecedencia_min_minutos"), int):
    _erros.append("agenda.regras.antecedencia_min_minutos precisa ser um número")
if not all(re.fullmatch(r"(\d{4}-)?\d\d-\d\d", str(x)) for x in _r.get("feriados", [])):
    _erros.append("agenda.regras.feriados precisa ter itens MM-DD ou AAAA-MM-DD")
if not all(re.fullmatch(r"\d\d-\d\d", str(b.get("de"))) and re.fullmatch(r"\d\d-\d\d", str(b.get("ate"))) for b in _r.get("bloqueios", [])):
    _erros.append("agenda.regras.bloqueios precisa ter itens {\"de\": \"MM-DD\", \"ate\": \"MM-DD\"}")
if ID_ATEND == ID_ENVIO:
    _erros.append("id_atendimento e id_envio precisam ser diferentes")
if LEMBRETES and (not re.fullmatch(r"[A-Za-z0-9]{16}", ID_LEMBRETES) or ID_LEMBRETES in (ID_ATEND, ID_ENVIO)):
    _erros.append("fluxos.id_lembretes precisa ter exatamente 16 letras ou números, diferente dos outros dois (lembretes ligados)")
if not re.fullmatch(r"\d{10,15}", AVISO_FALHA_ENVIO):
    _erros.append("numero em alerta-keshion.json precisa ser só números, com o código do país")
if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", SLUG):
    _erros.append("o slug precisa ter só letras minúsculas, números e -")
if not re.fullmatch(r"[A-Za-z0-9_-]{16,}", WEBHOOK_PATH):
    _erros.append("o caminho do webhook em segredos.local.json precisa ter 16 ou mais letras, números, - ou _")
# Nada pode coincidir com outra clínica, salvo credenciais declaradas em "compartilha_para_teste" (clínica de teste).
_meu = CLI.get("compartilha_para_teste") or []
for _outra in sorted((RAIZ / "clientes").glob("*/clinica.json")):
    o = json.loads(_outra.read_text(encoding="utf-8"))
    os_ = o.get("slug")
    if os_ == SLUG or os_ is None or "PREENCHER" in str(os_):
        continue
    def _igual(rotulo, a, b):
        if a and b and a == b and "PREENCHER" not in str(a):
            _erros.append(rotulo + " igual ao de " + os_ + " (" + str(_outra.relative_to(RAIZ)) + ")")
    _ids_outra = {o["fluxos"].get("id_atendimento"), o["fluxos"].get("id_envio"), o["fluxos"].get("id_lembretes")} - {None, ""}
    for _id in (ID_ATEND, ID_ENVIO) + ((ID_LEMBRETES,) if LEMBRETES else ()):
        if _id in _ids_outra:
            _erros.append("id de fluxo " + _id + " já é usado por " + os_)
    _igual("semente_webhook", SEMENTE_WEBHOOK, o["fluxos"].get("semente_webhook") or (os_ + "-webhook"))
    _igual("caminho do webhook", WEBHOOK_PATH, (_seg.get(os_) or {}).get("webhook_path"))
    _igual("whapi.canal", CANAL_WHAPI, o["whapi"].get("canal"))
    _igual("banco", CLI["banco"], o.get("banco"))
    _compartilha = set(_meu) | set(o.get("compartilha_para_teste") or [])
    for _k in ("whapi", "google", "pg"):
        if _k in _compartilha:
            continue
        _igual("credencial " + _k, CLI["credenciais_n8n"][_k]["id"], o["credenciais_n8n"].get(_k, {}).get("id"))
if "pg" in _meu:
    _erros.append("o banco (credencial pg) nunca pode ser compartilhado, nem em teste")
# Modos por horário (22/11): no_horario e fora_do_horario = sim (responde sozinha), copiloto (o dentista aprova antes) ou
# nao (fica quieta; a equipe responde). Ausente = sim. Com algum modo diferente de sim, o horário de atendimento é obrigatório.
_cfg = CLI.get("config_no_banco") or {}
_modos = {k: str(_cfg.get(k, "sim")) for k in ("no_horario", "fora_do_horario")}
for _k, _v in _modos.items():
    if _v not in ("sim", "copiloto", "nao"):
        _erros.append("config_no_banco." + _k + " precisa ser \"sim\", \"copiloto\" ou \"nao\"")
HORARIO = CLI.get("horario_atendimento") or {}
if any(v != "sim" for v in _modos.values()) and not HORARIO:
    _erros.append("falta horario_atendimento (ex.: {\"1\": [\"08:00\", \"19:00\"]}): é obrigatório quando no_horario ou fora_do_horario não é \"sim\"")
_HM = r"([01]\d|2[0-3]):[0-5]\d"
for _dia, _turnos in HORARIO.items():
    if _dia.startswith("_"):
        continue
    _lista = [_turnos] if isinstance(_turnos, list) and _turnos and isinstance(_turnos[0], str) else _turnos
    if not re.fullmatch(r"[0-6]", _dia) or not isinstance(_lista, list) or not _lista or not all(
            isinstance(t, list) and len(t) == 2 and all(re.fullmatch(_HM, str(x)) for x in t) and t[0] < t[1] for t in _lista):
        _erros.append("horario_atendimento." + _dia + " precisa ser [\"08:00\", \"19:00\"] ou [[\"08:00\", \"12:00\"], [\"14:00\", \"19:00\"]] (dia de 0 a 6)")
HORARIO = {k: ([v] if isinstance(v, list) and v and isinstance(v[0], str) else v) for k, v in HORARIO.items() if not k.startswith("_")}
if _erros:
    sys.exit("clinica.json de " + SLUG + " recusado:\n- " + "\n- ".join(_erros))

GCAL = "https://www.googleapis.com/calendar/v3"
GCAL_EVENTOS = GCAL + "/calendars/" + urllib.parse.quote(CALENDARIO, safe="@") + "/events"
# Trocas feitas em todo código JavaScript e texto dos nós (nada de nome de clínica escrito à mão).
# 30/11 (Pacote antes do piloto): nome da dentista nas respostas fixas de dor ("Dra. Suzana"). Vazio: "a nossa equipe".
DENTISTA = str(CLI.get("dentista") or "").strip()
PARA_DENTISTA = ("para o " if re.match(r"(?i)dr\.?\s", DENTISTA) else "para a ") + DENTISTA if DENTISTA else "para a nossa equipe"


def texto_seguro(v):
    # Codex 30/11 (problema 14): nomes entram dentro de textos entre aspas simples no JavaScript e no SQL dos fluxos.
    # "Dr. D'Ávila" quebrava o código: o apóstrofo vira o tipográfico (’) e barra invertida e quebra de linha saem.
    return re.sub(r"[\\\r\n`]", " ", str(v)).replace("'", "’")


PARA_DENTISTA = texto_seguro(PARA_DENTISTA)
CIDADE = texto_seguro(CIDADE)
ASSISTENTE = texto_seguro(ASSISTENTE)
TROCAS = {"__FUSO__": TZ, "__PARA_DENTISTA__": PARA_DENTISTA, "__CIDADE__": CIDADE, "__ASSISTENTE__": ASSISTENTE, "__CALENDARIO__": CALENDARIO,
          "__DURACAO_MS__": str(DURACAO_MS), "__CANAL__": CANAL_WHAPI,
          "__REGRAS__": json.dumps(REGRAS_AGENDA, ensure_ascii=False),
          "__HORARIO__": json.dumps(HORARIO, ensure_ascii=False)}


def trocar(s):
    if isinstance(s, str):
        for k, v in TROCAS.items():
            s = s.replace(k, v)
        return s
    if isinstance(s, dict):
        return {k: trocar(v) for k, v in s.items()}
    if isinstance(s, list):
        return [trocar(v) for v in s]
    return s


class Fluxo:
    def __init__(self, nome, wid):
        self.nome, self.wid, self.nodes, self.conns = nome, wid, [], {}

    def add(self, name, typ, ver, params, pos, **extra):
        n = {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, self.wid + name)), "name": name,
             "type": typ, "typeVersion": ver, "position": list(pos), "parameters": trocar(params)}
        n.update(extra)
        self.nodes.append(n)
        return name

    def link(self, a, b, out=0, inp=0):
        outs = self.conns.setdefault(a, {}).setdefault("main", [])
        while len(outs) <= out:
            outs.append([])
        outs[out].append({"node": b, "type": "main", "index": inp})

    def json(self):
        return {"id": self.wid, "name": self.nome, "nodes": self.nodes, "connections": self.conns,
                "active": False, "pinData": {},
                "settings": {"executionOrder": "v1", "timezone": TZ, "saveManualExecutions": True,
                             "callerPolicy": "workflowsFromSameOwner"}}


# ---------- ajudantes de nós ----------
def code(f, name, js, pos, **kw):
    return f.add(name, "n8n-nodes-base.code", 2, {"jsCode": js.strip()}, pos, **kw)


def pg(f, name, sql, params_expr, pos, **kw):
    p = {"operation": "executeQuery", "query": sql.strip(), "options": {}}
    if params_expr:
        p["options"]["queryReplacement"] = "={{ " + params_expr + " }}"
    return f.add(name, "n8n-nodes-base.postgres", 2.5, p, pos, credentials=CRED["pg"], **kw)


def http(f, name, method, url, pos, cred=None, body_expr=None, headers=None, file_out=False, timeout=120000, **kw):
    p = {"method": method, "url": url, "options": {"timeout": timeout}}
    if cred:
        ctype = list(CRED[cred].keys())[0]
        if ctype == "httpHeaderAuth":
            p.update({"authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth"})
        else:
            p.update({"authentication": "predefinedCredentialType", "nodeCredentialType": ctype})
        kw["credentials"] = CRED[cred]
    if headers:
        p["sendHeaders"] = True
        p["headerParameters"] = {"parameters": [{"name": k, "value": v} for k, v in headers.items()]}
    if body_expr:
        p.update({"sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify(" + body_expr + ") }}"})
    if file_out:
        p["options"]["response"] = {"response": {"responseFormat": "file"}}
    return f.add(name, "n8n-nodes-base.httpRequest", 4.2, p, pos, **kw)


def cond(left, op, right=None, typ="string"):
    c = {"id": str(uuid.uuid4()), "leftValue": left, "operator": {"type": typ, "operation": op}}
    if right is not None:
        c["rightValue"] = right
    if op in ("true", "false", "exists", "notExists", "empty", "notEmpty"):
        c["operator"]["singleValue"] = True
    return c


def condicoes(*cs):
    return {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
            "conditions": list(cs), "combinator": "and"}


def se(f, name, c, pos):
    return f.add(name, "n8n-nodes-base.if", 2.2, {"conditions": condicoes(c), "options": {}}, pos)


def escolha(f, name, campo, valores, pos):
    regras = [{"conditions": condicoes(cond("={{ $json." + campo + " }}", "equals", v)),
               "renameOutput": True, "outputKey": v} for v in valores]
    return f.add(name, "n8n-nodes-base.switch", 3.2, {"rules": {"values": regras}, "options": {}}, pos)


def espera(f, name, amount_expr, pos):
    return f.add(name, "n8n-nodes-base.wait", 1.1, {"amount": amount_expr, "unit": "seconds"}, pos,
                 webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, f.wid + name + "wh")))


def chamar_envio(f, name, pos):
    return f.add(name, "n8n-nodes-base.executeWorkflow", 1.2, {
        "workflowId": {"__rl": True, "value": ID_ENVIO, "mode": "id"},
        "options": {"waitForSubWorkflow": False}}, pos)


# =====================================================================
# FLUXO 1: Envio (antigo 1D). Recebe itens {phone, m1, m2, m3, sem_digitar}.
# =====================================================================
E = Fluxo(ASSISTENTE + " · Envio (até 3 mensagens)" + ("" if SLUG == "clinica-demo" else " · " + SLUG), ID_ENVIO)
E.add("Recebe pedido de envio", "n8n-nodes-base.executeWorkflowTrigger", 1.1,
      {"inputSource": "passthrough"}, (0, 0))
pg(E, "Modo teste?", "SELECT coalesce((SELECT valor FROM config WHERE chave = 'modo_teste'), '1') <> '0' AS teste, "
   "coalesce((SELECT valor FROM config WHERE chave = 'prefixo_teste'), '') AS prefixo;",
   None, (220, 0), executeOnce=True)
code(E, "Montar mensagens", r"""
// Teste quando o modo teste geral está ligado OU quando o pedido envolve um número de teste
// (prefixo em config.prefixo_teste). Nesse caso o lote inteiro, inclusive os avisos para a
// equipe, vai para a tabela saidas_teste e nada sai pelo WhatsApp.
const cfg = $('Modo teste?').first().json;
const pedidos = $('Recebe pedido de envio').all();
const prefixo = String(cfg.prefixo || '').trim();
// "ref" (copiloto, 22/11): telefone da paciente a que um pedido de aprovação se refere; paciente de teste = lote de teste.
const loteTeste = !!prefixo && pedidos.some(it => [it.json.phone, it.json.ref].some(x => String(x || '').replace(/\D/g, '').startsWith(prefixo)));
const teste = !!cfg.teste || loteTeste;
const saida = [];
for (const it of pedidos) {
  const j = it.json;
  const phone = String(j.phone || '').replace(/\D/g, '');
  if (!phone) continue;   // proteção: sem telefone não envia nada
  const ms = [j.m1, j.m2, j.m3].map(x => (x == null ? '' : String(x)).trim()).filter(Boolean);
  ms.forEach((body, i) => {
    const typing = j.sem_digitar ? 1 : Math.min(50, Math.max(4, Math.round(body.length / 4)));
    // Lembrete (Codex 30/11, problema 6): a chave do lembrete vai na última mensagem, para o Envio marcar o resultado.
    const lem = i === ms.length - 1 && j.lem_evento ? { lem_evento: String(j.lem_evento), lem_tipo: String(j.lem_tipo || ''), lem_inicio: String(j.lem_inicio || '') } : {};
    saida.push({ json: { to: phone, body, typing_time: typing,
      espera: i < ms.length - 1 ? typing + 1 : 1, teste, ...lem } });
  });
}
return saida;
""", (440, 0))
E.add("Uma por vez", "n8n-nodes-base.splitInBatches", 3, {"batchSize": 1, "options": {}}, (660, 0))
# C4 (19/11): a Dra. pode assumir pelo celular com mensagens da assistente já na fila. Antes de CADA mensagem
# para a paciente, relê a pausa no banco; pausada = descarta (avisos para a equipe não estão na tabela de pacientes e seguem).
pg(E, "Ler a pausa agora", r"""
SELECT $1::text AS "to", $2::text AS body, $3::int AS typing_time, $4::int AS espera, $5::boolean AS teste,
       coalesce((SELECT pausado_ate > now() FROM pacientes WHERE telefone = $1::text), false) AS pausada;
""", "[ $json.to, $json.body, $json.typing_time, $json.espera, $json.teste ]", (770, 0))
se(E, "Paciente pausada?", cond("={{ $json.pausada }}", "true", typ="boolean"), (880, 150))
se(E, "Modo teste ligado?", cond("={{ $json.teste }}", "true", typ="boolean"), (990, 0))
pg(E, "Guardar saída de teste", "INSERT INTO saidas_teste (telefone, texto) VALUES ($1, $2);",
   "[ $json.to, $json.body ]", (1100, -200))
http(E, "Enviar pelo WhatsApp (digitando)", "POST", "https://gate.whapi.cloud/messages/text", (1100, 100),
     cred="whapi", body_expr="{ to: $json.to, body: $json.body, typing_time: $json.typing_time }",
     onError="continueErrorOutput")
http(E, "Avisar a Keshion da falha", "POST", "https://gate.whapi.cloud/messages/text", (1340, 300),
     cred="alerta", onError="continueRegularOutput",
     body_expr="{ to: '" + AVISO_FALHA_ENVIO + "', typing_time: 1, body: '⚠️ Aviso Keshion (" + SLUG + "): uma mensagem da __ASSISTENTE__ para a paciente não saiu pelo WhatsApp da clínica. Código do erro: ' + String(($json.error && ($json.error.httpCode || $json.error.code || $json.error.name)) || 'sem código').replace(/[^A-Za-z0-9_.-]/g, '').slice(0, 30) + '. Execução: ' + $execution.id + '.' }")
espera(E, "Esperar a mensagem sair", "={{ $('Uma por vez').item.json.espera }}", (1580, 0))

if LEMBRETES:
    # Codex 30/11 (problema 6): depois de cada tentativa, o lembrete sai de "pendente" para "enviado" (ou "aviso"), "falha" ou
    # "pausado"; só no "enviado" a fala entra na conversa e a ficha passa a esperar a resposta. Mensagem comum: não muda nada.
    import lembretes as _lem
    _chave = ("$('Uma por vez').item.json.lem_evento || '', $('Uma por vez').item.json.lem_tipo || '', "
              "$('Uma por vez').item.json.lem_inicio || ''")
    pg(E, "Lembrete: marcar enviado", _lem.MARCAR_ENVIO_SQL, "[ " + _chave + ", 'enviado' ]", (1340, -50), onError="continueRegularOutput")
    pg(E, "Lembrete: marcar falha", _lem.MARCAR_ENVIO_SQL, "[ " + _chave + ", 'falha' ]", (1460, 300), onError="continueRegularOutput")
    pg(E, "Lembrete: marcar pausado", _lem.MARCAR_ENVIO_SQL, "[ " + _chave + ", 'pausado' ]", (990, 300), onError="continueRegularOutput")

E.link("Recebe pedido de envio", "Modo teste?")
E.link("Modo teste?", "Montar mensagens")
E.link("Montar mensagens", "Uma por vez")
E.link("Uma por vez", "Ler a pausa agora", out=1)
E.link("Ler a pausa agora", "Paciente pausada?")
if LEMBRETES:
    E.link("Paciente pausada?", "Lembrete: marcar pausado", out=0)   # pausada: descarta esta mensagem e passa à próxima
    E.link("Lembrete: marcar pausado", "Uma por vez")
else:
    E.link("Paciente pausada?", "Uma por vez", out=0)      # pausada: descarta esta mensagem e passa à próxima
E.link("Paciente pausada?", "Modo teste ligado?", out=1)
E.link("Modo teste ligado?", "Guardar saída de teste", out=0)
E.link("Modo teste ligado?", "Enviar pelo WhatsApp (digitando)", out=1)
_ok = "Lembrete: marcar enviado" if LEMBRETES else "Esperar a mensagem sair"
_falha = "Lembrete: marcar falha" if LEMBRETES else "Esperar a mensagem sair"
E.link("Guardar saída de teste", _ok)
E.link("Enviar pelo WhatsApp (digitando)", _ok, out=0)
E.link("Enviar pelo WhatsApp (digitando)", "Avisar a Keshion da falha", out=1)
E.link("Avisar a Keshion da falha", _falha)
if LEMBRETES:
    E.link("Lembrete: marcar enviado", "Esperar a mensagem sair")
    E.link("Lembrete: marcar falha", "Esperar a mensagem sair")
E.link("Esperar a mensagem sair", "Uma por vez")

# Trecho comum (Pacote A, 18/11; só português desde 25/11): frases fixas e palavras de urgência.
# Entra no começo dos nós "Decidir a ação", "Falha técnica: avisar" e "Resultado · ...".
COMUM_JS = r"""
const norm = x => String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
// Urgência: sempre gera aviso novo para a equipe (nunca fica escondida como "complemento").
// Pacote E (25/11, Codex item 1): engolir, respirar, falta de ar e abrir a boca também.
const URGENCIA = /(nao )?(consigo|consegue|conseguindo|dificuldade (para|de|pra|em)|dif[ií]cil|doi (para|pra|ao)) (engolir|respirar|abrir a boca)|falta de ar|sem ar\b|garganta (fechando|inchad)|sangr|bleed|inchad|inchac|swell|hinchad|hinchaz|febre|fever|fiebre|dor (muito )?forte|muita dor|dor insuport|severe pain|lot of pain|mucho dolor|dolor (muy )?fuerte|\bpus\b|desmai|fainted|passed out/;
// C3 (19/11): urgência vale para qualquer ação da IA e também para pergunta ("estou sangrando, o que faço?"),
// mas não quando há negação ("não estou com febre", "no tengo fiebre", "I don't have a fever") nem quando é só dúvida
// geral ("clareamento faz a gengiva sangrar?": sem relato em primeira pessoa e sem "o que faço").
const NEGACAO = /(?:^|\s)(?:nao|nunca|sem|nem|ni|not|never|without|(?:do|does|did|have|has|is|are|was|were)n'?t|no(?=\s+(?:tengo|tiene|tienes|estoy|esta|hay|siento|he|ha|presento|fever|bleeding|swelling|pus|pain|signs?)))(?:\s+[a-z']+){0,3}\s*$/;
const RELATO = /\b(estou|estoy|minha|meu|meus|minhas|comecei|comecou|ficou|fiquei|agora|ontem|desde|i'?m|i am|i have|i'?ve|i got|i fainted|my|started|now|since|tengo|mi|mis|empece|empezo|ahora|hace)\b|\b(to|ta|esta) (com|sangr\w*|inchad\w*|sentindo)\b|\bconsigo\b|\bfalta de ar\b/;
const PEDE_AJUDA = /o que (eu )?faco|what (should )?i do|que hago|que debo hacer|help|ajuda|ayuda/;
function ehUrgente(texto) {
  const t = norm(texto);
  let achou = false;
  for (const m of t.matchAll(new RegExp(URGENCIA.source, 'g'))) {
    const antes = t.slice(0, m.index).split(/[.!?;,\n]|\b(?:mas|pero|but|porem|embora)\b/).pop();
    if (!NEGACAO.test(antes)) { achou = true; break; }
  }
  if (!achou) return false;
  return !t.includes('?') || RELATO.test(t) || PEDE_AJUDA.test(t);
}
const FRASES = {
  pt: { espera: 'Só um instante, vou verificar aqui e já te retorno.',
    ja_marcada: t => ['Vi aqui que você já tem uma avaliação marcada para ' + t + '.', 'Prefere manter esse horário ou trocar por outro?'],
    sem_avaliacao: 'Vou verificar aqui a sua avaliação e já te retorno.',
    sem_agenda: 'Vou conferir a agenda aqui e já te retorno com os horários.',
    ocupado: 'Sinto muito, esse horário acabou de ser preenchido.',
    invalido: 'Esse horário não está disponível para avaliação.',
    outras: 'Quer que eu veja outras opções para você?',
    formato: 'Não consegui identificar a data certinho.',
    formato2: 'Me confirma o dia e o mês, por exemplo 19/11, e o horário?',
    equipe: 'Vou pedir para a equipe confirmar esse horário com você e já te retorno.',
    dados: ['Para confirmar, me passa seu nome completo e um telefone de contato?', 'Pode ser este mesmo número.'],
    conf_cancelar: t => 'Só para confirmar: você quer cancelar a sua avaliação de ' + t + ', certo?',
    mantida: t => 'Combinado, sua avaliação de ' + t + ' continua marcada.',
    conf_cancelar_curta: t => 'E sobre a sua avaliação de ' + t + ': posso cancelar?',
    equipe_cancelar: 'Vou pedir para a equipe confirmar o cancelamento com você por aqui, tá bom?',
    // Pacote E (26/11): depois de passar para a equipe, a assistente não volta a perguntar (Júlia em loop em 25/11).
    equipe_cancelar_ja: 'A equipe já está vendo o seu cancelamento e confirma com você por aqui, tá bom?',
    cancelada: t => 'Pronto, a avaliação de ' + t + ' foi cancelada. Quer que eu veja outro horário para você?',
    remarcar: 'Claro, a gente pode remarcar em vez de cancelar. Quer que eu veja outros horários para você?',
    // Pacote E (26/11): resposta fixa SEMPRE que a barreira de urgência atua (em 25/11 a IA escreveu o próprio texto e prometeu
    // encaixe no mesmo dia com a Dra. já fora). Sem promessa de horário nem de quem vai atender.
    // 30/11 (decisão de 26/11): sem "melhore logo" e sem encaixe; a mensagem vai para a dentista.
    urgencia: 'Puxa, sinto muito. Vou passar sua mensagem __PARA_DENTISTA__ agora. Se piorar, procure um pronto atendimento.',
    urgencia_grave: 'Puxa, sinto muito. Com esse sintoma, procure agora um pronto-socorro ou ligue para o 192, sem esperar o nosso retorno. Vou passar sua mensagem __PARA_DENTISTA__.',
    // 30/11 (lembretes, textos aprovados pela Erica): respostas fixas ao lembrete de consulta.
    lembrete_confirmado: t => 'Confirmado! Te esperamos ' + t + '.',
    lembrete_nao_vai: 'Tudo bem, vou avisar a nossa equipe para liberar o horário. Quer que a gente remarque?',
    // 02/12 (Codex item 7, texto aprovado pela Erica): a paciente não quer mais lembretes.
    lembrete_parar: 'Tudo bem, não mando mais lembretes. Se precisar, é só chamar aqui.',
    // 02/12 (caso Numio, texto aprovado pela Erica): mensagem de empresa, fornecedor ou cobrança que não é de paciente.
    empresa: 'Vou passar para a equipe, que retorna em breve.',
    lembrete_remarcar: 'Claro! Qual dia e período (manhã ou tarde) ficam melhores para você? Vou passar para a nossa equipe confirmar.',
    // Codex 30/11 (problema 2): resposta ao lembrete que pode ser de outro assunto. Na dúvida, pergunta (texto a aprovar pela Erica).
    lembrete_duvida: t => 'Só para eu entender: você consegue vir à sua consulta ' + t + '?' }
};
// Lembretes (30/11): "na quinta, às 14h" no fuso da clínica.
function diaHora(iso) {
  const d = new Date(iso);
  if (isNaN(d.getTime())) return 'marcada';
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: '__FUSO__', hour: '2-digit', minute: '2-digit', weekday: 'short', hourCycle: 'h23' })
    .formatToParts(d).map(x => [x.type, x.value]));
  const dow = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday);
  const nome = ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'][dow];
  return (dow === 0 || dow === 6 ? 'no ' : 'na ') + nome + ', às ' + Number(p.hour) + 'h' + (p.minute !== '00' ? p.minute : '');
}
// Lembrete que pede confirmação, enviado há menos de 24 h, ainda sem resposta e com a consulta no futuro.
function lembretePendente(f) {
  const l = f && f.lembrete;
  return !!l && typeof l === 'object' && !!f.lembrete_evento && l.evento === f.lembrete_evento && l.status === 'enviado'
    && !!f.lembrete_em && Date.now() - new Date(f.lembrete_em).getTime() < 86400000 && new Date(l.inicio) > new Date();
}
// Codex 30/11 (problema 4): resposta "não vou" ou "remarcar" já gravada pode ser desfeita por uma confirmação clara
// nas 24 h do lembrete (a paciente mudou de ideia). A ficha continua apontando o lembrete nesses casos.
function lembreteReabrivel(f) {
  const l = f && f.lembrete;
  return !!l && typeof l === 'object' && !!f.lembrete_evento && l.evento === f.lembrete_evento && ['nao_vai', 'remarcar'].includes(l.status)
    && !!f.lembrete_em && Date.now() - new Date(f.lembrete_em).getTime() < 86400000 && new Date(l.inicio) > new Date();
}
// Última fala da assistente na conversa (a conversa guarda "__ASSISTENTE__: ..." e "Paciente: ...", uma fala por linha).
function ultimaFalaAssistente(c) {
  const s = String(c || '');
  const re = /(^|\n)__ASSISTENTE__: /g;
  let i = -1, m;
  while ((m = re.exec(s))) i = m.index + m[0].length;
  return i < 0 ? '' : s.slice(i).split('\nPaciente:')[0];
}
// Codex 30/11 (problema 3): queixa de dor é diferente de pergunta de procedimento ("o clareamento dói?").
// Queixa: relato em primeira pessoa ("estou com dor", "meu dente dói"), dor ligada ao corpo agora ("dói pra engolir",
// "dói quando mastigo") ou dor depois de um procedimento ("dói depois da extração?"). Negação ("não estou com dor") não conta.
function ehQueixaDor(texto) {
  const t = norm(texto);
  const DOR = /\b(dor|dores|doendo|doi|doeu|doem|dolorid\w*|latej\w*|pontada\w*|sensibilidade|sensivel)\b/g;
  let achou = false;
  for (const m of t.matchAll(DOR)) {
    const antes = t.slice(0, m.index).split(/[.!?;,\n]|\b(?:mas|porem|embora)\b/).pop();
    if (!NEGACAO.test(antes) && !/\bsem\s*$/.test(antes)) { achou = true; break; }
  }
  if (!achou) return false;
  const DORX = '(dor|dores|doendo|doi|doem|doeu|dolorid\\w*|latej\\w*|pontada\\w*|sensibilidade|sensivel)';
  const relato = new RegExp('\\b(estou|to|ta|esta|estava|fiquei|ficou|continua|comecou|comecei|sinto|sentindo|tenho|tive|piorou|com)\\s+(\\w+\\s+){0,2}' + DORX).test(t)
    || new RegExp('\\b(meu|minha|meus|minhas)\\s+(\\w+\\s+){0,3}(esta\\s+|ta\\s+|continua\\s+)?' + DORX).test(t)
    || new RegExp(DORX + '\\b[^.!?]{0,30}\\b(desde|ontem|anteontem|hoje|agora|faz \\d|ha \\d|\\d+ dias)\\b').test(t);
  const corpo = /\b(doi|doendo|dor|doem|doeu)\b[^.!?]{0,20}\b(pra|para|ao|quando|se|na hora de)\s+(engolir|mastigar|morder|abrir|fechar|escovar|comer|beber|falar|respirar|encostar)/.test(t);
  const depois = /\b(depois|apos|desde)\s+(d[aoe]s?\s+|que\s+)?(minha\s+|meu\s+)?(extra\w*|tir\w*|arranc\w*|cirurgia|canal|obtura\w*|restaura\w*|implante|siso)/.test(t);
  // Pergunta geral de procedimento, sem relato: "o clareamento dói?", "canal dói?", "dói fazer extração?" (não é queixa).
  return relato || corpo || depois;
}
// Data da avaliação (texto já guardado na ficha).
function quandoLg(iso, lg, padrao) { return padrao || 'que está marcada'; }
"""

# =====================================================================
# FLUXO 2: Atendimento (antigos 1A + 1B + 1C)
# =====================================================================
A = Fluxo(ASSISTENTE + " · Atendimento (WhatsApp)" + ("" if SLUG == "clinica-demo" else " · " + SLUG), ID_ATEND)
A.add("Mensagem recebida (Whapi)", "n8n-nodes-base.webhook", 2.1,
      {"httpMethod": "POST", "path": WEBHOOK_PATH, "responseMode": "onReceived", "options": {}}, (0, 0),
      webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, SEMENTE_WEBHOOK)))

code(A, "Normalizar mensagem", r"""
const body = $input.first().json.body || {};
if (body.channel_id !== '__CANAL__') return [];     // só o canal da Keshion (revisão Codex, item 1)
const m = (body.messages || [])[0];                 // as demais do mesmo pacote são reenviadas ao webhook
if (!m) return [];                                  // status, eventos sem mensagem
const chat = String(m.chat_id || '');
if (chat.includes('@g.us')) return [];              // grupos
const tipo = String(m.type || '');
if (tipo === 'action' || tipo === 'system') return [];
const fromMe = m.from_me === true || m.from_me === 'true';
const texto = (m.text && m.text.body) || '';
const legenda = (m.image && m.image.caption) || (m.video && m.video.caption) || (m.document && m.document.caption) || '';
// Mídia só de endereços do Whapi (Wasabi): o servidor não baixa links de qualquer lugar.
const doWhapi = u => /^https:\/\/([a-z0-9-]+\.)*(wasabisys\.com|whapi\.cloud)\//i.test(String(u || ''));
const audioBruto = (m.voice && m.voice.link) || (m.audio && m.audio.link) || '';
const imagemBruta = (m.image && m.image.link) || '';
const audio = doWhapi(audioBruto) ? audioBruto : '';
const imagem = doWhapi(imagemBruta) ? imagemBruta : '';
let rota, telefone;
if (fromMe) {
  if (m.source === 'api' || m.source === 'system') return [];  // mensagens da própria assistente voltando
  rota = 'doutora';
  telefone = chat.replace('@s.whatsapp.net', '').replace(/\D/g, '');
} else {
  rota = 'paciente';
  telefone = String(m.from || '').replace(/\D/g, '');
}
if (!telefone) return [];                           // proteção contra chamada sem telefone
let midia = 'texto';
if (audio) midia = 'audio'; else if (imagem) midia = 'imagem'; else if (!texto) midia = 'outro';
return [{ json: {
  rota, telefone, nome: m.from_name || '', id: m.id || ('sem-id-' + Date.now()), tipo, midia,
  texto, legenda, audio, imagem,
  arquivo: (m.document && m.document.filename) || '',
  resumo: texto || legenda || '(enviou áudio, foto ou arquivo)'
} }];
""", (220, 0))

# Pacote com mais de uma mensagem: cada extra volta ao webhook sozinha e entra na fila normal.
code(A, "Separar mensagens extras do pacote", r"""
const body = $input.first().json.body || {};
if (body.channel_id !== '__CANAL__') return [];
const ms = body.messages || [];
return ms.slice(1).map(m => ({ json: { corpo: { channel_id: body.channel_id, event: body.event, messages: [m] } } }));
""", (220, -250))
http(A, "Reenviar cada extra ao webhook", "POST", BASE_URL + "/webhook/" + WEBHOOK_PATH, (440, -250),
     body_expr="$json.corpo", onError="continueRegularOutput")
se(A, "Doutora respondeu pelo celular?", cond("={{ $json.rota }}", "equals", "doutora"), (440, 0))

pg(A, "Guardar resposta da doutora e pausar 12 h", r"""
INSERT INTO pacientes (telefone, conversa, pendente, ultimo_id, pausado_ate, atualizado)
VALUES ($1::text, 'Doutora (pelo celular): ' || $2::text, '', $3::text, now() + interval '12 hours', now())
ON CONFLICT (telefone) DO UPDATE SET
  conversa = ltrim(right(pacientes.conversa
    || CASE WHEN length(trim(pacientes.pendente)) > 0 THEN E'\nPaciente: ' || trim(pacientes.pendente) ELSE '' END
    || E'\nDoutora (pelo celular): ' || $2::text, 11000), E'\n'),
  pendente = '', ultimo_id = $3::text, pausado_ate = now() + interval '12 hours', atualizado = now();
""", "[ $json.telefone, $json.resumo, $json.id ]", (660, -300))

pg(A, "Ler a ficha (pausa e comando)", r"""
SELECT p.*, coalesce(p.pausado_ate > now(), false) AS pausado,
       (SELECT valor FROM config WHERE chave = 'numeros_keshion') AS numeros_keshion,
       (SELECT valor FROM config WHERE chave = 'aprovador') AS cfg_aprovador,
       coalesce((SELECT valor FROM config WHERE chave = 'no_horario'), 'sim') AS cfg_no_horario,
       coalesce((SELECT valor FROM config WHERE chave = 'fora_do_horario'), 'sim') AS cfg_fora_do_horario
FROM (SELECT 1) x LEFT JOIN pacientes p ON p.telefone = $1::text;
""", "[ $json.telefone ]", (660, 100))
code(A, "Decidir caminho", r"""
const msg = $('Normalizar mensagem').first().json;
const f = $input.first().json;
const cmd = (msg.texto || '').trim().toLowerCase();
const keshion = String(f.numeros_keshion || '').split(',').map(s => s.trim());
// Modo por horário (22/11): a clínica está aberta agora? (horario_atendimento do clinica.json; feriado = fechada)
const HORARIO = __HORARIO__;
const FERIADOS = (__REGRAS__).feriados || [];
// Codex 30/11 (item 9, H01): recesso (agenda.regras.bloqueios, "MM-DD" a "MM-DD", pode virar o ano) também conta como fechada.
const BLOQUEIOS = (__REGRAS__).bloqueios || [];
function clinicaAberta(d) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: '__FUSO__', year: 'numeric', month: '2-digit', day: '2-digit',
    weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(d).map(x => [x.type, x.value]));
  const md = p.month + '-' + p.day;
  if (FERIADOS.includes(md) || FERIADOS.includes(p.year + '-' + md)) return false;
  if (BLOQUEIOS.some(b => b.de <= b.ate ? (md >= b.de && md <= b.ate) : (md >= b.de || md <= b.ate))) return false;
  const dow = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 }[p.weekday];
  const hm = p.hour + ':' + p.minute;
  return (HORARIO[String(dow)] || []).some(t => hm >= t[0] && hm < t[1]);
}
const VALIDOS = ['sim', 'copiloto', 'nao'];
const noHorario = VALIDOS.includes(f.cfg_no_horario) ? f.cfg_no_horario : 'sim';
const foraHorario = VALIDOS.includes(f.cfg_fora_do_horario) ? f.cfg_fora_do_horario : 'sim';
const aberta = clinicaAberta(new Date());
const modo = aberta ? noHorario : foraHorario;
const copilotoLigado = noHorario === 'copiloto' || foraHorario === 'copiloto';
const aprovador = String(f.cfg_aprovador || '').replace(/\D/g, '');
let caminho;
// 24/11: aceita '#reiniciar', '# reiniciar' e 'reiniciar' (o corretor do celular às vezes separa ou tira o #)
if (/^#?\s*reiniciar[.!]?$/.test(cmd) && keshion.includes(msg.telefone)) caminho = 'reiniciar';  // só números da Keshion
else if (copilotoLigado && aprovador && msg.telefone === aprovador) caminho = 'aprovacao';   // o dentista respondendo uma aprovação
else if (f.pausado) caminho = 'pausado';
else if (modo === 'nao') caminho = 'quieto';   // a equipe responde por conta própria: só guarda a conversa
else caminho = msg.midia;   // texto, audio, imagem ou outro
return [{ json: { ...msg, caminho, modo, aberta } }];
""", (880, 100))
escolha(A, "Tipo de mensagem", "caminho", ["reiniciar", "pausado", "audio", "imagem", "texto", "outro", "aprovacao", "quieto"], (1100, 100))

# quieto (modo "nao", 22/11): guarda a mensagem na conversa e não responde. A equipe responde pelo celular da clínica
# (o que pausa a assistente por 12 h para essa paciente, como sempre).
pg(A, "Guardar sem responder (a equipe atende)", r"""
WITH novo AS (
  INSERT INTO mensagens_recebidas (id, telefone) VALUES ($4::text, $1::text)
  ON CONFLICT (id) DO NOTHING RETURNING id
)
INSERT INTO pacientes (telefone, nome, conversa, pendente, ultimo_id, atualizado)
SELECT $1::text, $2::text, 'Paciente: ' || $3::text, '', $4::text, now() FROM novo
ON CONFLICT (telefone) DO UPDATE SET
  nome = EXCLUDED.nome,
  conversa = ltrim(right(pacientes.conversa
    || CASE WHEN length(trim(pacientes.pendente)) > 0 THEN E'\nPaciente: ' || trim(pacientes.pendente) ELSE '' END
    || E'\nPaciente: ' || $3::text, 11000), E'\n'),
  pendente = '', ultimo_id = EXCLUDED.ultimo_id, atualizado = now();
""", "[ $json.telefone, $json.nome, $json.resumo, $json.id ]", (1340, -700))

# reiniciar (só demo)
pg(A, "Apagar a conversa de teste", r"""
INSERT INTO pacientes (telefone, nome) VALUES ($1::text, $2::text)
ON CONFLICT (telefone) DO UPDATE SET nome = EXCLUDED.nome, conversa = '', pendente = '', ultimo_id = NULL,
  nome_paciente = NULL, tratamento = NULL, avaliacao_texto = NULL, avaliacao_evento = NULL,
  avaliacao_inicio = NULL, pausado_ate = NULL, recusas_agenda = 0, ultimo_complemento = NULL,
  nome_completo = NULL, telefone_contato = NULL, ultimo_aviso_humano = NULL, ultimo_motivo_humano = NULL,
  envio_ate = NULL, cancelar_evento = NULL, cancelar_pedido_em = NULL, cancelar_tentativas = 0,
  atualizado = now();   -- 24/11: apaga a ficha inteira (antes o nome completo e o telefone ficavam)
""", "[ $json.telefone, $json.nome ]", (1340, -500))
code(A, "Aviso de reinício", r"""
return [{ json: { phone: $('Decidir caminho').first().json.telefone, sem_digitar: true,
  m1: 'Conversa reiniciada. A próxima mensagem conta como primeiro contato. Se você tinha uma avaliação de teste marcada, apague o evento na agenda.' } }];
""", (1580, -500))
chamar_envio(A, "Enviar aviso de reinício", (1820, -500))

# pausado: só guarda
pg(A, "Só guardar na conversa", r"""
UPDATE pacientes SET conversa = ltrim(right(conversa || E'\nPaciente: ' || $2::text, 11000), E'\n'),
  pendente = '', ultimo_id = $3::text, atualizado = now()
WHERE telefone = $1::text;
""", "[ $json.telefone, $json.resumo, $json.id ]", (1340, -300))

# áudio
http(A, "Baixar o áudio", "GET", "={{ $json.audio }}", (1340, -100), file_out=True, onError="continueRegularOutput")
code(A, "Ajustar o nome do áudio", r"""
// A voz do WhatsApp chega como .oga (Ogg com outra extensão) e a OpenAI recusa esse nome
// ("Unsupported file format oga"). O Make mandava sempre "audio.ogg". Aqui (C6, 19/11): só vira .ogg o que é
// oga, opus ou sem extensão nenhuma (nem no nome, nem no campo de extensão, nem no tipo). Trocar a etiqueta não
// converte o formato: um WAV, MP3 etc. mantém nome, extensão e tipo.
const aceitos = ['flac', 'm4a', 'mp3', 'mp4', 'mpeg', 'mpga', 'ogg', 'wav', 'webm'];
const doTipo = { 'audio/wav': 'wav', 'audio/x-wav': 'wav', 'audio/wave': 'wav', 'audio/mpeg': 'mp3', 'audio/mp3': 'mp3', 'audio/mp4': 'm4a',
  'audio/x-m4a': 'm4a', 'audio/m4a': 'm4a', 'audio/webm': 'webm', 'audio/flac': 'flac', 'audio/x-flac': 'flac', 'audio/ogg': 'ogg' };
return $input.all().map(it => {
  const b = it.binary && it.binary.data;
  if (b) {
    const nome = String(b.fileName || 'audio');
    const extNome = (nome.match(/\.([a-z0-9]+)$/i) || [, ''])[1].toLowerCase();
    const extCampo = String(b.fileExtension || '').toLowerCase().replace(/^\./, '');
    const tipo = String(b.mimeType || '').toLowerCase().split(';')[0].trim();
    const ext = extNome || extCampo || doTipo[tipo] || '';
    if (aceitos.includes(ext)) {
      if (!extNome) b.fileName = nome + '.' + ext;          // nome sem ponto, formato já conhecido: só acrescenta a extensão certa
      b.fileExtension = ext;
    } else if (!ext || ext === 'oga' || ext === 'opus') {
      b.fileName = nome.replace(/\.[a-z0-9]+$/i, '') + '.ogg';
      b.fileExtension = 'ogg';
      b.mimeType = 'audio/ogg';
    }
  }
  return it;
});
""", (1460, -220))
A.add("Transcrever o áudio (OpenAI)", "n8n-nodes-base.httpRequest", 4.2, {
    "method": "POST", "url": "https://api.openai.com/v1/audio/transcriptions",
    "authentication": "predefinedCredentialType", "nodeCredentialType": "openAiApi",
    "sendBody": True, "contentType": "multipart-form-data",
    "bodyParameters": {"parameters": [
        {"parameterType": "formBinaryData", "name": "file", "inputDataFieldName": "data"},
        {"name": "model", "value": "gpt-4o-mini-transcribe"},
        {"name": "language", "value": "pt"},
        {"name": "prompt", "value": "Áudio de paciente para uma clínica odontológica, em português do Brasil."}]},
    "options": {"timeout": 120000}}, (1580, -100), credentials=CRED["openai"], onError="continueRegularOutput")

# foto
http(A, "Ler a foto (OpenAI)", "POST", "https://api.openai.com/v1/chat/completions", (1340, 100), cred="openai",
     onError="continueRegularOutput",
     body_expr="{ model: 'gpt-5.4-mini', max_completion_tokens: 1500, messages: [{ role: 'user', content: ["
               "{ type: 'text', text: 'Descreva em português, em até 4 frases, o que aparece nesta imagem enviada por um paciente a uma clínica odontológica. Se houver texto (comprovante de pagamento, orçamento, pedido de exame, receita), transcreva os dados principais: valores, datas, nomes e tratamentos. Se for foto de dentes ou do sorriso, descreva apenas o que se vê, sem diagnóstico.' },"
               "{ type: 'image_url', image_url: { url: $json.imagem } }] }] }")

code(A, "Texto final da mensagem", r"""
// Junta os quatro caminhos (áudio, foto, texto, outros) num texto só para a fila.
const msg = $('Decidir caminho').first().json;
const j = $input.first().json || {};
let texto;
if (msg.caminho === 'audio') {
  texto = j.text ? '[Áudio transcrito] ' + j.text
                 : '[O paciente enviou um áudio que não foi possível ouvir. Peça com gentileza que escreva a mensagem.]';
} else if (msg.caminho === 'imagem') {
  const d = j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content;
  texto = '[O paciente enviou uma foto. Descrição: ' + (d || 'não foi possível ler a imagem') + '] ' + (msg.legenda || '');
} else if (msg.caminho === 'outro') {
  texto = '[O paciente enviou um conteúdo que não é texto, foto nem áudio (tipo: ' + msg.tipo + '). Nome do arquivo ou legenda, se houver: '
        + msg.arquivo + ' ' + msg.legenda + '. Se for documento ou comprovante, diga que vai verificar e já retorna (ação humano). Se for figurinha, responda de forma leve e natural.]';
} else {
  texto = msg.texto;
}
return [{ json: { telefone: msg.telefone, nome: msg.nome, id: msg.id, tipo: msg.midia, texto: texto.trim() } }];
""", (1820, 100))

# fila de 20 s (24/11: 7 s era pouco, a paciente ainda estava escrevendo)
pg(A, "Guardar na fila (ignora repetida)", r"""
WITH novo AS (   -- id já recebido antes (reenvio do Whapi, mesmo horas depois): para aqui
  INSERT INTO mensagens_recebidas (id, telefone) VALUES ($4::text, $1::text)
  ON CONFLICT (id) DO NOTHING RETURNING id
)
INSERT INTO pacientes (telefone, nome, pendente, ultimo_id, atualizado)
SELECT $1::text, $2::text, $3::text, $4::text, now() FROM novo
ON CONFLICT (telefone) DO UPDATE SET
  nome = EXCLUDED.nome,
  conversa = CASE WHEN pacientes.conversa <> '' AND (pacientes.atualizado AT TIME ZONE '__FUSO__')::date < (now() AT TIME ZONE '__FUSO__')::date
    THEN pacientes.conversa || E'\n--- ' || to_char(now() AT TIME ZONE '__FUSO__', 'DD/MM/YYYY') || ' (outro dia) ---' ELSE pacientes.conversa END,
  pendente = CASE WHEN pacientes.pendente = '' THEN EXCLUDED.pendente ELSE pacientes.pendente || E'\n' || EXCLUDED.pendente END,
  ultimo_id = EXCLUDED.ultimo_id, atualizado = now()
WHERE pacientes.ultimo_id IS DISTINCT FROM EXCLUDED.ultimo_id
RETURNING telefone, ultimo_id, nome, $5::text AS tipo;
""", "[ $json.telefone, $json.nome, $json.texto, $json.id, $json.tipo ]", (2060, 100))
espera(A, "Esperar 20 s (a pessoa pode mandar mais)", 20, (2300, 100))
pg(A, "Ver se o envio anterior terminou", r"""
-- As mensagens do turno anterior ainda estão saindo (digitando)? Espera, no máximo 180 s, para não misturar a ordem.
SELECT coalesce((SELECT least(180, greatest(0, ceil(extract(epoch FROM (envio_ate - now())))))
                 FROM pacientes WHERE telefone = $1::text), 0)::int AS falta;
""", "[ $json.telefone ]", (2420, 300))
espera(A, "Esperar o envio anterior terminar", "={{ $json.falta }}", (2480, 300))
pg(A, "Ler ficha e instruções (só a última responde)", r"""
SELECT p.*,
  (SELECT valor FROM config WHERE chave = '_instrucoes') AS instrucoes,
  (SELECT valor FROM config WHERE chave = '_base') AS base,
  coalesce((SELECT valor FROM config WHERE chave = 'modelo'), 'claude-haiku-5-5') AS modelo,
  (SELECT valor FROM config WHERE chave = 'aprovador') AS aprovador,
  (SELECT valor FROM config WHERE chave = 'local_avaliacao') AS local_avaliacao,
  -- 30/11 (lembretes): o último lembrete que pede confirmação e ainda espera a resposta deste paciente.
  (SELECT row_to_json(l) FROM lembretes l WHERE l.telefone = p.telefone AND l.evento = p.lembrete_evento
     AND l.tipo IN ('48h', 'vespera') ORDER BY l.enviado_em DESC LIMIT 1) AS lembrete
FROM pacientes p WHERE p.telefone = $1::text AND p.ultimo_id = $2::text;
""", "[ $('Guardar na fila (ignora repetida)').first().json.telefone, $('Guardar na fila (ignora repetida)').first().json.ultimo_id ]", (2540, 100))
http(A, "Ver horários ocupados (90 dias)", "POST", GCAL + "/freeBusy", (2780, 100), cred="google",
     onError="continueRegularOutput",
     body_expr="{ timeMin: new Date().toISOString(), timeMax: new Date(Date.now() + 91 * 86400000).toISOString(), timeZone: '" + TZ + "', items: [{ id: '__CALENDARIO__' }] }")

code(A, "Montar o pedido para a IA", COMUM_JS + r"""
const f = $('Ler ficha e instruções (só a última responde)').first().json;
const fila = $('Guardar na fila (ignora repetida)').first().json;
const r = $input.first().json || {};
const tz = '__FUSO__';
const agora = new Date();
const fAgora = new Intl.DateTimeFormat('pt-BR', { timeZone: tz, weekday: 'long', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
const fDia = new Intl.DateTimeFormat('pt-BR', { timeZone: tz, weekday: 'long', day: '2-digit', month: '2-digit', year: 'numeric' });
const dias = [];
for (let i = 1; i <= 90; i++) dias.push(fDia.format(new Date(agora.getTime() + i * 86400000)).replace(',', ''));
const prim = (r.calendars && r.calendars['__CALENDARIO__']) || {};
const busy = prim.busy;
const agendaOk = Array.isArray(busy) && !(Array.isArray(prim.errors) && prim.errors.length);
// Copiloto (22/11): o dentista aprova cada resposta e, nesta fase, a assistente não mexe na agenda nem oferece horários.
const copiloto = $('Decidir caminho').first().json.modo === 'copiloto';
const ocupados = copiloto
  ? 'MODO COPILOTO: nesta fase você NÃO vê a agenda, NÃO oferece horários específicos e NÃO marca, remarca nem cancela avaliações. '
    + 'Se o paciente quiser marcar, remarcar ou cancelar, pergunte o dia e o período de preferência (manhã ou tarde) e, para marcar, o nome completo e um telefone de contato; '
    + 'quando tiver isso, diga que vai confirmar o horário com a equipe e já retorna (ação humano, com o pedido no motivo). '
    + 'Na conversa, "[aguardando aprovação]" marca uma resposta sua que o paciente ainda não recebeu, e "[não enviada...]" uma que ele nunca recebeu: '
    + 'responda levando em conta só o que ele recebeu de fato.'
  : agendaOk ? JSON.stringify(busy)
  : 'AGENDA INDISPONÍVEL AGORA: não ofereça horários nem marque. Diga que vai verificar e já retorna (ação humano).';
const conteudo =
  'Data e hora em __CIDADE__ agora: ' + fAgora.format(agora) + '\n\n' +
  'Próximos 90 dias (dia da semana e data):\n' + dias.join('\n') + '\n\n' +
  'HORÁRIOS OCUPADOS NA AGENDA (horário de __CIDADE__):\n' + ocupados + '\n\n' +
  'FICHA DO PACIENTE\n' +
  'Nome dito pelo paciente: ' + (f.nome_paciente || 'ainda não disse') + '\n' +
  'Tratamento de interesse: ' + (f.tratamento || 'ainda não disse') + '\n' +
  'Avaliação marcada: ' + (f.avaliacao_texto || 'nenhuma') + '\n' +
  // Pacote E (25/11): cancelamento esperando confirmação. Sem isso a IA esquecia a pergunta quando o paciente mudava de assunto.
  (f.cancelar_evento && f.cancelar_evento === f.avaliacao_evento && f.cancelar_pedido_em && agora - new Date(f.cancelar_pedido_em) < 86400000
    ? ((Number(f.cancelar_tentativas) || 0) >= 99
      // 26/11: a equipe assumiu o cancelamento; a IA não volta a perguntar (Júlia em loop em 25/11).
      ? 'CANCELAMENTO COM A EQUIPE: o paciente falou em cancelar a avaliação de ' + f.avaliacao_texto + ' e a equipe vai confirmar com ele. Não pergunte de novo se pode cancelar. Responda as outras perguntas normalmente. Se ele disser com clareza que quer cancelar, use a ação cancelar.\n'
      : 'CANCELAMENTO ESPERANDO CONFIRMAÇÃO:você perguntou se o paciente quer cancelar a avaliação de ' + f.avaliacao_texto +
      '. Se ele confirmar (sim, pode, isso, valeu...), use a ação cancelar. Se ele fizer uma pergunta, responda só o que foi perguntado, sem perguntar de novo do cancelamento. Se ele disser que quer manter, use responder e diga que continua marcada. Se disser que a avaliação é de outra pessoa (filho, filha), isso não é um não: continue a confirmação.\n')
    : '') +
  // 30/11 (lembretes): a assistente mandou um lembrete de consulta e espera a confirmação (vale 24 h).
  (lembretePendente(f)
    ? 'LEMBRETE DE CONSULTA ESPERANDO RESPOSTA: você mandou um lembrete da consulta de ' + diaHora(f.lembrete.inicio) + ' e perguntou se o paciente confirma. '
      + 'Se ele confirmar, responda só que está confirmado. '
      + (f.avaliacao_evento && f.avaliacao_evento === f.lembrete_evento
        ? 'Essa consulta é a avaliação que você marcou: se ele disser que não vai ou quiser remarcar, siga as regras de cancelar e remarcar.\n'
        : 'Essa consulta foi marcada pela equipe: você NÃO cancela, NÃO remarca e NÃO oferece horários para ela. Se ele disser que não vai ou quiser remarcar, diga que vai avisar a equipe (ação humano).\n')
    : '') +
  'Nome completo: ' + (f.nome_completo || 'ainda não disse') + '\n' +
  'Telefone de contato: ' + (f.telefone_contato || 'ainda não disse') + '\n' +
  'Telefone desta conversa: ' + f.telefone + '\n\n' +
  'Nome no perfil do WhatsApp (não usar na conversa): ' + (f.nome || '') + '\n' +
  'Tipo da última mensagem: ' + (fila.tipo || 'texto') + '\n\n' +
  'Conversa até agora:\n' + (f.conversa || '(primeiro contato)') + '\n\n' +
  'Mensagens novas do paciente, ainda sem resposta (responda a todas juntas):\n' + (f.pendente || '').trim() + '\n\n' +
  '(Responda sempre em português do Brasil, mesmo que o paciente escreva em outro idioma.)';
return [{ json: { agenda_ok: agendaOk, copiloto, pedido: {
  model: f.modelo, max_tokens: 6000,   // o pensamento interno do Haiku gasta parte disso; 2000 cortava o JSON
  system: (f.instrucoes || '') + '\n\nBASE DA CLÍNICA:\n' + (f.base || ''),
  messages: [{ role: 'user', content: conteudo }]
} } }];
""", (3020, 100))
http(A, "Pedir a resposta (Claude)", "POST", "https://api.anthropic.com/v1/messages", (3260, 100),
     cred="anthropic", headers={"anthropic-version": "2023-06-01"}, body_expr="$json.pedido",
     onError="continueRegularOutput", retryOnFail=True, maxTries=2, waitBetweenTries=3000)
LEITOR_JS = r"""
// O Haiku pode mandar antes um bloco de pensamento: pega o bloco de texto e tira as cercas ```json.
const r = $input.first().json || {};
let d = null;
try {
  const bloco = (r.content || []).find(b => b.type === 'text');
  let t = (bloco && bloco.text) || '';
  t = t.replace(/```json/g, '').replace(/```/g, '').trim();
  const a = t.indexOf('{'), b = t.lastIndexOf('}');
  if (a >= 0 && b > a) t = t.slice(a, b + 1);
  d = JSON.parse(t);
} catch (e) { d = null; }
if (!d) {
  // Às vezes o Haiku responde em linhas "mensagem1: ..." em vez de JSON: lê esse formato também.
  const bloco = (r.content || []).find(b => b.type === 'text');
  const txt = (bloco && bloco.text) || '';
  const campos = ['mensagem1', 'mensagem2', 'mensagem3', 'acao', 'motivo', 'inicio', 'titulo', 'fechamento',
                  'nome_completo', 'telefone_contato', 'nome_paciente', 'tratamento'];
  const achados = {};
  for (const linha of txt.split('\n')) {
    const m = linha.match(/^\s*"?([a-z_0-9]+)"?\s*:\s*(.*?)\s*,?\s*$/i);
    if (m && campos.includes(m[1])) achados[m[1]] = m[2].replace(/^"(.*)"$/, '$1');
  }
  // Só para resposta que não é JSON: um JSON cortado no meio continua sendo falha técnica.
  if (achados.mensagem1 && !txt.includes('{') && 'acao' in achados) d = achados;
}
const s = v => (v == null ? '' : String(v)).trim();
if (!d || !s(d.mensagem1)) {
  return [{ json: { ok: false, erro: r.error ? JSON.stringify(r.error).slice(0, 300) : 'resposta ilegível' } }];
}
return [{ json: { ok: true, mensagem1: s(d.mensagem1), mensagem2: s(d.mensagem2), mensagem3: s(d.mensagem3),
  acao: (s(d.acao) || 'responder').toLowerCase(), motivo: s(d.motivo), inicio: s(d.inicio), titulo: s(d.titulo),
  fechamento: s(d.fechamento), nome_paciente: s(d.nome_paciente), tratamento: s(d.tratamento),
  nome_completo: s(d.nome_completo), telefone_contato: s(d.telefone_contato).replace(/\D/g, '') } }];
"""
code(A, "Ler as mensagens e a ação", LEITOR_JS, (3500, 100))
se(A, "Resposta válida?", cond("={{ $json.ok }}", "true", typ="boolean"), (3740, 100))
# Às vezes o Haiku devolve só o pensamento, sem texto, ou um JSON cortado: pede de novo uma vez antes da falha técnica.
http(A, "Pedir de novo (Claude)", "POST", "https://api.anthropic.com/v1/messages", (3740, 300),
     cred="anthropic", headers={"anthropic-version": "2023-06-01"},
     body_expr="$('Montar o pedido para a IA').first().json.pedido", onError="continueRegularOutput")
code(A, "Ler a segunda tentativa", LEITOR_JS, (3980, 300))
se(A, "Segunda resposta válida?", cond("={{ $json.ok }}", "true", typ="boolean"), (4220, 300))

code(A, "Falha técnica: avisar", COMUM_JS + r"""
const f = $('Ler ficha e instruções (só a última responde)').first().json;
const erro = $input.first().json.erro || '';
const espera = FRASES.pt.espera;
// Copiloto (22/11): nada sai para a paciente sem aprovação, nem a frase de espera. Só a equipe é avisada.
const copiloto = !!$('Montar o pedido para a IA').first().json.copiloto;
const recebeu = copiloto ? 'nada (modo copiloto): responda pelo WhatsApp da clínica' : espera;
return [   // aviso para a equipe primeiro, sem esperar o "digitando" do paciente
  { json: { phone: f.aprovador, ref: f.telefone, sem_digitar: true, m1: '*Falha técnica na __ASSISTENTE__ (' + erro + ')*\nPaciente: ' + (f.nome_paciente || f.nome || '') + ' (' + f.telefone + ')\nMensagem: ' + (f.pendente || '').trim() + '\nO paciente recebeu: ' + recebeu } },
  { json: { phone: f.telefone, m1: copiloto ? '' : espera, registro: copiloto ? '[sem resposta: falha técnica, equipe avisada]' : espera } }
];
""", (3980, 400))
chamar_envio(A, "Enviar aviso de falha", (4220, 400))
# Na falha, também registra o turno e esvazia a fila; senão a próxima mensagem se mistura com esta (revisão Codex, item 4).
pg(A, "Registrar a falha na conversa", r"""
UPDATE pacientes SET
  conversa = ltrim(right(conversa || E'\nPaciente: ' || $2::text || E'\n__ASSISTENTE__: ' || $5::text, 11000), E'\n'),
  pendente = CASE WHEN ultimo_id = $3::text THEN '' ELSE replace(pendente, $4::text, '') END,
  atualizado = now()
WHERE telefone = $1::text;
""", "[ $('Ler ficha e instruções (só a última responde)').first().json.telefone, ($('Ler ficha e instruções (só a última responde)').first().json.pendente || '').trim(), "
     "$('Ler ficha e instruções (só a última responde)').first().json.ultimo_id, $('Ler ficha e instruções (só a última responde)').first().json.pendente || '', "
     "$('Falha técnica: avisar').last().json.registro ]",
   (4220, 600), executeOnce=True)

code(A, "Decidir a ação", COMUM_JS + r"""
const ia = { ...$input.first().json };
const f = $('Ler ficha e instruções (só a última responde)').first().json;
const futura = !!f.avaliacao_inicio && new Date(f.avaliacao_inicio) > new Date();
const agendaOk = $('Montar o pedido para a IA').first().json.agenda_ok;
const pend = String(f.pendente || '');
const F = FRASES.pt;   // a assistente fala só português (decisão de 25/11)
// Copiloto (22/11): nada de agenda. Pedido de marcar, remarcar ou cancelar vira "chamar uma pessoa" com o pedido no motivo;
// o texto da IA segue para o dentista aprovar ou corrigir (ele decide o horário).
const copiloto = !!$('Montar o pedido para a IA').first().json.copiloto;
if (copiloto && ['agendar', 'remarcar', 'cancelar'].includes(ia.acao)) {
  const verboC = { agendar: 'marcar', remarcar: 'remarcar', cancelar: 'cancelar' }[ia.acao];
  ia.motivo = 'Pedido para ' + verboC + ' avaliação' + (ia.inicio ? ' (horário citado: ' + ia.inicio + ')' : '') + (ia.motivo ? '. ' + ia.motivo : '');
  ia.acao = 'humano';
}
// Parte 5 (30/11, lembretes): resposta ao lembrete de consulta, decidida aqui depois da IA, como no cancelar.
// Confirmou: resposta fixa e grava. Não vai ou quer remarcar: avaliação da assistente segue o cancelar e o remarcar de hoje;
// consulta da equipe vai para a equipe (a assistente não mexe na agenda dela). Outra coisa: a IA responde e o lembrete segue esperando.
ia.lembrete_op = ''; ia.lembrete_evento = ''; ia.lembrete_inicio = '';
// Codex 30/11 (problemas 2 e 4): a resposta só conta para o lembrete quando dá para saber que é sobre ELE.
// - "sim", "ok", "certo" valem só se a última fala da assistente é o próprio lembrete (mesma mensagem). Depois de outro assunto,
//   só uma confirmação clara ("confirmo", "confirmo a consulta") vale ("sim, prefiro Pix" não confirma a consulta).
// - Negação vem antes das palavras-chave: "não quero cancelar, confirmo" é confirmação, não desistência.
// - "não vou conseguir ir hoje à praia" fala de outro lugar ou de outro dia: na dúvida, pergunta (não avisa a equipe).
// - Avaliação da assistente que mudou de horário depois do lembrete (ficha diferente do lembrete): o lembrete é velho e não conta.
// - Avaliação da assistente: "não vou" abre o cancelar de hoje, mas o lembrete só fecha quando o cancelamento acontece
//   (se a paciente decidir manter, os lembretes continuam).
// 02/12 (Codex item 7): "não quero mais lembretes" vale a qualquer hora (com ou sem lembrete esperando resposta): resposta fixa
// e a recusa fica gravada por telefone (linha "parar" na tabela lembretes); a rodada dos lembretes pula esse número.
// No copiloto também grava na hora (é um pedido da paciente; a resposta continua esperando o dentista aprovar).
const pParar = norm(pend).replace(/[!.,;?]+/g, ' ').replace(/\s+/g, ' ').trim();
const pararL = /\b(nao|n) (quero|preciso|desejo|gostaria de) (mais )?(receber |de )?(mais )?(os |esses |estes |seus |nenhum )?lembretes?\b/.test(pParar)
  || /\b(nao|n) (precisa|precisam) (mais )?(me )?(mandar |enviar )?(mais )?(o |os |esses )?lembretes?\b/.test(pParar)
  || /\b(pare|para|parar|parem|pode parar|cancela|cancele|cancelar|desativa|desative|desativar|tira|tire|tirar) (de )?(me )?(mandar |enviar |com )?(os |esses |estes |seus |o )?lembretes?\b/.test(pParar)
  || /\bsem (mais )?lembretes?\b/.test(pParar);
const lemAberto = !pararL && lembretePendente(f), lemReabrir = !pararL && !lemAberto && lembreteReabrivel(f);
const lemVelho = (lemAberto || lemReabrir) && !!f.avaliacao_evento && f.avaliacao_evento === f.lembrete_evento && !!f.avaliacao_inicio
  && new Date(f.avaliacao_inicio).getTime() !== new Date(f.lembrete.inicio).getTime();
// Codex 30/11 (problema 5, P01): no copiloto a resposta ao lembrete também é entendida; a gravação espera o dentista aprovar.
if ((lemAberto || lemReabrir) && !lemVelho && !(f.cancelar_evento && f.cancelar_evento === f.avaliacao_evento)) {
  const pL0 = norm(pend).replace(/[!.,;]+/g, ' ').replace(/\s+/g, ' ').trim();
  // Tira as negações de cancelar antes de procurar "cancel", "desmarc" e "remarc".
  const pL = pL0.replace(/\b(nao|n) (quero|vou|preciso|precisa|pretendo|irei|vamos) (mais )?(cancelar|desmarcar|remarcar|faltar)\b|\bsem (cancelar|desmarcar|remarcar)\b/g, ' ')
    .replace(/\s+/g, ' ').trim();
  // No copiloto a assistente não mexe na agenda: toda consulta segue como consulta da equipe.
  const daAssistente = !copiloto && !!f.avaliacao_evento && f.avaliacao_evento === f.lembrete_evento;
  const qL = diaHora(f.lembrete.inicio);
  const ultimaL = ultimaFalaAssistente(f.conversa).trim();
  const textoL = String(f.lembrete.texto || '').trim();
  const logoAposLembrete = !!ultimaL && (textoL ? ultimaL === textoL : /confirma\?\s*$/.test(ultimaL));
  const explicita = /\bconfirm(o|ada|ado|amos|adissimo)\b|\bestarei (ai|la)\b|\bnao vou faltar\b|\b(vou|irei) (sim )?(na|a) consulta\b/.test(pL) && !/\bnao confirm/.test(pL);
  const remarcaL = /\b(reagend\w*|remarc\w*|outro horario|outra data|outro dia|(trocar|mudar) (o |de |a )?(horario|dia|data|consulta))\b/.test(pL);
  const naoVaiL0 = /\b(nao|n) (vou|vai dar|consigo|posso|poderei|irei|da)\b|\bimprevisto\b|\bdesmarc\w*|\bcancel\w*/.test(pL);
  // Outro lugar ou outro dia: "ir hoje à praia", "não vou ao trabalho amanhã" (a consulta não é hoje).
  const hojeL = (() => { try { return diaHora(new Date().toISOString()).split(',')[0] === qL.split(',')[0] && new Date(f.lembrete.inicio) - new Date() < 86400000; } catch (e) { return false; } })();
  const outroLugar = /\b(ir|vou|irei|consigo ir|indo)\s+(hoje\s+|amanha\s+)?(a|ao|aos|as|na|no|pra|pro|para|em)\s+(?!consulta|clinica|consultorio|avaliacao|dentista|dra?\b|doutor|sua|minha consulta|tarde|manha|noite|horario|hora\b|\d)\w+/.test(pL)
    || (/\bhoje\b/.test(pL) && !hojeL);
  const naoVaiL = naoVaiL0 && !outroLugar && !explicita;
  const duvidaL = naoVaiL0 && outroLugar && !explicita && !remarcaL;
  const generica = !pend.includes('?') && pL0.split(' ').length <= 10
    && (/^(sim|s|confirmo|confirmado|confirmada|confirma|ok|okay|okk|vou sim|vou|estarei|combinado|certo|claro|beleza|blz|perfeito|fechado|com certeza|tudo certo|pode ser|isso)\b/.test(pL0)
      || /^[\u{1F44D}\u{1F3FB}-\u{1F3FF}\s]+$/u.test(pend.trim()));
  const confL = !naoVaiL && !remarcaL && !duvidaL && !pend.includes('?') && ((generica && logoAposLembrete && !outroLugar) || explicita);
  // "sim, confirmo! qual o endereço?": grava a confirmação e deixa a IA responder a pergunta. "sim, aceita Pix?" não confirma.
  const confComPergunta = !confL && !naoVaiL && !remarcaL && !duvidaL && explicita;
  ia.lembrete_evento = f.lembrete_evento; ia.lembrete_inicio = f.lembrete.inicio;
  if (lemReabrir) {
    // Já tinha dito que não vai ou que quer remarcar: só uma confirmação clara reabre (e a equipe fica sabendo).
    if (explicita && !naoVaiL && !remarcaL) {
      ia.lembrete_op = 'confirmado';
      ia.mensagem1 = F.lembrete_confirmado(qL); ia.mensagem2 = ''; ia.mensagem3 = '';
      ia.acao = 'humano';
      ia.motivo = 'Paciente tinha avisado que não ia (ou queria remarcar) e agora confirmou a consulta de ' + qL + '. Se o horário foi liberado, confirme com o paciente.';
    }
  } else if (duvidaL) {
    // Não dá para saber se é sobre a consulta: a IA responde e, se ela não perguntou nada, a assistente pergunta.
    const temPerguntaIA = [ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' ').includes('?');
    if (!['responder', 'humano'].includes(ia.acao)) { ia.acao = 'responder'; ia.mensagem1 = F.lembrete_duvida(qL); ia.mensagem2 = ''; ia.mensagem3 = ''; }
    else if (!temPerguntaIA) { if (!ia.mensagem2) ia.mensagem2 = F.lembrete_duvida(qL); else if (!ia.mensagem3) ia.mensagem3 = F.lembrete_duvida(qL); else ia.mensagem3 += ' ' + F.lembrete_duvida(qL); }
  } else if (remarcaL || naoVaiL) {
    if (daAssistente) {
      // Avaliação da assistente: "não vou" segue a confirmação de cancelar de hoje; "remarcar" segue o remarcar de hoje (a IA).
      // O lembrete não é gravado agora: se ela cancelar, o evento sai da agenda; se mudar de horário, os lembretes velhos não contam.
      if (!remarcaL && !['cancelar', 'remarcar', 'agendar', 'humano'].includes(ia.acao)) ia.acao = 'cancelar';
    } else {
      ia.lembrete_op = remarcaL ? 'remarcar' : 'nao_vai';
      const temPerguntaIA = [ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' ').includes('?');
      if (!remarcaL) { ia.mensagem1 = F.lembrete_nao_vai; ia.mensagem2 = ''; ia.mensagem3 = ''; }
      else if (!['responder', 'humano'].includes(ia.acao) || !temPerguntaIA) { ia.mensagem1 = F.lembrete_remarcar; ia.mensagem2 = ''; ia.mensagem3 = ''; }
      ia.motivo = (remarcaL ? 'Paciente quer remarcar a consulta de ' : 'Paciente avisou que não vai à consulta de ') + qL + ' (resposta ao lembrete). '
        + (remarcaL ? 'Combine o novo horário com o paciente.' : 'Liberar o horário na agenda e ver se quer remarcar.');
      ia.acao = 'humano';
    }
  } else if (confL) {
    ia.lembrete_op = 'confirmado';
    ia.acao = 'responder'; ia.mensagem1 = F.lembrete_confirmado(qL); ia.mensagem2 = ''; ia.mensagem3 = '';
  } else if (confComPergunta) {
    ia.lembrete_op = 'confirmado';
    if (['agendar', 'remarcar', 'cancelar'].includes(ia.acao)) { ia.acao = 'responder'; ia.mensagem1 = F.lembrete_confirmado(qL); ia.mensagem2 = ''; ia.mensagem3 = ''; }
  }
}
// Copiloto: a resposta ao lembrete fica junto da sugestão e só é gravada quando o dentista aprova (ok ou texto corrigido) e a
// mensagem sai. Agora não grava nada (o caminho "Respondeu ao lembrete?" fica vazio).
ia.lembrete_copiloto = '';
if (copiloto && ia.lembrete_op) {
  ia.lembrete_copiloto = JSON.stringify({ op: ia.lembrete_op, evento: ia.lembrete_evento, inicio: ia.lembrete_inicio });
  ia.lembrete_op = '';
}
if (pararL) {
  ia.lembrete_op = 'parar'; ia.lembrete_evento = 'parar'; ia.lembrete_inicio = '';
  ia.acao = 'responder'; ia.mensagem1 = F.lembrete_parar; ia.mensagem2 = ''; ia.mensagem3 = '';
}
// Pacote E (25/11): cancelar com a operação pendente guardada na ficha (cancelar_evento, cancelar_pedido_em, cancelar_tentativas).
// Antes o fluxo só olhava o texto da última pergunta e entrava em loop (Bia, Sandra, Thiago e Júlia na rodada de 24/11).
// Regras: só cancela com "sim" para a pergunta de cancelar ESTA avaliação; confirmação longa e "valeu" contam; pergunta no meio
// não perde a pendência; "não é minha, é da Laura" não é recusa; na 3ª resposta sem decisão, a equipe assume com o contexto.
ia.cancel_op = 'manter';
const COM_EQUIPE = 99;   // 26/11: cancelar_tentativas = 99 quer dizer "a equipe assumiu este cancelamento" (não recomeça o ciclo)
const pendCancel = !copiloto && !!f.avaliacao_evento && !!f.cancelar_evento && f.cancelar_evento === f.avaliacao_evento
  && !!f.cancelar_pedido_em && Date.now() - new Date(f.cancelar_pedido_em).getTime() < 86400000;
const comEquipe = pendCancel && (Number(f.cancelar_tentativas) || 0) >= COM_EQUIPE;
const diaMes = (String(f.avaliacao_texto || '').match(/\d{1,2}\/\d{1,2}/) || [''])[0];
const txtIA = norm([ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' '));
const pN = norm(pend).trim();
// 26/11 (casos 1 e 6 de 25/11): a IA às vezes pergunta sozinha, com a ação "responder" ("A sua avaliação é a de terça, 01/12,
// às 9h, certo?"). Essa pergunta também abre a pendência, desde que fale do dia da avaliação da ficha (ou "certo?") e o
// assunto seja cancelar (na pergunta dela ou na mensagem do paciente).
// Codex 30/11 (problema 1): "certo?" sozinho não basta; a pergunta tem de falar da avaliação ("Você quer saber formas de
// pagamento, certo?" não é pergunta sobre a avaliação).
const iaPerguntaEvento = ia.acao === 'responder' && txtIA.includes('?')
  && ((!!diaMes && txtIA.includes(diaMes)) || (/\bcerto\s*\?/.test(txtIA) && /\b(avaliacao|consulta)\b/.test(txtIA)));
const iaAbreCancelar = !copiloto && !!f.avaliacao_evento && !pendCancel && iaPerguntaEvento
  && (/cancel|desmarc/.test(txtIA) || (/cancel|desmarc/.test(pN) && !/antecedencia|multa|taxa|prazo|regra|politica/.test(pN)));
  // (dúvida sobre a regra de cancelar, "posso cancelar com quanto tempo de antecedência?", não abre pendência sozinha)
if (f.cancelar_evento && !pendCancel) ia.cancel_op = 'limpar';   // pendência velha ou de outra avaliação: descarta
if (f.avaliacao_evento && (ia.acao === 'agendar' || ia.acao === 'remarcar') && pendCancel) ia.cancel_op = 'limpar';   // mudou de ideia
else if (f.avaliacao_evento && (ia.acao === 'cancelar' || pendCancel || iaAbreCancelar)) {
  const t = quandoLg(f.avaliacao_inicio, 'pt', f.avaliacao_texto);
  const ultima = ultimaFalaAssistente(f.conversa);
  const u = norm(ultima), p = pN;
  // A última fala da assistente tem de ser a pergunta de cancelar esta avaliação. Sem pendência na ficha, tem de citar o dia
  // (caso C04 do Codex: um "sim" sobre outra data não cancela). Com pendência, vale também a pergunta da IA sem a palavra
  // "cancelar" (só com o dia da avaliação ou "certo?"), que foi o que abriu a pendência.
  // Codex 30/11 (problema 1, caso C01): a confirmação fica presa à operação (cancelar), ao evento (pendência desta avaliação)
  // e à pergunta (a ÚLTIMA fala da assistente). Se a paciente mudou de assunto e a assistente perguntou outra coisa
  // ("Você quer saber formas de pagamento, certo?"), um "sim" responde essa outra pergunta e não cancela.
  // Um pedido claro ("pode cancelar") ainda cancela sem nova pergunta (regra de uma confirmação só, mais abaixo).
  const perguntaCancelar = /\b(quer|deseja|posso|pode|podemos|vamos|confirma\w*|gostaria de)\b[^?]{0,80}\b(cancel|desmarc)\w*/.test(u)
    && !/antecedencia|multa|taxa|prazo|regra|politica/.test(u);
  const perguntaEvento = pendCancel && !!diaMes && u.includes(diaMes) && /\b(avaliacao|consulta|horario)\b/.test(u);
  const perguntou = !comEquipe && ultima.includes('?')   // com a equipe, a última fala não é pergunta de confirmar
    && (perguntaCancelar || perguntaEvento)
    && (pendCancel || !diaMes || u.includes(diaMes));
  const temPergunta = pend.includes('?');
  const outraPessoa = /\bnao (e|eh|era|sou) (a |o )?(minha|meu|pra mim|para mim|eu)\b/;
  // "não sei", "ainda não sei", "não entendi" não são um "não" para o cancelamento (caso 6 e Júlia de 25/11): são dúvida.
  const semDecisao = /\b(ainda )?nao (sei|tenho certeza|decidi|entendi)\b/;
  const pSem = p.replace(new RegExp(outraPessoa.source, 'g'), ' ').replace(new RegExp(semDecisao.source, 'g'), ' ');
  const nega = /^(nao|n)\b|\bnao (quero|precisa|vou|pode|cancela|cancele|cancelar|precisa mais)\b|\bmant(er|enha|em|enho)\b|\bdeixa (marcad|como esta|quieto)|\bdesist|\bmelhor nao\b|\bespera\b|\bainda nao\b/.test(pSem);
  const afirma = /\b(sim|pode|confirmo|confirmado|confirma|isso|exato|correto|certo|certeza|claro|ok|okay|blz|beleza|valeu|vlw|fechado|perfeito|aham|uhum|cancela|cancele|cancelar|cancelada|cancelado)\b|\u{1F44D}/u.test(pSem);
  // Pedido claro de manter: vence mesmo com "pode" no meio ("talvez eu não cancele não, pode deixar marcado?", Júlia).
  const manterForte = /\bnao (quero )?(cancela|cancele|cancelar)\b|(?<!nao (quero )?)\bmant(er|enha|enho)\b|\b(pode )?deixa(r)? (marcad|como esta|quieto)|\bmelhor nao\b/.test(pSem);
  // Sim firme: vale mesmo com outra pergunta junto (26/11, Júlia: "Isso, pode cancelar sim / ... tem desconto?";
  // "já confirmei sim, pode cancelar"; "já falei que pode cancelar"). "isso é só uma dúvida" e "sim?" não contam.
  const forte = !/^\S+\s*\?+\s*$/.test(pend.trim()) && (
    /^(sim|confirmo|pode sim|pode cancelar)\b(?!\s*\?)/.test(pSem.trim()) || /^(isso|exato|correto|certo)\s*([,.!]|mesmo\b|pode\b|$)/.test(pSem.trim())
    || /\bpode cancelar\b(?!\s*\?)|\bcancela (ai|sim|pra mim|por favor|logo)\b|\bja (confirmei|falei|disse)\b/.test(pSem));
  // Quer trocar de horário em vez de cancelar (Júlia: "Isso, quinta às 16h. / quer dizer, ... outro horário?"): não cancela.
  const pedeCancelar = !temPergunta && /\b(pode cancelar|cancela (ai|sim|pra mim|por favor|logo)|quero cancelar|confirmo o cancelamento)\b/.test(pSem);
  const querRemarcar = /\b(reagend\w*|remarc\w*|outro horario|outros horarios|outra data|outro dia|(trocar|mudar) (o |de )?(horario|dia|data))\b/.test(p);
  const SIM_OK = new Set(['sim', 'pode', 'confirmo', 'confirmado', 'confirma', 'isso', 'mesmo', 'exato', 'correto', 'certo', 'certeza', 'quero', 'por', 'favor',
    'pfv', 'obrigado', 'obrigada', 'de', 'que', 'o', 'a', 'e', 'ok', 'okay', 'claro', 'blz', 'beleza', 'valeu', 'vlw', 'fechado', 'perfeito', 'aham', 'uhum', 's']);
  const palavras = p.replace(/[!.,;:\u{1F44D}]+/gu, ' ').split(/\s+/).filter(Boolean);
  const curto = palavras.length <= 8 && !temPergunta && palavras.every(w => SIM_OK.has(w) || /^cancel/.test(w));
  const confirma = !querRemarcar && afirma && !nega && (
    (perguntou && (!temPergunta || forte) && (ia.acao === 'cancelar' || curto || forte))
    || (comEquipe && forte)   // com a equipe: só um pedido firme cancela; "ok, obrigada" não
    // 30/11: a assistente não pergunta de novo se a paciente mudou de assunto; com a pendência na ficha (24 h), um pedido
    // claro de cancelar depois ainda cancela ("pode cancelar", "cancela pra mim"). Um "sim" solto não, porque pode ser outra resposta.
    || (pendCancel && pedeCancelar));
  if (confirma) {
    // A IA pode ter respondido com outra pergunta de confirmação: nesse caso a resposta vira a frase fixa de cancelada.
    if (ia.acao !== 'cancelar' || !/cancelad/.test(txtIA)) { ia.mensagem1 = F.cancelada(t); ia.mensagem2 = ''; ia.mensagem3 = ''; }
    ia.acao = 'cancelar';
  } else if (querRemarcar && (pendCancel || ia.acao === 'cancelar')) {
    if (ia.acao === 'cancelar') { ia.acao = 'responder'; ia.mensagem1 = F.remarcar; ia.mensagem2 = ''; ia.mensagem3 = ''; }
    ia.cancel_op = 'limpar';
  // (Codex 30/11: o "não" só fala do cancelamento se respondeu a pergunta de cancelar; "não vou poder ir" depois do
  // lembrete "Você confirma?" abre o cancelar, não é um "quero manter".)
  } else if (nega && (!afirma || manterForte) && (perguntou || pendCancel || (ultima.includes('?') && (/cancel|desmarc/.test(u) || manterForte)))) {
    if (ia.acao === 'cancelar') { ia.mensagem1 = F.mantida(t); ia.mensagem2 = ''; ia.mensagem3 = ''; }
    if (ia.acao === 'cancelar' || ia.acao === 'responder') ia.acao = 'responder';
    ia.motivo = ia.motivo || 'Paciente decidiu manter a avaliação';
    ia.cancel_op = 'limpar';
  } else if (comEquipe) {
    // A equipe já assumiu: não conta tentativa, não pergunta de novo e não cancela sem pedido firme.
    if (ia.acao === 'cancelar' || /(posso|quer que eu|pode) cancel|cancelar[^.!?]*\?/.test(txtIA)) {
      ia.acao = 'responder'; ia.mensagem1 = F.equipe_cancelar_ja; ia.mensagem2 = ''; ia.mensagem3 = '';
    }
  } else {
    const tentativas = pendCancel ? (Number(f.cancelar_tentativas) || 0) + 1 : 0;
    if (pendCancel && tentativas >= 3) {
      ia.acao = 'humano';
      ia.mensagem1 = F.equipe_cancelar; ia.mensagem2 = ''; ia.mensagem3 = '';
      ia.motivo = 'Paciente falou em cancelar a avaliação de ' + t + ', mas não confirmou depois de 3 respostas. Confirme com o paciente antes de cancelar';
      ia.cancel_op = 'equipe';   // não apaga: marca "com a equipe" para o ciclo não recomeçar
    } else {
      if (ia.acao === 'cancelar') {
        ia.acao = 'responder';
        ia.mensagem1 = F.conf_cancelar(t); ia.mensagem2 = ''; ia.mensagem3 = '';
        ia.motivo = 'Confirmação antes de cancelar (pedida pelo fluxo)';
      }
      // 30/11 (decisão de 26/11: uma confirmação só): se a paciente mudou de assunto, a assistente só responde o que foi perguntado,
      // sem perguntar de novo do cancelamento. A pendência continua na ficha por 24 h: um "sim" ou "pode cancelar" depois ainda cancela.
      // Só conta tentativa quando houve de fato uma pergunta de cancelar nesta resposta.
      const perguntouAgora = ia.acao === 'responder' && (/cancel/.test(norm([ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' '))) || iaPerguntaEvento);
      ia.cancel_op = !pendCancel ? 'definir' : perguntouAgora ? 'somar' : 'manter';
    }
  }
}
const texto = [ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' ');
const ofereceHorario = /\b\d{1,2}h\b|\b\d{1,2}:\d{2}\b|\b\d{1,2}\s*[ap]\.?\s*m\b/i.test(texto);
// Se a resposta diz que vai passar o assunto ou verificar, a equipe tem de receber o aviso, mesmo que a IA tenha marcado "responder".
// Conferir horários não conta: isso a própria assistente faz.
const promete = /(vou|vamos|irei)\s+(passar|encaminhar|verificar|conferir|consultar|checar|perguntar)(?![^.!?]*hor[aá]rio)|j[aá] te (retorno|respondo|dou um retorno)|te dou um retorno|passar (a |o |sua |seu |essa |esta )?(mensagem|pedido|solicita)/i.test(texto);
if (ia.acao === 'responder' && promete) {
  ia.acao = 'humano';
  ia.motivo = ia.motivo || 'A assistente disse que ia passar ou verificar o assunto';
}
// Urgência relatada (sangramento, inchaço, febre, dor forte) sempre vai para a equipe, mesmo que a IA só tenha respondido.
// C3: vale para qualquer ação (se a IA ia marcar, cancelar etc., a mensagem dela é trocada por um aviso de que a equipe foi chamada).
// Pacote E (26/11): a resposta é SEMPRE a frase fixa, também quando a IA já tinha escolhido "humano" ou "responder"
// (em 25/11 a IA escreveu o próprio texto e prometeu encaixe no mesmo dia com a Dra. já fora).
if (ehUrgente(pend)) {
  const grave = /engolir|respirar|falta de ar|sem ar\b|garganta (fechando|inchad)|desmai/.test(norm(pend));
  ia.mensagem1 = grave ? F.urgencia_grave : F.urgencia; ia.mensagem2 = ''; ia.mensagem3 = '';
  if (!/^Paciente relatou possível urgência/.test(ia.motivo || '')) ia.motivo = 'Paciente relatou possível urgência' + (ia.motivo ? ' (' + ia.motivo + ')' : '');
  ia.acao = 'humano';
} else if (ehQueixaDor(pend)) {
  // Codex 30/11 (problema 3, casos D01 a D03): queixa de dor vai sempre para a dentista (decisão de 26/11), mesmo que a IA
  // tenha só respondido. Se a IA não passou para a equipe, ou prometeu encaixe, horário ou "melhoras", a resposta vira a frase
  // fixa de dor. Se ela já passou para a equipe com um texto sem promessa (com até 2 perguntas), o texto dela fica.
  const txtDor = norm([ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' '));
  const prometeErrado = /encaix|ainda hoje|hoje mesmo|mesmo dia|melhor(e|es|as)\b|\bhorario|\bvaga|agend|\b\d{1,2}h\b/.test(txtDor);
  if (ia.acao !== 'humano' || prometeErrado || !txtDor.trim()) { ia.mensagem1 = F.urgencia; ia.mensagem2 = ''; ia.mensagem3 = ''; }
  if (!/^Paciente relatou dor/.test(ia.motivo || '')) ia.motivo = 'Paciente relatou dor' + (ia.motivo ? ' (' + ia.motivo + ')' : '');
  ia.acao = 'humano';
} else {
  // 02/12 (caso Numio, pedido da Erica): mensagem de empresa, fornecedor, operadora ou cobrança que não é de paciente vai para
  // a equipe, com a frase neutra e curta. A assistente não nega relação com a empresa nem dá conselho ("procure o canal oficial").
  // Vale quando a IA já marcou o motivo "Empresa"/"Fornecedor", ou quando a mensagem tem sinal de empresa e a IA passou para a
  // equipe, recusou ou mandou procurar outro canal. Sinal muito forte (fornecedor, representante, renovação do número da
  // clínica) basta sozinho. Paciente pedindo nota fiscal ou recibo não entra aqui.
  const pE = norm(pend);
  const pacienteDoc = /nota fiscal|\bnf\b|recibo|reembolso|declarac/.test(pE);
  const empresaForte = /\bfornecedor|\brepresentante (comercial|da|do)\b|\bproposta comercial|\bparceria comercial|renova\w*[^.!?]{0,40}\b(numero|linha|telefone)\b|\b(numero|linha|telefone)\b[^.!?]{0,40}\bda clinica\b[^.!?]{0,40}\b(vence|vencimento|renova|expira|suspen|cancel|bloque)/.test(pE);
  const empresaTxt = empresaForte || /\bcnpj\b|\bfatura\b|\bboleto\b[^.!?]{0,30}\b(venc|pendente|atras)|\b(contrato|assinatura|plano|servico|dominio)\b[^.!?]{0,40}\b(vence|vencimento|renova|expira|suspen)|\batendimento ao cliente\b|\boperadora\b|\bsomos (a|da|do) |\baqui e (a|da|do) (empresa|equipe comercial|time)/.test(pE);
  const txtE = norm([ia.mensagem1, ia.mensagem2, ia.mensagem3].join(' '));
  const recusaOuDesvia = /canal oficial|canais oficiais|nao (temos|tenho|possuimos|ha) (nenhuma |nenhum )?(relacao|vinculo|contrato|parceria)|desconhec|nao reconhec|golpe|fraude|procure (diretamente|a empresa|o suporte|a operadora)|entre em contato (diretamente )?com (a empresa|o suporte|a operadora|eles)/.test(txtE);
  const empresaIA = /^\s*(empresa|fornecedor)\b/i.test(ia.motivo || '');
  if (empresaIA || (!pacienteDoc && empresaTxt && (empresaForte || ia.acao === 'humano' || recusaOuDesvia))) {
    ia.acao = 'humano'; ia.mensagem1 = F.empresa; ia.mensagem2 = ''; ia.mensagem3 = '';
    if (!empresaIA) ia.motivo = 'Empresa ou fornecedor (não é paciente)' + (ia.motivo ? ': ' + ia.motivo : '');
  }
}
let rota = 'responder';
// Decisões que não dependem do texto da IA (revisão Codex, item 4):
if (!['responder', 'humano', 'agendar', 'remarcar', 'cancelar'].includes(ia.acao)) rota = 'humano';
else if (copiloto) rota = ia.acao === 'humano' ? 'humano' : 'responder';   // copiloto: nunca vai para a agenda
else if (!agendaOk && (ia.acao === 'agendar' || ia.acao === 'remarcar' || ofereceHorario)) rota = 'sem_agenda';
else if (ia.acao === 'humano') rota = 'humano';
else if (ia.acao === 'agendar') rota = futura ? 'ja_marcada' : 'agenda';
else if (ia.acao === 'remarcar') rota = f.avaliacao_evento ? 'agenda' : 'sem_avaliacao';
else if (ia.acao === 'cancelar') rota = f.avaliacao_evento ? 'cancelar' : 'sem_avaliacao';
return [{ json: { ...ia, rota } }];
""", (3980, 0))
escolha(A, "Qual ação?", "rota", ["responder", "humano", "ja_marcada", "sem_avaliacao", "agenda", "cancelar", "sem_agenda"], (4220, 0))

code(A, "Validar o pedido de agenda", r"""
// O fluxo confere sozinho as regras da agenda (a IA pode errar): dia, horário, prazo, feriado, recesso,
// nome e telefone (ao marcar) e se o horário foi mesmo oferecido ou dito na conversa.
const R = __REGRAS__;
const tz = '__FUSO__';
const ia = $('Decidir a ação').first().json;
const f = $('Ler ficha e instruções (só a última responde)').first().json;
const fim = (passo, motivo) => [{ json: { passo, motivo: motivo || '' } }];
const d = new Date(ia.inicio);
if (!ia.inicio || isNaN(d.getTime())) return fim('invalido', 'sem horário válido');
const fmt = (dt, extra) => Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', ...extra })
  .formatToParts(dt).map(x => [x.type, x.value]));
const q = fmt(d, { weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
const hoje = fmt(new Date(), {});
const dow = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 }[q.weekday];
const data = q.year + '-' + q.month + '-' + q.day, md = q.month + '-' + q.day, hora = q.hour + ':' + q.minute;
const dias = Math.round((Date.UTC(+q.year, +q.month - 1, +q.day) - Date.UTC(+hoje.year, +hoje.month - 1, +hoje.day)) / 86400000);
const fer = R.feriados || [], blo = R.bloqueios || [];
let erro = '';
if (d.getUTCSeconds() || d.getUTCMilliseconds()) erro = 'horário com segundos fora da grade';
else if (d.getTime() < Date.now() + R.antecedencia_min_minutos * 60000) erro = 'horário já passou ou está perto demais';
else if (dias > R.antecedencia_max_dias) erro = 'além do prazo de ' + R.antecedencia_max_dias + ' dias';
else if (!R.dias_semana.includes(dow)) erro = 'dia da semana sem avaliação';
else if (!R.horarios.includes(hora)) erro = 'horário fora dos horários de avaliação';
else if (fer.includes(md) || fer.includes(data)) erro = 'feriado';
else if (blo.some(b => b.de <= b.ate ? (md >= b.de && md <= b.ate) : (md >= b.de || md <= b.ate))) erro = 'recesso';
if (erro) return fim('invalido', erro);
if (ia.acao === 'agendar') {
  const nome = String(ia.nome_completo || f.nome_completo || '').trim();
  const tel = String(ia.telefone_contato || f.telefone_contato || '').replace(/\D/g, '');
  if (nome.split(/\s+/).filter(Boolean).length < 2 || tel.length < 10) return fim('dados', 'falta nome completo ou telefone');
}
// O horário precisa ter aparecido na conversa (oferta da assistente ou fala do paciente): data e hora.
const conversa = String(f.conversa || '') + '\n' + String(f.pendente || '');
const dd = String(+q.day), mm = String(+q.month), hh = String(+q.hour);
// INICIO-DATAS
// Pacote A (18/11, revisão do Codex): data e hora precisam aparecer JUNTAS, na mesma mensagem (da assistente ou da paciente),
// e a hora tem de ficar ligada a essa data (não vale juntar o dia de uma opção com a hora de outra). Vale a mensagem mais
// recente que fala de dia ou hora: se ela traz outro dia ou outra hora, o pedido é recusado; se só repete o dia, a hora
// ou o dia da semana do pedido ("pode ser às 9h", "a de quinta"), procura o par completo nas mensagens anteriores.
// Uma recusa da paciente depois da oferta ("não quero", "não posso", "outro horário") também invalida a oferta.
// Minutos, mês e ano precisam bater. Aceita hoje/amanhã/depois de amanhã (today/tomorrow, hoy/mañana/pasado mañana)
// pela data de hoje na clínica. Formatos: 19/11, 19.11, 19-11, 11/19 (EUA, só com dia > 12), 2026-11-19, "dia 19",
// "19 de novembro", "Nov 19", "19th of November", "Thursday 19", "the 19th", "el 19". Um 19 solto não vale.
const normD = x => String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const mi = String(q.minute || '00').padStart(2, '0');
const hojeTz = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: '__FUSO__', year: 'numeric', month: '2-digit', day: '2-digit' })
  .formatToParts(new Date()).map(x => [x.type, x.value]));
const ano = String(q.year || hojeTz.year);
const diasAteCand = Math.round((Date.UTC(+ano, +mm - 1, +dd) - Date.UTC(+hojeTz.year, +hojeTz.month - 1, +hojeTz.day)) / 86400000);
const dowCand = new Date(Date.UTC(+ano, +mm - 1, +dd)).getUTCDay();
const MESES = [
  ['janeiro', 'jan', 'january', 'enero', 'ene'], ['fevereiro', 'fev', 'february', 'feb', 'febrero'],
  ['março', 'marco', 'mar', 'march', 'marzo'], ['abril', 'abr', 'april', 'apr'], ['maio', 'mai', 'may', 'mayo'],
  ['junho', 'jun', 'june', 'junio'], ['julho', 'jul', 'july', 'julio'], ['agosto', 'ago', 'august', 'aug'],
  ['setembro', 'set', 'september', 'sep', 'sept', 'septiembre', 'setiembre'], ['outubro', 'out', 'october', 'oct', 'octubre'],
  ['novembro', 'nov', 'november', 'noviembre'], ['dezembro', 'dez', 'december', 'dec', 'diciembre', 'dic']
];
// [nomes por extenso, abreviações], 0 = domingo. "segunda opção" não é segunda-feira.
const SEMANAS = [
  ['domingo|sunday', 'dom|sun'], ['segunda(?!\\s+(?:op|alternativ|vez|via|chance))|monday|lunes', 'seg|mon'],
  ['ter[cç]a|tuesday|martes', 'ter|tues?'], ['quarta|wednesday|mi[eé]rcoles', 'qua|wed'],
  ['quinta|thursday|jueves', 'qui|thu|thur|thurs'], ['sexta|friday|viernes', 'sex|fri'], ['s[aá]bado|saturday', 's[aá]b|sat']
];
const L = '[a-zà-ú]';
const SEM_TODAS = '(?:' + SEMANAS.map(s => s.join('|')).join('|') + ')';
const SEM_LONGA = '(?:' + SEMANAS.map(s => s[0]).join('|') + ')';
const MES_TODOS = '(?:' + MESES.flat().join('|') + ')';
const Mc = '(?:' + MESES[+mm - 1].join('|') + ')';
const OUTROS = '(?:' + MESES.filter((_, i) => i !== +mm - 1).flat().filter(x => x !== 'may').join('|') + ')';
const SUF = '(?:st|nd|rd|th|º|°)?';
const D = '0?' + dd;
const NAO_HORA = '(?!\\d)(?!\\s*(?:[:h/]|hs\\b|horas?\\b|[ap]\\.?\\s*m\\b|in the\\b|o.?clock))';  // depois do dia não pode vir hora
const NAO_OUTRO = '(?!(?:st|nd|rd|th|º|°)?\\.?,?\\s*(?:of\\s+|de\\s+|del\\s+)?(?:the\\s+)?' + OUTROS + '(?!' + L + '))(?!\\s*[/.\\-]\\s*\\d)'; // "dia 19 de dezembro"
const ANO_OK = '(?!,?\\s*(?:de\\s+|del\\s+)?(?!' + ano + '(?!\\d))\\d{4}(?!\\d))';  // ano escrito diferente do pedido
const mesDepois = '\\s*(?:of\\s+|de\\s+|del\\s+)?(?:the\\s+)?' + Mc + '(?!' + L + ')';
const padroes = [
  '(?<![\\d:.,/])(?<!R\\$\\s{0,2})' + D + '\\s*[/.\\-]\\s*0?' + mm + '(?!\\d)(?!\\s*[/.\\-]\\s*(?!(?:' + ano + '|' + ano.slice(2) + ')(?!\\d))\\d)', // 19/11, 19.11, 19-11, 19/11/2026
  '\\b' + ano + '-0?' + mm + '-' + D + '(?!\\d)',                                     // 2026-11-19
  '(?<!' + L + ')d[ií]a\\s+' + D + NAO_HORA + NAO_OUTRO,                               // dia 19, día 19
  '(?<![\\d:.,/])' + D + SUF + mesDepois + ANO_OK,                                    // 19 de novembro, 19th of November, 19 Nov
  '(?<!' + L + ')' + Mc + '\\.?,?\\s*(?:the\\s+)?' + D + SUF + '(?!\\d)(?!:\\d)' + ANO_OK, // Nov 19, November 19th
  '(?<!' + L + ')' + SEM_TODAS + '(?:-feira)?\\.?,?\\s+(?:the\\s+|el\\s+|dia\\s+)?' + D + SUF + NAO_HORA + NAO_OUTRO, // quinta 19, jueves 19
  '(?<!' + L + ')(?:the|el)\\s+' + D + SUF + NAO_HORA + NAO_OUTRO,                     // the 19th, el 19
  '(?<![\\d:.,/])' + D + '(?:st|nd|rd|th)\\b' + NAO_OUTRO + '(?!\\s+(?:installment|payment|parcela|row|floor|time|try|attempt|birthday|anniversary))' // 19th
];
if (+dd > 12) padroes.push('(?<![\\d:.,/])0?' + mm + '\\s*/\\s*' + D + '(?!\\d)');  // 11/19 só pode ser mês/dia
const RELATIVAS = [
  [0, '(?<!' + L + ')(?:hoje|today|hoy)(?!' + L + ')'],
  [1, '(?<!' + L + ')(?<!depois de )(?<!after )(?<!pasado )(?<!(?:la|esta|de)\\s)(?:amanh[ãa]|tomorrow|ma[ñn]ana)(?!' + L + ')'],
  [2, '(?<!' + L + ')(?:depois de amanh[ãa]|pasado ma[ñn]ana|day after tomorrow)(?!' + L + ')']
];
const fontesCand = padroes.concat(RELATIVAS.filter(r => r[0] === diasAteCand).map(r => r[1]));
const spans = (texto, fontes) => fontes.flatMap(p => [...String(texto).matchAll(new RegExp(p, 'gi'))].map(m => [m.index, m.index + m[0].length]));
const temDataNaConversa = texto => spans(texto, fontesCand).length > 0;
// Qualquer menção de dia (para saber se a mensagem fala de OUTRO dia) e de hora.
const RE_DATA = new RegExp([
  '(?<![\\d:.,/])\\d{1,2}\\s*[/.\\-]\\s*\\d{1,2}(?:\\s*[/.\\-]\\s*\\d{2,4})?(?![\\d:])',
  '\\b\\d{4}-\\d{1,2}-\\d{1,2}\\b',
  '(?<!' + L + ')d[ií]a\\s+\\d{1,2}(?!\\d)(?!\\s*(?:h|hs|horas?)(?!' + L + '))',
  '(?<![\\d:.,/])\\d{1,2}(?:st|nd|rd|th|º|°)?\\s*(?:of\\s+|de\\s+|del\\s+)?(?:the\\s+)?' + MES_TODOS + '(?!' + L + ')',
  '(?<!' + L + ')' + MES_TODOS + '\\.?,?\\s*(?:the\\s+)?\\d{1,2}(?:st|nd|rd|th)?(?![\\d:])',
  '(?<!' + L + ')(?:the|el)\\s+\\d{1,2}(?:st|nd|rd|th|º)?(?![\\d:])(?!\\s*(?:[ap]\\.?\\s*m|h\\b|hs\\b|horas?))',
  '(?<![\\d:.,/])\\d{1,2}(?:st|nd|rd|th)(?!' + L + ')',
  '(?<!' + L + ')' + SEM_LONGA + '(?:-feira)?(?!' + L + ')',
  '(?<!' + L + ')(?:hoje|today|hoy|amanh[ãa]|tomorrow|day after tomorrow|depois de amanh[ãa]|pasado ma[ñn]ana)(?!' + L + ')',
  '(?<!' + L + ')(?<!(?:la|esta|de)\\s)ma[ñn]ana(?!' + L + ')'
].join('|'), 'gi');
const RE_HORA = new RegExp([
  '(?<!' + L + ')(?:às|as|a\\s+las|at)\\s+\\d{1,2}(?:\\s*[:h]\\s*\\d{2})?(?:\\s*(?:hs?(?![a-z\\d])|horas?\\b|[ap]\\.?\\s*m\\b\\.?))?',
  '(?<![\\d:./,])\\d{1,2}(?::\\d{2})?\\s*[ap]\\.?\\s*m\\b\\.?',
  '(?<![\\d:./,])\\d{1,2}\\s*hs?(?:\\s*\\d{2})?(?![a-z\\d])',
  '(?<![\\d:./,])\\d{1,2}:\\d{2}(?!\\d)',
  '(?<![\\d:./,])\\d{1,2}\\s*horas?\\b'
].join('|'), 'gi');
// Lê a hora de uma menção: [hora 0 a 23, minutos]. "at 4" sem am/pm pode ser 4h ou 16h; "a las 4 de la tarde" = 16h.
const lerHora = (t, depois) => {
  const s = t.toLowerCase(), n = s.match(/(\d{1,2})(?:\s*(?::|h)\s*(\d{2}))?/);
  if (!n) return [];
  let h = +n[1]; const m = n[2] ? +n[2] : 0;
  const ap = s.match(/([ap])\.?\s*m/);
  if (ap) return h > 12 ? [] : [[h % 12 + (ap[1] === 'p' ? 12 : 0), m]];
  if (/^at\s/.test(s) && h <= 12) return [[h, m], [h % 12 + 12, m]];
  if (h < 12 && /^\s*(?:da|de la|à|a|in the)\s+(?:tarde|noite|noche|afternoon|evening)/.test(String(depois).toLowerCase())) h += 12;
  return [[h, m]];
};
const juntar = lista => lista.sort((a, b) => a.i - b.i || b.f - a.f).reduce((acc, x) => {
  const u = acc[acc.length - 1];
  if (u && x.i < u.f) { u.f = Math.max(u.f, x.f); u.cand = u.cand || x.cand; } else acc.push({ ...x });
  return acc;
}, []);
const SO_SEMANA = new RegExp('^' + SEM_TODAS + '(?:-feira)?$', 'i');
const DOW_LONGA = SEMANAS.map(s => new RegExp('^(?:' + s[0] + ')(?:-feira)?$', 'i'));
function mencoes(b) {
  const cand = spans(b, fontesCand);
  let datas = [...b.matchAll(RE_DATA)].map(m => ({ tipo: 'data', i: m.index, f: m.index + m[0].length, cand: false }))
    .concat(cand.map(([i, f]) => ({ tipo: 'data', i, f, cand: true })));
  datas = juntar(datas).map(x => ({ ...x, cand: x.cand || cand.some(([i, f]) => i < x.f && f > x.i) }));
  // dia da semana sozinho: vale como o pedido se for o mesmo dia da semana; colado numa data, faz parte dela
  datas.forEach(x => { const t = b.slice(x.i, x.f).trim(); x.semana = SO_SEMANA.test(t); if (x.semana && !x.cand) x.cand = !!DOW_LONGA[dowCand] && DOW_LONGA[dowCand].test(t); });
  datas = datas.filter((x, k) => {
    if (!x.semana) return true;
    const viz = [datas[k - 1], datas[k + 1]].filter(Boolean).filter(y => !y.semana);
    return !viz.some(y => /^[\s,.\-]*(?:feira[\s,.]*)?$/i.test(y.i > x.i ? b.slice(x.f, y.i) : b.slice(y.f, x.i)));
  });
  const horas = juntar([...b.matchAll(RE_HORA)].map(m => ({ tipo: 'hora', i: m.index, f: m.index + m[0].length })))
    .map(x => ({ ...x, cand: lerHora(b.slice(x.i, x.f), b.slice(x.f, x.f + 20)).some(([h, m]) => h === +hh && m === +mi) }));
  return { datas, horas };
}
// Cada hora pertence à data mais próxima antes dela (português e espanhol: "19/11 às 9h"); se entre as duas houver
// "ou/or/o/y/e", pertence à data seguinte ("11am on Nov 19 or 4pm on Nov 24").
const SEP = /(?:^|[^a-zà-ú])(?:ou|or|o|y|e|and)(?![a-zà-ú])|;/i;
function parNaMensagem(b, mc) {
  return mc.horas.filter(h => h.cand).some(h => {
    const antes = mc.datas.filter(x => x.f <= h.i).pop(), depois = mc.datas.find(x => x.i >= h.f);
    let dono;
    if (antes && !SEP.test(b.slice(antes.f, h.i))) dono = antes;
    else if (depois && !SEP.test(b.slice(h.f, depois.i))) dono = depois;
    else dono = antes || depois;
    return !!(dono && dono.cand);
  });
}
const NEGA = /\b(nao|no)\s+(quero|posso|consigo|da|vou|puedo|quiero|me sirve|funciona|serve|pode|podera|tenho como|marque|marca|marcar|agende|agenda|agendar|reserve|reservar|confirme|marques|agendes|reserves|lo agende|lo marque)\b|\b(can'?t|cannot|doesn'?t work|won'?t work|not good|don'?t (book|schedule|reserve|confirm)|do not (book|schedule|reserve|confirm))\b|\b(outro|otro)\s+(horario|dia)\b|\banother (time|day|slot)\b|\bnenhum\b|\bninguno\b|\bainda nao\b|\baun no\b|\btodavia no\b|\bnot yet\b|\bhold off\b|\b(espera|espere|aguarde|wait)\b/;
const ehAssistente = b => /^(__ASSISTENTE__|Doutora)\b/.test(b);
// C2 (19/11): a negativa da própria mensagem da paciente vale (cada trecho entre ponto, "mas", "pero", "but" é conferido sozinho).
function parNaMensagemLivre(b) {
  const trechos = b.split(/\.(?!\d)|(?<!\d)\.|[;!]|,\s*(?=(?:pode|poderia|podemos|tem como|que tal|e se|puede|podemos|can|could|how about|what about)\b)|\b(?:mas|pero|but|porem|embora)\b/i).map(x => x.trim()).filter(Boolean);
  return trechos.some(tr => {
    const mt = mencoes(tr);
    return (mt.datas.length || mt.horas.length) && parNaMensagem(tr, mt) && !NEGA.test(normD(tr));
  });
}
function parNaConversa(texto) {
  const blocos = String(texto).split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('---'));
  let negou = false;
  for (let k = blocos.length - 1; k >= Math.max(0, blocos.length - 40); k--) {
    const b = blocos[k], mc = mencoes(b);
    if (!mc.datas.length && !mc.horas.length) {
      if (!ehAssistente(b) && NEGA.test(normD(b))) negou = true;
      continue;
    }
    if (parNaMensagem(b, mc)) {
      if (ehAssistente(b)) return !negou;                      // horário oferecido pela assistente
      return !negou && parNaMensagemLivre(b);                  // pedido da paciente, sem negativa no mesmo trecho
    }
    if (!mc.datas.concat(mc.horas).every(x => x.cand)) return false;   // fala de outro dia ou outra hora
  }
  return false;
}
// FIM-DATAS
const temData = temDataNaConversa(conversa);
const horaSolta = [...conversa.matchAll(RE_HORA)].some(m => lerHora(m[0], conversa.slice(m.index + m[0].length, m.index + m[0].length + 20)).some(([h, m2]) => h === +hh && m2 === +mi));
// temHora só vale se a hora estiver ligada à data pedida (ou se não houver data nenhuma, para o teste da hora sozinha).
const temHora = horaSolta && (!temData || parNaConversa(conversa));
if (!temData || !temHora) return fim('invalido', 'horário que não foi oferecido nem pedido na conversa');
return fim('ok');
""", (4460, 300))
escolha(A, "Resultado da validação", "passo", ["ok", "dados", "invalido"], (4700, 300))
pg(A, "Reservar o horário (trava de 5 min)", r"""
-- Duas conversas não pegam a mesma vaga: quem chega primeiro segura o horário por 5 minutos (as chamadas ao Google têm limite de 30 s) (o evento criado depois passa a aparecer na agenda).
WITH limpa AS (DELETE FROM reservas_horario WHERE criado < now() - interval '1 day'),
t AS (
  INSERT INTO reservas_horario (inicio, telefone, criado) VALUES ($1::timestamptz, $2::text, now())
  ON CONFLICT (inicio) DO UPDATE SET telefone = EXCLUDED.telefone, criado = now()
  WHERE reservas_horario.telefone = EXCLUDED.telefone OR reservas_horario.criado < now() - interval '5 minutes'
  RETURNING 1
)
SELECT EXISTS (SELECT 1 FROM t) AS reservado;
""", "[ $('Decidir a ação').first().json.inicio, $('Ler ficha e instruções (só a última responde)').first().json.telefone ]", (4940, 300))
se(A, "Conseguiu reservar?", cond("={{ $json.reservado }}", "true", typ="boolean"), (5180, 300))
http(A, "Conferir se o horário segue livre", "POST", GCAL + "/freeBusy", (5420, 200), cred="google", timeout=30000,
     onError="continueRegularOutput",
     body_expr="{ timeMin: $('Decidir a ação').first().json.inicio, timeMax: new Date(new Date($('Decidir a ação').first().json.inicio).getTime() + __DURACAO_MS__).toISOString(), timeZone: '" + TZ + "', items: [{ id: '__CALENDARIO__' }] }")
code(A, "Horário livre?", r"""
const ia = $('Decidir a ação').first().json;
const r = $input.first().json || {};
const prim = (r.calendars && r.calendars['__CALENDARIO__']) || {};
const busy = prim.busy;
const ini = new Date(ia.inicio);
let passo;
if (!Array.isArray(busy) || (Array.isArray(prim.errors) && prim.errors.length) || isNaN(ini.getTime())) passo = 'erro';
else if (busy.length > 0) passo = 'ocupado';
else passo = ia.acao === 'remarcar' ? 'mudar' : 'criar';
return [{ json: { passo, inicio: ia.inicio, fim: isNaN(ini.getTime()) ? '' : new Date(ini.getTime() + __DURACAO_MS__).toISOString(), titulo: ia.titulo } }];
""", (4700, 300))
escolha(A, "Próximo passo na agenda", "passo", ["criar", "mudar", "ocupado", "erro"], (4940, 300))
http(A, "Criar a avaliação na agenda", "POST", GCAL_EVENTOS, (5180, 200), cred="google", timeout=30000,
     onError="continueRegularOutput",
     body_expr="{ summary: $json.titulo, location: $('Ler ficha e instruções (só a última responde)').first().json.local_avaliacao, "
               "description: 'Marcado pela __ASSISTENTE__ pelo WhatsApp. Paciente: ' + ($('Decidir a ação').first().json.nome_completo || $('Ler ficha e instruções (só a última responde)').first().json.nome_completo || $('Decidir a ação').first().json.nome_paciente || $('Ler ficha e instruções (só a última responde)').first().json.nome_paciente || '') + '. Telefone de contato: ' + ($('Decidir a ação').first().json.telefone_contato || $('Ler ficha e instruções (só a última responde)').first().json.telefone_contato || $('Ler ficha e instruções (só a última responde)').first().json.telefone) + '. WhatsApp: ' + $('Ler ficha e instruções (só a última responde)').first().json.telefone, "
               "start: { dateTime: $json.inicio, timeZone: '" + TZ + "' }, end: { dateTime: $json.fim, timeZone: '" + TZ + "' } }")
http(A, "Mudar a avaliação na agenda", "PATCH",
     "=" + GCAL_EVENTOS + "/{{ $('Ler ficha e instruções (só a última responde)').first().json.avaliacao_evento }}",
     (5180, 400), cred="google", timeout=30000, onError="continueRegularOutput",
     body_expr="{ summary: $json.titulo, start: { dateTime: $json.inicio, timeZone: '" + TZ + "' }, end: { dateTime: $json.fim, timeZone: '" + TZ + "' } }")
http(A, "Cancelar a avaliação na agenda", "DELETE",
     "=" + GCAL_EVENTOS + "/{{ $('Ler ficha e instruções (só a última responde)').first().json.avaliacao_evento }}",
     (4460, 600), cred="google", timeout=30000, onError="continueRegularOutput")

# Resultado: cada caminho monta o mesmo formato (mensagens, ficha, avisos para a equipe).
RESULTADO_JS = COMUM_JS + r"""
const TIPO = '__TIPO__';
const ia = $('Decidir a ação').first().json;
const f = $('Ler ficha e instruções (só a última responde)').first().json;
const j = $input.first().json || {};
const tel = f.telefone;
const nome = ia.nome_paciente || f.nome_paciente || f.nome || '';
const pend = (f.pendente || '').trim();
const quem = 'Paciente: ' + nome + ' (' + tel + ')';
const lg = 'pt';   // 24/11: só português
const F = FRASES[lg];
const espera = F.espera;
function quando(iso) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('pt-BR', { timeZone: '__FUSO__', day: '2-digit', month: '2-digit', hour: 'numeric', minute: '2-digit', hourCycle: 'h23' })
    .formatToParts(new Date(iso)).map(x => [x.type, x.value]));
  return p.day + '/' + p.month + ' às ' + Number(p.hour) + ':' + p.minute;
}
let m = [ia.mensagem1, ia.mensagem2, ia.mensagem3];
let aval = 'manter', aval_inicio = '', aval_texto = '', aval_evento = '', fechamento = '';
const avisos = [];
let aviso_humano = '', motivo_humano = '', complemento = '', recusas = 'manter';
let cancel_op = ia.cancel_op || 'manter';   // Pacote E: pendência de cancelamento na ficha
let tipo = TIPO;
if (tipo === 'agenda') {
  if (j.error) tipo = 'falha';
  else if ((ia.acao === 'agendar' || ia.acao === 'remarcar') && !j.id) tipo = 'falha';   // Google não devolveu o evento
  else tipo = { agendar: 'marcado', remarcar: 'remarcado', cancelar: 'cancelado' }[ia.acao] || 'falha';
}
const verbo = { agendar: 'marcar', remarcar: 'remarcar', cancelar: 'cancelar' }[ia.acao] || ia.acao;
switch (tipo) {
  case 'humano': {
    // Pacote A (A1, 18/11): só deixa de avisar quando a mensagem nova é uma confirmação pura (ok, obrigada, valeu, 👍...).
    // Informação nova gera aviso (ou complemento, se o assunto é o mesmo do último aviso). Urgência sempre gera aviso novo.
    // Complementos: no máximo 1 a cada 15 minutos por paciente (Camila recebeu 5).
    const idade = f.ultimo_aviso_humano ? Date.now() - new Date(f.ultimo_aviso_humano).getTime() : Infinity;
    const idadeComp = f.ultimo_complemento ? Date.now() - new Date(f.ultimo_complemento).getTime() : Infinity;
    const urgente = ehUrgente(pend);
    const CONFIRMA = new Set(['ok', 'okay', 'okk', 'obrigado', 'obrigada', 'obg', 'muito', 'valeu', 'vlw', 'blz', 'beleza', 'certo',
      'combinado', 'thanks', 'thank', 'you', 'gracias', 'muchas', 'perfecto', 'vale']);
    const pal = norm(pend).replace(/[\u{1F44D}\u{1F64F}\u{1F3FB}-\u{1F3FF}️]/gu, ' ').replace(/[!.,;]+/g, ' ').split(/\s+/).filter(Boolean);
    const pura = !!pend && !pend.includes('?') && pal.every(w => CONFIRMA.has(w))
      && (pal.length === 0 || pal.some(w => !['muito', 'you', 'muchas'].includes(w)));
    if (!urgente && pura && idade < 15 * 60000) break;
    const GENERICAS = new Set(['paciente', 'clinica', 'fechada', 'aberta', 'suzana', 'passar', 'verificar', 'retorna', 'retorno',
      'abrir', 'quando', 'amanha', 'pediu', 'perguntou', 'pergunta', 'sobre', 'saber', 'equipe', 'informacao', 'nesta', 'dessa', 'desta']);
    const palavras = x => new Set(norm(x).split(/[^a-z0-9]+/).filter(w => w.length > 4 && !GENERICAS.has(w)));
    const pa = palavras(ia.motivo), pb = palavras(f.ultimo_motivo_humano);
    const comum = [...pa].filter(w => pb.has(w)).length;
    if (!urgente && idade < 90 * 60000 && pa.size && pb.size && comum / Math.min(pa.size, pb.size) >= 0.6) {
      if (pura || idadeComp < 15 * 60000) break;
      aviso_humano = 'sim'; complemento = 'sim';
      motivo_humano = f.ultimo_motivo_humano || ia.motivo || '';
      avisos.push('*Complemento do aviso anterior*\n' + quem + '\nMensagem nova: ' + pend + '\nMotivo: ' + ia.motivo);
      break;
    }
    aviso_humano = 'sim';
    motivo_humano = ia.motivo || '';
    avisos.push((urgente ? '*URGENTE: chamar uma pessoa agora*' : '*Chamar uma pessoa*') + '\n' + quem + '\nMensagem: ' + pend + '\nMotivo: ' + ia.motivo + '\n\nO que a __ASSISTENTE__ respondeu:\n' + m.filter(Boolean).join(' '));
    break;
  }
  case 'ja_marcada':
    m = F.ja_marcada(quandoLg(f.avaliacao_inicio, lg, f.avaliacao_texto)).concat(['']);
    break;
  case 'sem_avaliacao':
    m = [F.sem_avaliacao, '', ''];
    avisos.push('*Pedido de ' + ia.acao + ' sem avaliação registrada*\n' + quem + '\nMensagem: ' + pend + '\nConfira a agenda e responda o paciente.');
    break;
  case 'sem_agenda':
    m = [F.sem_agenda, '', ''];
    avisos.push('*Agenda do Google não respondeu*\n' + quem + '\nMensagem: ' + pend + '\nResponda o paciente com os horários.');
    break;
  case 'ocupado':
  case 'invalido': {
    // Pacote A (A2): conta as recusas seguidas na ficha. Na 1ª, explica (ou pede a data por extenso, se o problema foi
    // não reconhecer o dia); da 2ª em diante, não repete a recusa: diz que a equipe vai confirmar e avisa a equipe.
    const n = (Number(f.recusas_agenda) || 0) + 1;
    recusas = 'somar';
    const motivoTec = tipo === 'ocupado' ? 'horário ocupado na agenda' : (j.motivo || '-');
    const pedido = ia.inicio && !isNaN(new Date(ia.inicio).getTime()) ? quando(ia.inicio) : '(sem horário válido)';
    if (n >= 2) {
      m = [F.equipe, '', ''];
      if (n === 2 || (n - 2) % 3 === 0) {
        aviso_humano = 'sim';
        motivo_humano = 'Pedido de horário recusado ' + n + ' vezes seguidas';
        avisos.push('*Confirmar horário com o paciente (' + n + 'ª recusa seguida)*\n' + quem + '\nHorário pedido: ' + pedido +
          '\nMotivo técnico: ' + motivoTec + '\nMensagem: ' + pend + '\nO paciente recebeu: ' + F.equipe);
      }
    } else if (tipo === 'ocupado') m = [F.ocupado, F.outras, ''];
    else if (/conversa|sem horário válido/.test(j.motivo || '')) m = [F.formato, F.formato2, ''];
    else m = [F.invalido, F.outras, ''];
    break;
  }
  case 'dados':
    m = F.dados.concat(['']);
    break;
  case 'falha':
    m = [espera, '', ''];
    avisos.push('*Falha ao ' + verbo + ' na agenda*\n' + quem + (f.avaliacao_texto ? '\nAvaliação atual: ' + f.avaliacao_texto : '') + (ia.inicio ? '\nHorário pedido: ' + ia.inicio : '') + '\nO paciente recebeu: ' + espera);
    break;
  case 'marcado':
    aval = 'definir'; aval_inicio = ia.inicio; aval_texto = quando(ia.inicio); aval_evento = j.id || ''; recusas = 'zerar'; cancel_op = 'limpar';
    fechamento = ia.fechamento;
    avisos.push('*Nova avaliação marcada*\n' + ia.titulo + '\nQuando: ' + aval_texto + '\n' + quem +
      '\nNome completo: ' + (ia.nome_completo || f.nome_completo || '-') + '\nTelefone de contato: ' + (ia.telefone_contato || f.telefone_contato || tel));
    break;
  case 'remarcado':
    aval = 'definir'; aval_inicio = ia.inicio; aval_texto = quando(ia.inicio); recusas = 'zerar'; cancel_op = 'limpar';
    avisos.push('*Avaliação remarcada*\nDe: ' + f.avaliacao_texto + '\nPara: ' + aval_texto + '\n' + quem);
    break;
  case 'cancelado':
    aval = 'limpar'; recusas = 'zerar'; cancel_op = 'limpar';
    avisos.push('*Avaliação cancelada*\n' + f.avaliacao_texto + '\n' + quem);
    break;
}
m = m.map(x => (x || '').trim());
// Copiloto (22/11): a resposta fica guardada esperando o dentista; na conversa entra marcada "[aguardando aprovação]".
const COPILOTO = !!$('Montar o pedido para a IA').first().json.copiloto;
// Avisos para a equipe primeiro: uma urgência não espera o "digitando" do paciente (revisão Codex).
const envios = avisos.map(a => ({ phone: f.aprovador, ref: tel, m1: a, sem_digitar: true }))
  .concat([{ phone: tel, m1: m[0], m2: m[1], m3: m[2] }]);
// Quanto tempo as mensagens deste turno levam para sair (o próximo turno espera, para a ordem não se misturar).
const envio_seg = (COPILOTO ? envios.filter(e => e.phone !== tel) : envios).reduce((t, e) => t + [e.m1, e.m2, e.m3].filter(Boolean)
  .reduce((u, b) => u + (e.sem_digitar ? 1 : Math.min(50, Math.max(4, Math.round(String(b).length / 4)))) + 1, 0), 0);
return [{ json: {
  telefone: tel, pend, pend_bruto: f.pendente || '', id_msg: f.ultimo_id,
  texto: (COPILOTO && m.some(Boolean) ? '[aguardando aprovação] ' : '') + m.filter(Boolean).join(' '),
  envio_seg: Math.min(180, envio_seg), motivo_humano, recusas, complemento,
  nome_ia: ia.nome_paciente, trat_ia: ia.tratamento, nome_completo: ia.nome_completo, tel_contato: ia.telefone_contato,
  aval, aval_inicio, aval_texto, aval_evento, aviso_humano,
  fechamento, envios: JSON.stringify(envios), cancel_op, cancel_evento: f.avaliacao_evento || ''
} }];
"""
RES = {}
for tipo, pos in [("responder", (4460, -600)), ("humano", (4460, -400)), ("ja_marcada", (4460, -200)),
                  ("sem_avaliacao", (4460, 0)), ("ocupado", (5420, 600)), ("falha", (5180, 800)),
                  ("invalido", (4940, 500)), ("dados", (4940, 700)),
                  ("agenda", (5420, 300)), ("sem_agenda", (4460, 900))]:
    RES[tipo] = code(A, "Resultado · " + tipo, RESULTADO_JS.replace("__TIPO__", tipo), pos)

pg(A, "Salvar conversa e ficha", r"""
UPDATE pacientes SET
  conversa = ltrim(right(conversa || E'\nPaciente: ' || $2::text || E'\n__ASSISTENTE__: ' || $3::text, 11000), E'\n'),
  pendente = CASE WHEN ultimo_id = $4::text THEN '' ELSE replace(pendente, $5::text, '') END,
  nome_paciente = coalesce(nullif($6::text, ''), nome_paciente),
  tratamento = coalesce(nullif($7::text, ''), tratamento),
  nome_completo = coalesce(nullif($14::text, ''), nome_completo),
  telefone_contato = coalesce(nullif($15::text, ''), telefone_contato),
  ultimo_aviso_humano = CASE WHEN $16::text = 'sim' THEN now() ELSE ultimo_aviso_humano END,
  ultimo_motivo_humano = CASE WHEN $16::text = 'sim' THEN $18::text ELSE ultimo_motivo_humano END,
  ultimo_complemento = CASE WHEN $20::text = 'sim' THEN now() ELSE ultimo_complemento END,
  recusas_agenda = CASE $19::text WHEN 'zerar' THEN 0 WHEN 'somar' THEN coalesce(recusas_agenda, 0) + 1 ELSE recusas_agenda END,
  envio_ate = now() + make_interval(secs => $17::int),
  avaliacao_inicio = CASE $8::text WHEN 'definir' THEN $9::text WHEN 'limpar' THEN NULL ELSE avaliacao_inicio END,
  avaliacao_texto = CASE $8::text WHEN 'definir' THEN $10::text WHEN 'limpar' THEN NULL ELSE avaliacao_texto END,
  avaliacao_evento = CASE $8::text WHEN 'definir' THEN coalesce(nullif($11::text, ''), avaliacao_evento) WHEN 'limpar' THEN NULL ELSE avaliacao_evento END,
  lembrete_evento = CASE WHEN $8::text IN ('definir', 'limpar') AND lembrete_evento = avaliacao_evento THEN NULL ELSE lembrete_evento END,
  cancelar_evento = CASE $21::text WHEN 'definir' THEN nullif($22::text, '') WHEN 'limpar' THEN NULL ELSE cancelar_evento END,
  cancelar_pedido_em = CASE $21::text WHEN 'definir' THEN now() WHEN 'limpar' THEN NULL ELSE cancelar_pedido_em END,
  cancelar_tentativas = CASE $21::text WHEN 'definir' THEN 0 WHEN 'limpar' THEN 0 WHEN 'somar' THEN coalesce(cancelar_tentativas, 0) + 1 WHEN 'equipe' THEN 99 ELSE cancelar_tentativas END,
  atualizado = now()
WHERE telefone = $1::text
  AND ultimo_id IS NOT NULL   -- 24/11: #reiniciar no meio da resposta (ultimo_id vira NULL): descarta, não traz a conversa velha de volta
  -- 02/12 (Codex item 12, pedido da Erica: "tem que esperar e então responder"): chegou mensagem nova da paciente enquanto esta
  -- resposta era preparada (ultimo_id mudou). Aí esta resposta é descartada: nada é salvo nem enviado, a fila (pendente) fica
  -- inteira e o turno da mensagem nova responde tudo junto. Exceção: se este turno já mexeu na agenda (marcou, remarcou ou
  -- cancelou), salva e envia, porque a agenda já mudou e a paciente precisa saber.
  AND (ultimo_id = $4::text OR $8::text IN ('definir', 'limpar'))
RETURNING telefone, ultimo_id, coalesce(avaliacao_evento, '') AS evento, $12::text AS fechamento, $13::text AS envios;
""", "[ $json.telefone, $json.pend, $json.texto, $json.id_msg, $json.pend_bruto, $json.nome_ia, $json.trat_ia, "
     "$json.aval, $json.aval_inicio, $json.aval_texto, $json.aval_evento, $json.fechamento, $json.envios, $json.nome_completo, $json.tel_contato, $json.aviso_humano, "
     "$json.envio_seg, $json.motivo_humano, $json.recusas, $json.complemento, $json.cancel_op, $json.cancel_evento ]", (5700, 0))
code(A, "Montar os envios", "return JSON.parse($input.first().json.envios).map(e => ({ json: e }));", (5940, -100))
chamar_envio(A, "Enviar ao paciente e à equipe", (6180, -100))

# ---------- copiloto (22/11): a resposta espera o dentista aprovar, o tempo que for ----------
se(A, "Copiloto?", cond("={{ $('Montar o pedido para a IA').first().json.copiloto }}", "true", typ="boolean"), (5820, -300))
code(A, "Preparar a sugestão (copiloto)", r"""
const s = $('Salvar conversa e ficha').first().json;
const f = $('Ler ficha e instruções (só a última responde)').first().json;
const ia = $('Decidir a ação').first().json;
const tel = s.telefone;
const envios = JSON.parse(s.envios || '[]');
const paciente = envios.find(e => e.phone === tel) || {};
const ms = [paciente.m1, paciente.m2, paciente.m3].map(x => String(x || '').trim());
return [{ json: {
  telefone: tel, nome: ia.nome_paciente || f.nome_paciente || f.nome || '', pedido: String(f.pendente || '').trim(),
  texto: ms.filter(Boolean).join(' '),   // igual ao que entrou na conversa depois de "[aguardando aprovação] "
  // Codex 30/11 (problema 5): "lem" = resposta ao lembrete que só é gravada se o dentista aprovar.
  envio: JSON.stringify({ m1: ms[0], m2: ms[1], m3: ms[2], ...(ia.lembrete_copiloto ? { lem: JSON.parse(ia.lembrete_copiloto) } : {}) }),
  avisos: JSON.stringify(envios.filter(e => e.phone !== tel)),
  aprovador: String(f.aprovador || '')
} }];
""", (6060, -400))
pg(A, "Guardar a sugestão para aprovar", r"""
-- Uma sugestão por paciente: a anterior que ainda esperava vira "substituída" (na conversa, marcada como não enviada).
WITH velhas AS (
  UPDATE copiloto_pendentes SET status = 'substituida', resolvido = now()
  WHERE telefone = $1::text AND status = 'pendente' RETURNING texto
),
nova AS (
  INSERT INTO copiloto_pendentes (telefone, nome, pedido, texto, envio) VALUES ($1::text, $2::text, $3::text, $4::text, $5::text)
  RETURNING codigo
),
cauda AS (SELECT E'\n__ASSISTENTE__: [aguardando aprovação] ' || $4::text AS t),
conv AS (
  UPDATE pacientes p SET conversa = replace(left(p.conversa, length(p.conversa) - length(c.t)),
      E'\n__ASSISTENTE__: [aguardando aprovação] ' || v.texto, E'\n__ASSISTENTE__: [não enviada, substituída] ' || v.texto) || c.t
  FROM (SELECT texto FROM velhas LIMIT 1) v, cauda c
  WHERE p.telefone = $1::text AND right(p.conversa, length(c.t)) = c.t
  RETURNING 1
)
SELECT (SELECT codigo FROM nova) AS codigo,
       (SELECT count(*) FROM copiloto_pendentes WHERE status = 'pendente' AND telefone <> $1::text) + 1 AS pendentes;
""", "[ $json.telefone, $json.nome, $json.pedido, $json.texto, $json.envio ]", (6300, -400))
code(A, "Montar o pedido de aprovação", r"""
const p = $('Preparar a sugestão (copiloto)').first().json;
const g = $input.first().json;
const avisos = JSON.parse(p.avisos || '[]');
const env = JSON.parse(p.envio);
const ms = [env.m1, env.m2, env.m3].filter(Boolean);
const saida = avisos.map(e => ({ json: e }));
if (ms.length && p.aprovador) {
  const cod = 'C' + g.codigo;
  saida.push({ json: { phone: p.aprovador, ref: p.telefone, sem_digitar: true,
    m1: '*Aprovar resposta ' + cod + '* · ' + (p.nome || 'Paciente') + ' (final ' + String(p.telefone).slice(-4) + ')\n' +
      'Paciente: ' + (p.pedido || '(sem texto)') + '\n\nSugestão da __ASSISTENTE__:\n' + ms.join('\n') + '\n\n' +
      'Responda *ok* para enviar, *não* para não enviar nada, ou escreva o texto exato que vai para a paciente.' +
      (Number(g.pendentes) > 1 ? '\nHá ' + g.pendentes + ' respostas esperando: comece pelo código (ex.: "' + cod + ' ok").' : '') } });
}
return saida;
""", (6540, -400))
chamar_envio(A, "Enviar o pedido de aprovação", (6780, -400))

# O dentista respondeu (do WhatsApp dele para o da clínica): ok, não, ou o texto certo.
pg(A, "Ler respostas esperando aprovação", r"""
WITH novo AS (   -- reenvio do mesmo id do Whapi: não aplica duas vezes
  INSERT INTO mensagens_recebidas (id, telefone) VALUES ($2::text, $1::text) ON CONFLICT (id) DO NOTHING RETURNING id
)
SELECT (SELECT count(*) FROM novo) AS nova,
       coalesce((SELECT json_agg(json_build_object('codigo', codigo, 'telefone', telefone, 'nome', nome, 'texto', texto, 'envio', envio)
                 ORDER BY codigo) FROM copiloto_pendentes WHERE status = 'pendente'), '[]'::json) AS lista;
""", "[ $json.telefone, $json.id ]", (1340, -900))
code(A, "Entender a resposta do dentista", r"""
const msg = $('Decidir caminho').first().json;
const r = $input.first().json;
if (!Number(r.nova)) return [];
const lista = (typeof r.lista === 'string' ? JSON.parse(r.lista) : r.lista) || [];
const resp = (acao, extra) => [{ json: { acao, aprovador: msg.telefone, ...extra } }];
const responder = (texto, ref) => resp('responder', { m1: texto, ref: ref || (lista[0] && lista[0].telefone) || '' });
const bruto = String(msg.texto || '').trim();
if (!bruto) return responder('Não consegui ler. Responda por texto: *ok*, *não* ou o texto exato para a paciente.');
// Código "C7" em qualquer lugar (sozinho); o resto é a decisão.
const mc = bruto.match(/(?:^|\s)\*?[Cc]\s?(\d{1,9})\*?(?=$|[\s:,.!;-])/);
const resto = (mc ? (bruto.slice(0, mc.index) + ' ' + bruto.slice(mc.index + mc[0].length)) : bruto).replace(/^[\s:,.;-]+|[\s]+$/g, '').trim();
const quem = x => (x.nome || 'paciente') + ' (final ' + String(x.telefone).slice(-4) + ')';
if (!lista.length) return responder('Não há nenhuma resposta da __ASSISTENTE__ esperando aprovação agora.');
let alvo;
if (mc) {
  alvo = lista.find(x => String(x.codigo) === mc[1]);
  if (!alvo) return responder('A resposta C' + mc[1] + ' não está mais esperando (já foi resolvida ou trocada por uma mais nova). Esperando agora: ' + lista.map(x => 'C' + x.codigo + ' ' + quem(x)).join(', ') + '.');
} else if (lista.length === 1) alvo = lista[0];
else return responder('Há ' + lista.length + ' respostas esperando. Comece pelo código: ' + lista.map(x => 'C' + x.codigo + ' ' + quem(x)).join(', ') + '.');
const n = resto.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[\u{1F44D}\u{1F3FB}-\u{1F3FF}✅️]/gu, ' ok ').replace(/[!.\s]+$/g, '').trim();
const OK = /^(ok|okay|okk|ok ok|sim|s|pode|pode enviar|pode mandar|envia|enviar|envie|manda|mandar|aprovado|aprovada|aprovo|certo|isso|perfeito)$/;
const NAO = /^(n|nao|nao envia|nao enviar|nao envie|nao manda|nao mande|descarta|descartar|cancela|❌|✖)$/;
const cod = 'C' + alvo.codigo;
if (!n) return responder('Para a ' + cod + ', responda *ok*, *não* ou o texto exato para a paciente.', alvo.telefone);
if (OK.test(n)) return resp('aprovada', { codigo: alvo.codigo, telefone: alvo.telefone, nome: alvo.nome, texto: alvo.texto, final: alvo.texto, envio: alvo.envio });
if (NAO.test(n)) return resp('descartada', { codigo: alvo.codigo, telefone: alvo.telefone, nome: alvo.nome, texto: alvo.texto, final: '', envio: '' });
// Começa com ok/sim/não e continua: pode ser instrução para a assistente, não texto para a paciente. Pergunta, não envia.
if (/^(ok|okay|sim|nao|pode|isso|certo)\b/.test(n) && resto.split(/\s+/).length <= 12)
  return responder('Não entendi se é para enviar. Para a ' + cod + ', responda só *ok*, só *não*, ou o texto exato que vai para a paciente.', alvo.telefone);
const lemC = (() => { try { return JSON.parse(alvo.envio || '{}').lem; } catch (e) { return undefined; } })();
return resp('corrigida', { codigo: alvo.codigo, telefone: alvo.telefone, nome: alvo.nome, texto: alvo.texto, final: resto,
  envio: JSON.stringify({ m1: resto, m2: '', m3: '', ...(lemC ? { lem: lemC } : {}) }) });
""", (1580, -900))
se(A, "Aplicar a decisão?", cond("={{ $json.acao }}", "notEquals", "responder"), (1820, -900))
pg(A, "Aplicar a decisão do dentista", r"""
-- Atômico: só a primeira resposta para o mesmo código vale. Na conversa, a sugestão marcada vira o texto que saiu.
-- Obsoleta: depois da sugestão, a paciente já recebeu outra resposta (da assistente, com a clínica fechada, ou da equipe
-- pelo celular). Aí não envia: enviar agora sairia fora de ordem.
-- Codex 30/11 (problema 5, P02): também é velha se a paciente mandou mensagem nova depois da sugestão (já na conversa ou
-- ainda na fila, em "pendente"): uma sugestão nova vem para aprovar.
-- Codex 30/11 (problema 5, P01): a resposta ao lembrete ("lem" no envio) só é gravada quando a resposta sai de fato
-- (ok ou texto corrigido, sem ser velha e sem a equipe ter assumido pelo celular).
WITH alvo AS (
  SELECT c.codigo, c.texto, p.conversa, coalesce(p.pendente, '') <> '' AS fila, coalesce(p.pausado_ate > now(), false) AS pausada,
         strpos(p.conversa, E'\n__ASSISTENTE__: [aguardando aprovação] ' || c.texto) AS pos,
         length(E'\n__ASSISTENTE__: [aguardando aprovação] ' || c.texto) AS tam
  FROM copiloto_pendentes c LEFT JOIN pacientes p ON p.telefone = c.telefone
  WHERE c.codigo = $1::bigint AND c.status = 'pendente'
),
estado AS (
  SELECT codigo, pausada, (coalesce(pos, 0) > 0 AND (fila OR substr(conversa, pos + tam) ~ E'\nPaciente:')) AS nova_msg,
         (coalesce(pos, 0) = 0 OR fila OR substr(conversa, pos + tam) ~ E'\n(__ASSISTENTE__|Doutora|Paciente:)') AS obsoleta FROM alvo
),
d AS (
  UPDATE copiloto_pendentes c SET status = CASE WHEN e.obsoleta AND $2::text <> 'descartada' THEN 'substituida' ELSE $2::text END,
    resolvido = now(), resposta = $3::text
  FROM estado e WHERE c.codigo = e.codigo AND c.status = 'pendente'
  RETURNING c.telefone, c.texto, c.pedido, e.obsoleta, e.nova_msg,
    CASE WHEN $2::text IN ('aprovada', 'corrigida') AND NOT e.obsoleta AND NOT e.pausada AND c.envio LIKE '{%'
         THEN c.envio::jsonb -> 'lem' END AS lem
),
lem AS (
  UPDATE lembretes l SET status = d.lem->>'op', resposta = left(coalesce(d.pedido, ''), 500), respondido_em = now()
  FROM d WHERE d.lem IS NOT NULL AND d.lem->>'op' IN ('confirmado', 'nao_vai', 'remarcar')
    AND l.telefone = d.telefone AND l.evento = d.lem->>'evento' AND l.inicio = (d.lem->>'inicio')::timestamptz
    AND l.tipo IN ('48h', 'vespera') AND l.status IN ('enviado', 'nao_vai', 'remarcar')
  RETURNING 1
),
p AS (
  UPDATE pacientes SET conversa = replace(conversa, E'\n__ASSISTENTE__: [aguardando aprovação] ' || d.texto,
      E'\n__ASSISTENTE__: ' || CASE WHEN $2::text = 'descartada' OR d.obsoleta THEN '[não enviada] ' || d.texto ELSE $3::text END),
    -- Confirmou (e a resposta saiu): a ficha deixa de esperar a resposta do lembrete. "Não vai" e "remarcar" mantêm 24 h.
    lembrete_evento = CASE WHEN d.lem->>'op' = 'confirmado' AND pacientes.lembrete_evento = d.lem->>'evento' THEN NULL ELSE pacientes.lembrete_evento END,
    lembrete_em = CASE WHEN d.lem->>'op' = 'confirmado' AND pacientes.lembrete_evento = d.lem->>'evento' THEN NULL ELSE pacientes.lembrete_em END,
    atualizado = now()
  FROM d WHERE pacientes.telefone = d.telefone
  RETURNING pacientes.pausado_ate
)
SELECT (SELECT count(*) FROM d) AS aplicada, coalesce((SELECT obsoleta FROM d LIMIT 1), false) AS obsoleta,
       coalesce((SELECT nova_msg FROM d LIMIT 1), false) AS nova_msg, (SELECT count(*) FROM lem) AS lembretes,
       coalesce((SELECT pausado_ate > now() FROM p LIMIT 1), false) AS pausada;
""", "[ $json.codigo, $json.acao, $json.final ]", (2060, -1000))
code(A, "Montar o envio aprovado", r"""
const d = $('Entender a resposta do dentista').first().json;
const a = $input.first().json;
const quem = (d.nome || 'paciente') + ' (final ' + String(d.telefone).slice(-4) + ')';
const cod = 'C' + d.codigo;
const aoDentista = m1 => ({ json: { phone: d.aprovador, ref: d.telefone, sem_digitar: true, m1 } });
if (!Number(a.aplicada)) return [aoDentista('A ' + cod + ' já não está esperando (já foi resolvida ou trocada por uma mais nova). Nada foi enviado.')];
if (d.acao === 'descartada') return [aoDentista('Ok, não enviei a ' + cod + '. Responda ' + quem + ' pelo WhatsApp da clínica.')];
if (a.obsoleta && a.nova_msg) return [aoDentista('Depois dessa sugestão, ' + quem + ' mandou mensagem nova, então não enviei a ' + cod + '. Vem uma sugestão nova para aprovar.')];
if (a.obsoleta) return [aoDentista('Depois dessa sugestão, ' + quem + ' já recebeu outra resposta, então não enviei a ' + cod + ' (sairia fora de ordem).')];
if (a.pausada) return [aoDentista('A equipe já respondeu ' + quem + ' pelo celular da clínica, então não enviei a ' + cod + '.')];
const e = JSON.parse(d.envio || '{}');
return [
  { json: { phone: d.telefone, m1: e.m1 || '', m2: e.m2 || '', m3: e.m3 || '' } },
  aoDentista('✅ ' + cod + (d.acao === 'corrigida' ? ' enviada com o seu texto para ' : ' enviada para ') + quem + '.')
];
""", (2300, -1000))
chamar_envio(A, "Enviar a resposta aprovada", (2540, -1000))
code(A, "Responder ao dentista", r"""
const d = $input.first().json;
return [{ json: { phone: d.aprovador, ref: d.ref || '', sem_digitar: true, m1: d.m1 } }];
""", (2060, -800))
chamar_envio(A, "Enviar a resposta ao dentista", (2300, -800))

# fechamento (antigo 1C): 1 minuto depois de marcar, se o paciente não respondeu
se(A, "Tem despedida para depois?", cond("={{ $json.fechamento }}", "notEmpty"), (5940, 200))
espera(A, "Esperar 1 minuto", 60, (6180, 200))
pg(A, "O paciente respondeu?", r"""
-- Sem mensagem nova (mesmo último id), sem pendência, sem a doutora ter assumido e com a mesma avaliação.
SELECT ultimo_id = $2::text AND pendente = '' AND coalesce(pausado_ate < now(), true)
       AND coalesce(avaliacao_evento, '') = $3::text AS sem_resposta
FROM pacientes WHERE telefone = $1::text;
""", "[ $('Salvar conversa e ficha').first().json.telefone, $('Salvar conversa e ficha').first().json.ultimo_id, $('Salvar conversa e ficha').first().json.evento ]", (6420, 200))
se(A, "Ninguém respondeu?", cond("={{ $json.sem_resposta }}", "true", typ="boolean"), (6660, 200))
code(A, "Montar a despedida", r"""
const s = $('Salvar conversa e ficha').first().json;
return [{ json: { phone: s.telefone, m1: s.fechamento } }];
""", (6900, 200))
chamar_envio(A, "Enviar a despedida", (7140, 200))

# ---------- ligações ----------
L = A.link
L("Mensagem recebida (Whapi)", "Normalizar mensagem")
L("Mensagem recebida (Whapi)", "Separar mensagens extras do pacote")
L("Separar mensagens extras do pacote", "Reenviar cada extra ao webhook")
L("Normalizar mensagem", "Doutora respondeu pelo celular?")
L("Doutora respondeu pelo celular?", "Guardar resposta da doutora e pausar 12 h", out=0)
L("Doutora respondeu pelo celular?", "Ler a ficha (pausa e comando)", out=1)
L("Ler a ficha (pausa e comando)", "Decidir caminho")
L("Decidir caminho", "Tipo de mensagem")
L("Tipo de mensagem", "Apagar a conversa de teste", out=0)
L("Apagar a conversa de teste", "Aviso de reinício")
L("Aviso de reinício", "Enviar aviso de reinício")
L("Tipo de mensagem", "Só guardar na conversa", out=1)
L("Tipo de mensagem", "Baixar o áudio", out=2)
L("Baixar o áudio", "Ajustar o nome do áudio")
L("Ajustar o nome do áudio", "Transcrever o áudio (OpenAI)")
L("Transcrever o áudio (OpenAI)", "Texto final da mensagem")
L("Tipo de mensagem", "Ler a foto (OpenAI)", out=3)
L("Ler a foto (OpenAI)", "Texto final da mensagem")
L("Tipo de mensagem", "Texto final da mensagem", out=4)
L("Tipo de mensagem", "Texto final da mensagem", out=5)
L("Tipo de mensagem", "Ler respostas esperando aprovação", out=6)
L("Tipo de mensagem", "Guardar sem responder (a equipe atende)", out=7)
L("Ler respostas esperando aprovação", "Entender a resposta do dentista")
L("Entender a resposta do dentista", "Aplicar a decisão?")
L("Aplicar a decisão?", "Aplicar a decisão do dentista", out=0)
L("Aplicar a decisão?", "Responder ao dentista", out=1)
L("Aplicar a decisão do dentista", "Montar o envio aprovado")
L("Montar o envio aprovado", "Enviar a resposta aprovada")
L("Responder ao dentista", "Enviar a resposta ao dentista")
L("Texto final da mensagem", "Guardar na fila (ignora repetida)")
L("Guardar na fila (ignora repetida)", "Esperar 20 s (a pessoa pode mandar mais)")
L("Esperar 20 s (a pessoa pode mandar mais)", "Ver se o envio anterior terminou")
L("Ver se o envio anterior terminou", "Esperar o envio anterior terminar")
L("Esperar o envio anterior terminar", "Ler ficha e instruções (só a última responde)")
L("Ler ficha e instruções (só a última responde)", "Ver horários ocupados (90 dias)")
L("Ver horários ocupados (90 dias)", "Montar o pedido para a IA")
L("Montar o pedido para a IA", "Pedir a resposta (Claude)")
L("Pedir a resposta (Claude)", "Ler as mensagens e a ação")
L("Ler as mensagens e a ação", "Resposta válida?")
L("Resposta válida?", "Decidir a ação", out=0)
L("Resposta válida?", "Pedir de novo (Claude)", out=1)
L("Pedir de novo (Claude)", "Ler a segunda tentativa")
L("Ler a segunda tentativa", "Segunda resposta válida?")
L("Segunda resposta válida?", "Decidir a ação", out=0)
L("Segunda resposta válida?", "Falha técnica: avisar", out=1)
L("Falha técnica: avisar", "Enviar aviso de falha")
L("Falha técnica: avisar", "Registrar a falha na conversa")
L("Decidir a ação", "Qual ação?")
for i, t in enumerate(["responder", "humano", "ja_marcada", "sem_avaliacao"]):
    L("Qual ação?", RES[t], out=i)
L("Qual ação?", "Validar o pedido de agenda", out=4)
L("Validar o pedido de agenda", "Resultado da validação")
L("Resultado da validação", "Reservar o horário (trava de 5 min)", out=0)
L("Resultado da validação", RES["dados"], out=1)
L("Resultado da validação", RES["invalido"], out=2)
L("Reservar o horário (trava de 5 min)", "Conseguiu reservar?")
L("Conseguiu reservar?", "Conferir se o horário segue livre", out=0)
L("Conseguiu reservar?", RES["ocupado"], out=1)
L("Qual ação?", "Cancelar a avaliação na agenda", out=5)
L("Qual ação?", RES["sem_agenda"], out=6)
L("Conferir se o horário segue livre", "Horário livre?")
L("Horário livre?", "Próximo passo na agenda")
L("Próximo passo na agenda", "Criar a avaliação na agenda", out=0)
L("Próximo passo na agenda", "Mudar a avaliação na agenda", out=1)
L("Próximo passo na agenda", RES["ocupado"], out=2)
L("Próximo passo na agenda", RES["falha"], out=3)
L("Criar a avaliação na agenda", RES["agenda"])
L("Mudar a avaliação na agenda", RES["agenda"])
L("Cancelar a avaliação na agenda", RES["agenda"])
for t in RES:
    L(RES[t], "Salvar conversa e ficha")
L("Salvar conversa e ficha", "Copiloto?")
L("Copiloto?", "Preparar a sugestão (copiloto)", out=0)
L("Copiloto?", "Montar os envios", out=1)
L("Preparar a sugestão (copiloto)", "Guardar a sugestão para aprovar")
L("Guardar a sugestão para aprovar", "Montar o pedido de aprovação")
L("Montar o pedido de aprovação", "Enviar o pedido de aprovação")
L("Montar os envios", "Enviar ao paciente e à equipe")
L("Salvar conversa e ficha", "Tem despedida para depois?")
L("Tem despedida para depois?", "Esperar 1 minuto", out=0)
L("Esperar 1 minuto", "O paciente respondeu?")
L("O paciente respondeu?", "Ninguém respondeu?")
L("Ninguém respondeu?", "Montar a despedida", out=0)
L("Montar a despedida", "Enviar a despedida")

# Jev em modo sombra (25/11, PLANO-JEV-SOMBRA.md): só entra se a clínica tiver a credencial "typesafe" em credenciais_n8n.
# "--jev-teste" gera uma cópia com credencial falsa em gerados/<slug>-jev-teste/, só para o teste local (teste_jev_sombra.js).
# "--sem-jev" (26/11) gera em gerados/<slug>-sem-jev/ o fluxo sem o Jev, para o teste local comparar (a demo já tem a credencial).
# Lembretes (30/11): resposta do paciente ao lembrete. Caminho lateral que sai de "Decidir a ação", bem abaixo no desenho
# (roda depois da resposta). Erro aqui não para o fluxo. A ficha deixa de esperar a resposta.
se(A, "Respondeu ao lembrete?", cond("={{ $json.lembrete_op }}", "notEmpty"), (4220, 1200))
pg(A, "Lembrete: gravar a resposta", r"""
-- Codex 30/11 (problema 4): a resposta vale só para os lembretes deste evento NESTE horário (evento + início).
-- "não vou" e "remarcar" deixam a ficha apontando o lembrete por 24 h: uma confirmação clara depois reabre (manter a consulta).
-- 02/12 (Codex item 7): "parar" grava a recusa de lembretes deste telefone (uma linha só, evento 'parar:<telefone>').
-- 02/12 (Codex item 12): só grava se a mensagem respondida ainda é a última da paciente ($6). Se chegou mensagem nova no meio,
-- este turno é descartado e o próximo responde tudo junto (e entende a resposta ao lembrete de novo).
WITH vale AS (
  SELECT 1 FROM pacientes WHERE telefone = $1::text AND ultimo_id = $6::text
), l AS (
  UPDATE lembretes SET status = $3::text, resposta = left($4::text, 500), respondido_em = now()
  WHERE EXISTS (SELECT 1 FROM vale) AND $3::text <> 'parar'
    AND telefone = $1::text AND evento = $2::text AND inicio = nullif($5::text, '')::timestamptz AND tipo IN ('48h', 'vespera')
    AND status IN ('enviado', 'nao_vai', 'remarcar')
  RETURNING 1
), s AS (
  INSERT INTO lembretes (evento, telefone, inicio, tipo, texto, status, resposta, respondido_em)
  SELECT 'parar:' || $1::text, $1::text, 'epoch'::timestamptz, 'parar', '', 'parar', left($4::text, 500), now()
  WHERE EXISTS (SELECT 1 FROM vale) AND $3::text = 'parar'
  ON CONFLICT (evento, tipo, inicio) DO NOTHING
  RETURNING 1
)
UPDATE pacientes SET lembrete_evento = CASE WHEN $3::text IN ('nao_vai', 'remarcar') THEN lembrete_evento END,
  lembrete_em = CASE WHEN $3::text IN ('nao_vai', 'remarcar') THEN lembrete_em END
WHERE telefone = $1::text AND EXISTS (SELECT 1 FROM vale) AND (lembrete_evento = $2::text OR $3::text = 'parar')
RETURNING telefone, (SELECT count(*) FROM l) AS lembretes, (SELECT count(*) FROM s) AS parou;
""", "[ $('Ler ficha e instruções (só a última responde)').first().json.telefone, $json.lembrete_evento, $json.lembrete_op, "
     "$('Ler ficha e instruções (só a última responde)').first().json.pendente, $json.lembrete_inicio || '', "
     "$('Ler ficha e instruções (só a última responde)').first().json.ultimo_id ]", (4460, 1200), onError="continueRegularOutput")
A.link("Decidir a ação", "Respondeu ao lembrete?")
A.link("Respondeu ao lembrete?", "Lembrete: gravar a resposta", out=0)

JEV_TESTE = "--jev-teste" in sys.argv[2:]
SEM_JEV = "--sem-jev" in sys.argv[2:]
if JEV_TESTE:
    CRED["typesafe"] = {"httpHeaderAuth": {"id": "TESTE-SEM-CHAVE", "name": "TypeSafe (teste local)"}}
if SEM_JEV:
    CRED.pop("typesafe", None)
if "typesafe" in CRED:
    import jev_sombra
    jev_sombra.adicionar(A, code, http, pg, se, cond, COMUM_JS)

SAIDA = PASTA / "gerados" / (SLUG + ("-jev-teste" if JEV_TESTE else "-sem-jev" if SEM_JEV else ""))
SAIDA.mkdir(parents=True, exist_ok=True)
FLUXOS = [(E, "envio.json"), (A, "atendimento.json")]
if LEMBRETES:
    import lembretes
    FLUXOS.append((lembretes.montar(Fluxo, ASSISTENTE + " · Lembretes de consulta" + ("" if SLUG == "clinica-demo" else " · " + SLUG),
                                    ID_LEMBRETES, code, http, pg, se, escolha, cond, chamar_envio, GCAL_EVENTOS, REGRAS_AGENDA,
                                    DENTISTA, TZ), "lembretes.json"))
for fluxo, arq in FLUXOS:
    nomes = {n["name"] for n in fluxo.nodes}
    for a, v in fluxo.conns.items():
        assert a in nomes, a
        for saida in v["main"]:
            for c in saida:
                assert c["node"] in nomes, c["node"]
    (SAIDA / arq).write_text(json.dumps(fluxo.json(), ensure_ascii=False, indent=1), encoding="utf-8")
    print(SLUG + "/" + arq, len(fluxo.nodes), "nós")
print("Webhook: " + BASE_URL + "/webhook/<caminho em segredos.local.json>")
