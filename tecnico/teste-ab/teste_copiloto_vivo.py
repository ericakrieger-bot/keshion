# Teste ao vivo do modo "só fora do horário" e do copiloto (22/11), SÓ na clínica de teste (banco clinica_teste).
# Roda NO SERVIDOR, depois de publicar (com OK da Erica): python3 teste_copiloto_vivo.py <caminho webhook clinica-teste>
# Pacientes fictícias 554199900781 e 554199900782 (prefixo de teste) e o "dentista" = número aprovador da clínica de teste.
# Tudo que a assistente "envia" vai para saidas_teste (nada sai pelo WhatsApp). Muda no_horario/fora_do_horario só
# durante o teste e devolve os valores antigos no fim, mesmo com erro. Rodar um teste por vez (regra de 18/11).
import json, os, subprocess, sys, time, urllib.request, datetime
from zoneinfo import ZoneInfo

URL = "https://n8n.169-58-41-107.sslip.io/webhook/" + sys.argv[1]
CANAL = "TESTE-ISOLAMENTO"
ENV = dict(l.split("=", 1) for l in open("/opt/keshion/.env").read().splitlines() if "=" in l)
DB = {"banco": "clinica_teste", "usuario": "clinica_teste", "senha": ENV["CLINICA_TESTE_DB_PASSWORD"]}
A, B = "554199900781", "554199900782"
RODADA = time.strftime("%Y%m%d%H%M%S")
INICIO = None
n_msg = 0
falhas = []


def sql(q):
    r = subprocess.run(["docker", "compose", "exec", "-T", "-e", "PGPASSWORD", "postgres", "psql", "-v", "ON_ERROR_STOP=1",
                        "-h", "localhost", "-U", DB["usuario"], "-d", DB["banco"], "-At", "-c", q],
                       cwd="/opt/keshion", capture_output=True, text=True, stdin=subprocess.DEVNULL,
                       env=dict(os.environ, PGPASSWORD=DB["senha"]), timeout=120)
    if r.returncode != 0 or "ERROR" in r.stderr:
        raise RuntimeError("ERRO DE LEITURA (SQL): " + r.stderr.strip()[:300])
    return r.stdout.strip()


def q1(s):
    return s.replace("'", "''")


APROV = None


def enviar(tel, texto, mid=None):
    global n_msg
    n_msg += 1
    mid = mid or f"cop-{RODADA}-{n_msg}"
    corpo = {"channel_id": CANAL, "event": {"type": "messages", "event": "post"},
             "messages": [{"id": mid, "from_me": False, "type": "text", "chat_id": tel + "@s.whatsapp.net",
                           "from": tel, "from_name": "Teste copiloto", "source": "mobile", "text": {"body": texto}}]}
    urllib.request.urlopen(urllib.request.Request(URL, json.dumps(corpo, ensure_ascii=False).encode("utf-8"),
                                                  {"Content-Type": "application/json; charset=utf-8"}), timeout=30)
    return mid


def checar(ok, texto, info=""):
    print(("OK    " if ok else "FALHA ") + texto + ("" if ok or not info else "  -> " + str(info)[:300]), flush=True)
    if not ok:
        falhas.append(texto)


def esperar(cond, segundos=150):
    t0 = time.time()
    while time.time() - t0 < segundos:
        time.sleep(4)
        v = cond()
        if v:
            return v
    return None


def saidas(tel):
    return sql(f"select coalesce(json_agg(texto order by id), '[]') from saidas_teste where telefone = '{tel}' and criado >= '{INICIO}'")


def lista_saidas(tel):
    return json.loads(saidas(tel))


def pendente(tel):
    s = sql(f"select row_to_json(c) from copiloto_pendentes c where telefone = '{tel}' and status = 'pendente' order by codigo desc limit 1")
    return json.loads(s) if s else None


def status(cod):
    return sql(f"select status from copiloto_pendentes where codigo = {int(cod)}")


def conversa(tel):
    return sql(f"select coalesce(conversa, '') from pacientes where telefone = '{tel}'")


def modos(no, fora):
    sql(f"INSERT INTO config (chave, valor) VALUES ('no_horario', '{no}'), ('fora_do_horario', '{fora}') "
        "ON CONFLICT (chave) DO UPDATE SET valor = EXCLUDED.valor")


def novas(tel, antes, segundos=90):
    return esperar(lambda: (lambda l: l[len(antes):] if len(l) > len(antes) else None)(lista_saidas(tel)), segundos)


def pedir_aprovacao(tel, texto):
    """Paciente escreve no copiloto; devolve a sugestão pendente (ou None)."""
    antes_ap = lista_saidas(APROV)
    ultimo = (pendente(tel) or {}).get("codigo")
    enviar(tel, texto)
    p = esperar(lambda: (lambda x: x if x and x.get("codigo") != ultimo else None)(pendente(tel)))
    pedido = novas(APROV, antes_ap, 30) or []
    checar(p is not None, f"{tel[-3:]}: sugestão guardada esperando o dentista ({texto[:40]})")
    if p:
        checar(any(f"Aprovar resposta C{p['codigo']}" in x for x in pedido), f"{tel[-3:]}: pedido de aprovação C{p['codigo']} chegou ao aprovador", pedido)
    return p


