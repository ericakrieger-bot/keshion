#!/usr/bin/env bash
# Usuário limitado do banco da clínica (Codex item 15, I1; decisão da Erica de 02/12/2026). Roteiro: USUARIO-LIMITADO.md.
# Roda NO SERVIDOR, a partir de um arquivo (não por "bash -s": o docker compose leria o resto do script como entrada).
# Nunca imprime senha. Não reinicia o n8n. Cada modo só faz o que diz:
#   senha    <banco>                 cria <BANCO>_APP_DB_PASSWORD no /opt/keshion/.env (se ainda não existir), com cópia do .env antes
#   preparar <banco>                 cria ou ajusta o usuário <banco>_app e as permissões (usuario_limitado.sql) e confere os limites
#   trocar   <banco> <id_credencial> guarda cópia da credencial do n8n e passa a credencial para o <banco>_app
#   voltar   <id_credencial> <copia> devolve a credencial do n8n como estava (a cópia guardada pelo "trocar")
#   conferir <banco> <id_credencial> mostra qual usuário a credencial usa e confere os limites do <banco>_app
set -euo pipefail
DIR_SQL="$(cd "$(dirname "$0")" && pwd)"   # antes do cd: o .sql fica ao lado deste arquivo
cd /opt/keshion
set -a; . ./.env; set +a
umask 077
MODO="${1:-}"
dc() { docker compose exec -T "$@" </dev/null; }
ok() { echo "OK     $*"; }
falha() { echo "FALHA  $*"; FALHAS=$((FALHAS + 1)); }
FALHAS=0
nome_var() { echo "$(echo "$1" | tr '[:lower:]' '[:upper:]')_APP_DB_PASSWORD"; }
cred_confere() {   # $1 = arquivo exportado, $2 = id: confere que é um JSON com essa credencial, sem mostrar o conteúdo
  python3 -c 'import json,sys; a=json.load(open(sys.argv[1])); sys.exit(0 if len(a)==1 and a[0]["id"]==sys.argv[2] else 1)' "$1" "$2"
}
checar_banco() { case "$1" in clara|clinica_teste) ;; *) echo "banco desconhecido: $1"; exit 2;; esac; }

conferir_limites() {   # $1 = banco; entra como o _app, com a senha do .env
  local B="$1" APP="$1_app" V; V="$(nome_var "$1")"
  export PGPASSWORD="${!V:-}"
  [ -n "$PGPASSWORD" ] || { falha "$V não está no .env"; return; }
  if dc -e PGPASSWORD postgres psql -h localhost -U "$APP" -d "$B" -Atc "select count(*) >= 0 from pacientes" >/dev/null 2>&1; then ok "$APP lê a tabela pacientes"; else falha "$APP não consegue ler pacientes"; fi
  if dc -e PGPASSWORD postgres psql -h localhost -U "$APP" -d "$B" -Atc "begin; update pacientes set atualizado = atualizado where false; rollback" >/dev/null 2>&1; then ok "$APP pode gravar em pacientes"; else falha "$APP não consegue gravar em pacientes"; fi
  if dc -e PGPASSWORD postgres psql -h localhost -U "$APP" -d "$B" -Atc "select count(*) >= 0 from config" >/dev/null 2>&1; then ok "$APP lê a config"; else falha "$APP não lê a config"; fi
  if dc -e PGPASSWORD postgres psql -h localhost -U "$APP" -d "$B" -Atc "begin; update config set valor = valor where false; rollback" >/dev/null 2>&1; then falha "$APP consegue mudar a config"; else ok "$APP não muda a config"; fi
  if dc -e PGPASSWORD postgres psql -h localhost -U "$APP" -d "$B" -Atc "begin; create table x_teste_limite (a int); rollback" >/dev/null 2>&1; then falha "$APP consegue criar tabela"; else ok "$APP não cria tabela"; fi
  for OUTRO in clara clinica_teste n8n; do
    [ "$OUTRO" = "$B" ] && continue
    if dc -e PGPASSWORD postgres psql -h localhost -U "$APP" -d "$OUTRO" -Atc "select 1" >/dev/null 2>&1; then falha "$APP entra no banco $OUTRO"; else ok "$APP não entra no banco $OUTRO"; fi
  done
  unset PGPASSWORD
}

usuario_da_credencial() {   # $1 = id; mostra só o usuário e se a senha bate com a do .env (sem mostrar a senha)
  local ID="$1" T="/tmp/cred-conferir-$$.json"
  dc n8n n8n export:credentials --id="$ID" --decrypted --output="$T" >/dev/null
  dc -e SENHA_ESPERADA n8n node -e '
    const a = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
    const d = a[0] && a[0].data || {};
    console.log("credencial " + a[0].id + " (" + a[0].name + "): usuário " + d.user + ", banco " + d.database
      + (process.env.SENHA_ESPERADA ? ", senha igual à do .env: " + (d.password === process.env.SENHA_ESPERADA) : ""));' "$T"
  docker compose exec -T -u root n8n rm -f "$T" </dev/null
}

