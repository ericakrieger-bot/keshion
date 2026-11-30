# Teste local (sem servidor, sem custo) dos modos por horário e do copiloto (22/11): o que o gerador e o preparar_banco aceitam e recusam.
# Monta uma cópia temporária da pasta (clínica fictícia "clinica-real-teste", com segredo falso), roda gerar_fluxos.py e
# preparar_banco.py e confere: vazio passa; número preenchido fora da demo e do teste é recusado; PREENCHER é recusado.
# Uso (dentro de tecnico/n8n):  python teste_copiloto_cadastro.py [caminho/de/outro/gerar_fluxos.py]
# (o argumento serve para ver o "antes", com o gerador antigo)
import json, os, pathlib, shutil, subprocess, sys, tempfile

AQUI = pathlib.Path(__file__).parent
RAIZ = AQUI.parent.parent
GERADOR = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else AQUI / "gerar_fluxos.py"
SLUG = "clinica-real-teste"
resultados = []


def confere(desc, ok, info=""):
    resultados.append(ok)
    print(("OK      " if ok else "FALHOU  ") + desc + ("" if ok else "  " + info))


def rodar(raiz, script, *args):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(raiz / "tecnico" / "n8n" / script), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    r.saida = (r.stdout or "") + (r.stderr or "")
    return r


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    (tmp / "tecnico" / "n8n").mkdir(parents=True)
    shutil.copy(GERADOR, tmp / "tecnico" / "n8n" / "gerar_fluxos.py")
    shutil.copy(AQUI / "preparar_banco.py", tmp / "tecnico" / "n8n" / "preparar_banco.py")
    shutil.copy(AQUI / "lembretes.py", tmp / "tecnico" / "n8n" / "lembretes.py")   # 30/11: lembretes de consulta
    shutil.copy(AQUI / "jev_sombra.py", tmp / "tecnico" / "n8n" / "jev_sombra.py")   # 30/11: o gerador importa o Jev (modo sombra)
    shutil.copy(AQUI / "alerta-keshion.json", tmp / "tecnico" / "n8n" / "alerta-keshion.json")
    shutil.copy(AQUI / "schema-clara.sql", tmp / "tecnico" / "n8n" / "schema-clara.sql")
    (tmp / "tecnico" / "n8n" / "segredos.local.json").write_text(json.dumps({SLUG: {"webhook_path": "caminho-falso-so-para-teste"}}), encoding="utf-8")
    pasta = tmp / "clientes" / SLUG
    pasta.mkdir(parents=True)
    (pasta / "instrucoes.md").write_text("Instruções de teste.", encoding="utf-8")
    (pasta / "base.md").write_text("Base de teste.", encoding="utf-8")
    cli = json.loads((RAIZ / "clientes" / "clinica-teste" / "clinica.json").read_text(encoding="utf-8"))
    cli.pop("compartilha_para_teste", None)
    cli.update({"slug": SLUG, "banco": "clinica_real_teste", "nome_clinica": "Clínica real de teste", "nome_assistente": "Ana",
                "arquivos": {"instrucoes": "instrucoes.md", "base": "base.md"}})
    cli["fluxos"] = {"id_atendimento": "RealAtendimento1", "id_envio": "RealEnvio0000001", "id_lembretes": "RealLembretes001"}   # 30/11: lembretes
    cli["config_no_banco"]["numeros_keshion"] = ""        # como manda o roteiro de clínica nova
    cli["config_no_banco"]["modo_teste"] = "1"
    arq = pasta / "clinica.json"

    def gravar():
        arq.write_text(json.dumps(cli, ensure_ascii=False, indent=2), encoding="utf-8")

    H = {"1": ["08:00", "19:00"], "6": [["08:00", "12:00"]]}
    casos = [
        ("sem chaves e sem horário (como hoje): aceita", None, {}, True, True),
        ("semana 1 (nao/sim) com horário: aceita", H, {"no_horario": "nao", "fora_do_horario": "sim"}, True, True),
        ("semana 2 (copiloto/sim) com horário: aceita", H, {"no_horario": "copiloto", "fora_do_horario": "sim"}, True, True),
        ("dois turnos no mesmo dia: aceita", {"1": [["08:00", "12:00"], ["14:00", "19:00"]]}, {"no_horario": "nao"}, True, True),
        ("copiloto sem horario_atendimento: recusa", None, {"no_horario": "copiloto"}, False, True),
        ("modo inválido no gerador: recusa", H, {"no_horario": "talvez"}, False, False),
        ("horário com fim antes do começo: recusa", {"1": ["19:00", "08:00"]}, {"no_horario": "nao"}, False, True),
        ("dia 7 não existe: recusa", {"7": ["08:00", "19:00"]}, {"no_horario": "nao"}, False, True),
        ("hora mal escrita: recusa", {"1": ["8h", "19:00"]}, {"no_horario": "nao"}, False, True),
    ]
    base_cfg = dict(cli["config_no_banco"])
    for desc, horario, modos, gera_ok, banco_ok in casos:
        cli.pop("horario_atendimento", None)
        if horario is not None:
            cli["horario_atendimento"] = horario
        cli["config_no_banco"] = {**base_cfg, **modos}
        gravar()
        r = rodar(tmp, "gerar_fluxos.py", SLUG)
        confere("gerador: " + desc, (r.returncode == 0) == gera_ok, r.saida.strip()[-200:])
        r = rodar(tmp, "preparar_banco.py", SLUG)
        confere("banco: " + desc.split(":")[0], (r.returncode == 0) == banco_ok, r.saida.strip()[-200:])
    sql = (tmp / "tecnico" / "n8n" / "gerados" / SLUG / "banco.sql").read_text(encoding="utf-8")
    confere("banco.sql cria a tabela copiloto_pendentes", "CREATE TABLE IF NOT EXISTS copiloto_pendentes" in sql)

print(str(sum(resultados)) + " de " + str(len(resultados)) + " testes do cadastro (copiloto e horário) certos")
sys.exit(0 if all(resultados) else 1)