def limpar():
    tels = f"'{A}', '{B}'"
    sql(f"DELETE FROM pacientes WHERE telefone IN ({tels}); DELETE FROM mensagens_recebidas WHERE telefone IN ({tels}) OR id LIKE 'cop-%'; "
        f"DELETE FROM saidas_teste WHERE telefone IN ({tels}) OR (telefone = '{APROV}' AND criado >= '{INICIO or '2100-01-01'}'); "
        f"DELETE FROM reservas_horario WHERE telefone IN ({tels}); DELETE FROM copiloto_pendentes WHERE telefone IN ({tels});")


def main():
    global APROV, INICIO
    prefixo = sql("select valor from config where chave = 'prefixo_teste'")
    assert prefixo and A.startswith(prefixo) and B.startswith(prefixo), "números fora do prefixo de teste"
    assert sql("select to_regclass('copiloto_pendentes') is not null") == "t", "falta a tabela copiloto_pendentes: rodar o banco.sql antes"
    APROV = sql("select valor from config where chave = 'aprovador'")
    assert APROV and APROV not in (A, B), "aprovador da clínica de teste ausente"
    if sql(f"select count(*) from pacientes where telefone in ('{A}', '{B}') and atualizado > now() - interval '15 minutes'") != "0":
        sys.exit("Os números de teste foram usados nos últimos 15 minutos: outro teste rodando? Abortado.")
    antigos = dict(l.split("|", 1) for l in sql("select chave || '|' || valor from config where chave in ('no_horario', 'fora_do_horario')").splitlines() if l)
    INICIO = sql("select now()")
    limpar()
    try:
        rodar()
    finally:
        for k in ("no_horario", "fora_do_horario"):
            if k in antigos:
                sql(f"UPDATE config SET valor = '{q1(antigos[k])}' WHERE chave = '{k}'")
            else:
                sql(f"DELETE FROM config WHERE chave = '{k}'")
        time.sleep(60)   # saídas atrasadas
        limpar()
        print("Config devolvida: " + (json.dumps(antigos) if antigos else "sem as chaves (vale sim/sim)"), flush=True)
    print(f"\n{'TUDO CERTO' if not falhas else str(len(falhas)) + ' FALHA(S)'}", flush=True)
    sys.exit(1 if falhas else 0)