case "$MODO" in
  senha)
    B="${2:?banco}"; checar_banco "$B"; V="$(nome_var "$B")"
    if grep -q "^$V=" .env; then echo "$V já existe no .env (nada mudou)"; exit 0; fi
    C=".env.antes-usuario-limitado-$(date +%Y%m%d-%H%M%S)"; cp -p .env "$C"; chmod 600 "$C"
    printf '%s=%s\n' "$V" "$(openssl rand -hex 24)" >> .env
    echo "criada $V no .env (cópia anterior: /opt/keshion/$C). A senha não é mostrada."
    ;;
  preparar)
    B="${2:?banco}"; checar_banco "$B"; V="$(nome_var "$B")"
    export APP_DB_PASSWORD="${!V:-}"
    [ -n "$APP_DB_PASSWORD" ] || { echo "falta $V no .env: rode antes o modo senha"; exit 2; }
    docker compose exec -T -e APP_DB_PASSWORD postgres psql -U "$POSTGRES_USER" -d postgres -X -q -v banco="$B" -v dono="$B" -v app="${B}_app" -f - < "$DIR_SQL/usuario_limitado.sql"
    unset APP_DB_PASSWORD
    conferir_limites "$B"
    [ "$FALHAS" = 0 ] && echo "TUDO CERTO (preparar $B)" || { echo "$FALHAS FALHA(S) (preparar $B)"; exit 1; }
    ;;
  trocar)
    B="${2:?banco}"; ID="${3:?id da credencial}"; checar_banco "$B"; V="$(nome_var "$B")"
    export NOVA_SENHA="${!V:-}"
    [ -n "$NOVA_SENHA" ] || { echo "falta $V no .env"; exit 2; }
    mkdir -p versoes/credenciais; chmod 700 versoes versoes/credenciais
    COPIA="versoes/credenciais/$ID-$(date +%Y%m%d-%H%M%S).json"
    # Cópia CRIPTOGRAFADA (export sem --decrypted): é o caminho de volta, sem senha legível no disco.
    dc n8n n8n export:credentials --id="$ID" --output=/tmp/cred-copia.json >/dev/null
    docker compose exec -T n8n cat /tmp/cred-copia.json </dev/null > "$COPIA"; chmod 600 "$COPIA"
    docker compose exec -T -u root n8n rm -f /tmp/cred-copia.json </dev/null
    cred_confere "$COPIA" "$ID" || { echo "cópia não confere; nada foi trocado"; exit 1; }
    echo "cópia guardada: /opt/keshion/$COPIA"
    dc n8n n8n export:credentials --id="$ID" --decrypted --output=/tmp/cred-novo.json >/dev/null
    dc -e NOVA_SENHA n8n node -e '
      const fs = require("fs"), f = "/tmp/cred-novo.json", a = JSON.parse(fs.readFileSync(f, "utf8"));
      if (a.length !== 1 || a[0].type !== "postgres" || typeof a[0].data !== "object") { console.error("credencial inesperada"); process.exit(3); }
      a[0].data.user = process.argv[1]; a[0].data.password = process.env.NOVA_SENHA;
      fs.writeFileSync(f, JSON.stringify(a));' "${B}_app" || { docker compose exec -T -u root n8n rm -f /tmp/cred-novo.json </dev/null; exit 1; }
    dc n8n n8n import:credentials --input=/tmp/cred-novo.json || { docker compose exec -T -u root n8n rm -f /tmp/cred-novo.json </dev/null; exit 1; }
    docker compose exec -T -u root n8n rm -f /tmp/cred-novo.json </dev/null
    unset NOVA_SENHA
    export SENHA_ESPERADA="${!V}"; usuario_da_credencial "$ID"; unset SENHA_ESPERADA
    echo "para voltar: bash usuario_limitado.sh voltar $ID /opt/keshion/$COPIA"
    ;;
  voltar)
    ID="${2:?id da credencial}"; COPIA="${3:?arquivo da cópia}"
    [ -s "$COPIA" ] && cred_confere "$COPIA" "$ID" || { echo "cópia não encontrada ou de outra credencial"; exit 1; }
    docker compose exec -T n8n sh -c 'umask 077; cat > /tmp/cred-volta.json' < "$COPIA"
    dc n8n n8n import:credentials --input=/tmp/cred-volta.json
    docker compose exec -T -u root n8n rm -f /tmp/cred-volta.json </dev/null
    usuario_da_credencial "$ID"
    ;;
  conferir)
    B="${2:?banco}"; ID="${3:?id da credencial}"; checar_banco "$B"; V="$(nome_var "$B")"
    export SENHA_ESPERADA="${!V:-}"; usuario_da_credencial "$ID"; unset SENHA_ESPERADA
    conferir_limites "$B"
    [ "$FALHAS" = 0 ] && echo "TUDO CERTO (conferir $B)" || { echo "$FALHAS FALHA(S) (conferir $B)"; exit 1; }
    ;;
  *) sed -n '2,10p' "$0"; exit 2;;
esac