def rodar():
    # 1. Modo quieto (nao/nao, para valer a qualquer hora): guarda e não responde.
    modos("nao", "nao")
    enviar(A, "Oi, quanto custa uma limpeza?")
    time.sleep(25)
    conv = conversa(A)
    checar("quanto custa uma limpeza" in conv and "\nTeste: " not in conv and not conv.startswith("Teste:"), "quieto: mensagem guardada na conversa, sem resposta", conv)
    checar(lista_saidas(A) == [], "quieto: nada enviado para a paciente", saidas(A))

    # 2. Copiloto (copiloto/copiloto): sugestão espera o dentista; "ok" envia.
    modos("copiloto", "copiloto")
    p = pedir_aprovacao(A, "E quanto tempo demora a limpeza?")
    checar(lista_saidas(A) == [], "copiloto: nada sai para a paciente antes da aprovação", saidas(A))
    checar("[aguardando aprovação]" in conversa(A), "copiloto: conversa marca a resposta como aguardando aprovação")
    if p:
        antes = lista_saidas(A)
        mid_ok = enviar(APROV, "ok")
        chegou = novas(A, antes) or []
        checar(any(p["texto"][:30] in x for x in chegou), "ok: a sugestão foi enviada para a paciente", chegou)
        checar(status(p["codigo"]) == "aprovada", "ok: registro marcado como aprovado")
        checar("[aguardando aprovação]" not in conversa(A), "ok: conversa sem a marca depois de enviar")
        # 10. Reenvio do mesmo id do "ok": não manda de novo.
        n = len(lista_saidas(A))
        enviar(APROV, "ok", mid=mid_ok)
        time.sleep(20)
        checar(len(lista_saidas(A)) == n, "reenvio do mesmo id do dentista não manda nada de novo")

    # 3. Correção: o texto do dentista vai no lugar.
    p = pedir_aprovacao(A, "Vocês atendem sábado?")
    if p:
        antes = lista_saidas(A)
        enviar(APROV, "Atendemos sábado das 8h às 12h, Ana.")
        chegou = novas(A, antes) or []
        checar(chegou == ["Atendemos sábado das 8h às 12h, Ana."], "correção: a paciente recebeu exatamente o texto do dentista", chegou)
        checar(status(p["codigo"]) == "corrigida", "correção: registro marcado como corrigido")
        checar("Teste: Atendemos sábado das 8h às 12h, Ana." in conversa(A), "correção: conversa tem o texto do dentista")

    # 4. "não": nada para a paciente.
    p = pedir_aprovacao(A, "Posso pagar no cartão?")
    if p:
        enviar(APROV, "não")
        time.sleep(25)
        checar(status(p["codigo"]) == "descartada", "não: registro descartado")
        checar(not any("cart" in x.lower() for x in lista_saidas(A)[-1:]), "não: nada novo para a paciente", saidas(A))

    # 5. Pedido de marcação no copiloto: não mexe na agenda; o dentista responde com o horário.
    p = pedir_aprovacao(A, "Quero marcar uma avaliação terça à tarde. Meu nome é Ana Teste Silva e o telefone é este mesmo.")
    ev = sql(f"select coalesce(avaliacao_evento, '') from pacientes where telefone = '{A}'")
    checar(ev == "", "marcação: nenhum evento criado na agenda", ev)
    checar(sql(f"select count(*) from reservas_horario where telefone = '{A}'") == "0", "marcação: nenhuma vaga reservada")
    if p:
        antes = lista_saidas(A)
        enviar(APROV, "Confirmado: terça às 15h. Até lá, Ana!")
        chegou = novas(A, antes) or []
        checar(chegou == ["Confirmado: terça às 15h. Até lá, Ana!"], "marcação: a paciente recebeu o horário escrito pelo dentista", chegou)

    # 6. Duas esperando: "ok" sem código pergunta qual; com código, envia a certa.
    pa = pedir_aprovacao(A, "Vocês têm estacionamento?")
    pb = pedir_aprovacao(B, "Oi, vocês fazem canal?")
    if pa and pb:
        antes_a, antes_b, antes_ap = lista_saidas(A), lista_saidas(B), lista_saidas(APROV)
        enviar(APROV, "ok")
        resp = novas(APROV, antes_ap, 40) or []
        checar(any("comece pelo código" in x.lower() for x in resp), "duas esperando: 'ok' sem código pede o código", resp)
        checar(lista_saidas(A) == antes_a and lista_saidas(B) == antes_b, "duas esperando: nada enviado sem código")
        enviar(APROV, f"C{pb['codigo']} ok")
        chegou = novas(B, antes_b) or []
        checar(any(pb["texto"][:30] in x for x in chegou) and lista_saidas(A) == antes_a, "código: só a paciente certa recebeu", chegou)
        enviar(APROV, "ok")   # agora só sobra a da A
        chegou = novas(A, antes_a) or []
        checar(any(pa["texto"][:30] in x for x in chegou), "depois de resolver uma, 'ok' vale para a que sobrou", chegou)

    # 7. Mensagem nova antes da aprovação: a sugestão antiga é substituída e não pode mais ser aprovada.
    p1 = pedir_aprovacao(A, "Qual o endereço?")
    p2 = pedir_aprovacao(A, "E tem horário de manhã?") if p1 else None
    if p1 and p2:
        checar(status(p1["codigo"]) == "substituida", "substituição: a sugestão antiga virou substituída")
        antes, antes_ap = lista_saidas(A), lista_saidas(APROV)
        enviar(APROV, f"C{p1['codigo']} ok")
        resp = novas(APROV, antes_ap, 40) or []
        checar(any("não está mais esperando" in x for x in resp) and lista_saidas(A) == antes, "substituição: aprovar a antiga não envia nada", resp)
        enviar(APROV, "não")   # limpa a p2

    # 8. Sugestão esperando e a assistente responde sozinha (mudou o modo): aprovar depois não envia fora de ordem.
    aberta = clinica_aberta_agora()
    p = pedir_aprovacao(A, "Vocês atendem convênio?")
    if p:
        modos("sim", "copiloto") if aberta else modos("copiloto", "sim")   # o modo de AGORA vira "sim"; o copiloto segue ligado
        antes = lista_saidas(A)
        enviar(A, "E aceitam pix?")
        auto = novas(A, antes) or []
        checar(bool(auto), "mudança de modo: a assistente respondeu sozinha", auto)
        antes, antes_ap = lista_saidas(A), lista_saidas(APROV)
        enviar(APROV, "ok")
        resp = novas(APROV, antes_ap, 40) or []
        checar(any("fora de ordem" in x for x in resp) and lista_saidas(A) == antes, "obsoleta: aprovar depois não envia a sugestão antiga", resp)


def clinica_aberta_agora():
    # Cópia do horário da clínica de teste (clientes/clinica-teste/clinica.json): seg a sex 8h às 19h, sábado 8h às 12h.
    agora = datetime.datetime.now(ZoneInfo("America/Sao_Paulo"))
    dia = (agora.weekday() + 1) % 7
    hm = agora.strftime("%H:%M")
    return (1 <= dia <= 5 and "08:00" <= hm < "19:00") or (dia == 6 and "08:00" <= hm < "12:00")


if __name__ == "__main__":
    main()
