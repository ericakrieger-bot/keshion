# Usuário limitado do banco (item I1, Codex 15)

Decisão da Erica de 02/12/2026: "Entra agora". Vai junto com a publicação do próximo pacote (`PLANO-PROXIMO-PACOTE.md`), primeiro na clínica de teste e depois na demo. **Nada disto foi aplicado ainda.**

## Em 4 linhas

- **O que é:** hoje o n8n entra no banco de cada clínica com o usuário dono (`clara`, `clinica_teste`), que pode tudo, inclusive apagar tabelas. Passa a entrar com um usuário do dia a dia (`clara_app`, `clinica_teste_app`) que só lê e grava linhas, só lê a config, não cria nem apaga tabela e não entra no banco de outra clínica.
- **Por que agora:** é o que o Codex pede antes de ter dado de paciente real (revisões de 25/11 e 30/11).
- **O que muda para a paciente:** nada. Se der errado, a Clara para de responder até voltar a credencial antiga (uns 2 minutos, com o comando de volta abaixo).
- **Regras:** senhas só no `/opt/keshion/.env` (o script cria e nunca mostra); cópia da credencial antes de trocar; n8n **não** é reiniciado; OK da Erica antes de aplicar.

## Peças

| Arquivo | O que faz |
|---|---|
| `usuario_limitado.sql` | cria ou ajusta o usuário `<banco>_app` e as permissões (pode rodar de novo sem duplicar) |
| `usuario_limitado.sh` | roda no servidor; modos `senha`, `preparar`, `trocar`, `voltar` e `conferir` (descrição no começo do arquivo) |
| `preparar_banco.py` | já dava as permissões ao `_app` quando ele existe; desde 02/12 também deixa tabela nova com a mesma permissão |

Os donos (`clara`, `clinica_teste`) continuam existindo: servem para instalar (`preparar_banco.py`) e para os scripts de teste (`teste_n8n.py` lê com `clara`).

## Passo a passo (na janela da publicação, depois do OK da Erica)

Do PC, dentro de `tecnico/n8n` (na branch do pacote), levar os dois arquivos para o servidor:

```bash
K=~/.ssh/keshion_vps; S=root@169.58.41.107
ssh -i "$K" $S 'mkdir -p /opt/keshion/scripts && chmod 700 /opt/keshion/scripts'
scp -i "$K" usuario_limitado.sh usuario_limitado.sql $S:/opt/keshion/scripts/
ssh -i "$K" $S "sed -i 's/\$//' /opt/keshion/scripts/usuario_limitado.sh /opt/keshion/scripts/usuario_limitado.sql"   # tira fim de linha do Windows, se houver
```

**1. Clínica de teste** (no servidor, em `/opt/keshion/scripts`):

```bash
bash usuario_limitado.sh senha clinica_teste          # cria CLINICA_TESTE_APP_DB_PASSWORD no .env (cópia do .env antes)
bash usuario_limitado.sh preparar clinica_teste       # espera "TUDO CERTO (preparar clinica_teste)"
bash usuario_limitado.sh trocar clinica_teste clinicateste0001
```

O `trocar` mostra o caminho da cópia (`/opt/keshion/versoes/credenciais/clinicateste0001-AAAAMMDD-HHMMSS.json`, criptografada como o n8n guarda) e termina com "usuário clinica_teste_app ... senha igual à do .env: true". **Anotar o caminho da cópia** no registro da publicação.

```bash
bash usuario_limitado.sh conferir clinica_teste clinicateste0001   # espera "TUDO CERTO (conferir clinica_teste)"
```

**2. Demo**, só se a clínica de teste deu tudo certo:

```bash
bash usuario_limitado.sh senha clara
bash usuario_limitado.sh preparar clara               # espera "TUDO CERTO (preparar clara)"
bash usuario_limitado.sh trocar clara clarapg0000001
bash usuario_limitado.sh conferir clara clarapg0000001
```

**3. Teste único** na conversa de testes da Erica (`tecnico/teste-ab/PROMPT-TESTE-pacote-antes-do-piloto.md`): ele confere antes de começar que as duas credenciais usam o `_app` e roda tudo com a chave nova. Qualquer erro de banco ("permission denied", "password authentication failed") é falha do I1: voltar (abaixo) e avisar.

## O que o `conferir` testa

Entrando como `<banco>_app` com a senha do `.env`: lê `pacientes`; grava em `pacientes` (dentro de uma transação desfeita); lê a `config`; **não** muda a `config`; **não** cria tabela; **não** entra nos outros bancos (`clara`, `clinica_teste`, `n8n`).

## Caminho de volta

Para uma clínica, com OK da Erica e sem reiniciar o n8n (uns 2 minutos):

```bash
cd /opt/keshion/scripts
bash usuario_limitado.sh voltar clinicateste0001 /opt/keshion/versoes/credenciais/clinicateste0001-AAAAMMDD-HHMMSS.json
bash usuario_limitado.sh voltar clarapg0000001   /opt/keshion/versoes/credenciais/clarapg0000001-AAAAMMDD-HHMMSS.json
```

O `voltar` termina mostrando "usuário clinica_teste" (ou "clara"): a credencial voltou para o dono. O usuário `_app` e as permissões podem ficar (não atrapalham). Para tirar de vez (só se a Erica pedir), como superusuário:

```sql
-- no banco da clínica (ex.: clinica_teste)
DROP OWNED BY clinica_teste_app;
-- no banco postgres
GRANT CONNECT, TEMPORARY ON DATABASE clinica_teste TO PUBLIC;
DROP ROLE clinica_teste_app;
```

e apagar a linha `CLINICA_TESTE_APP_DB_PASSWORD` do `.env` (há cópia do `.env` de antes em `/opt/keshion/.env.antes-usuario-limitado-*`).

## Riscos conhecidos

- O `usuario_limitado.sql` não foi rodado em banco de teste antes (criar usuário vale para o servidor inteiro, não só para um banco descartável). Por isso a ordem é clínica de teste primeiro, com o `conferir` antes da demo.
- A troca da credencial usa o `import:credentials` do n8n com o n8n ligado (como o `import:workflow` da publicação). O n8n lê a credencial a cada execução; o teste único confirma.
- O arquivo temporário com a credencial aberta fica só dentro do contêiner do n8n, em `/tmp`, por segundos, e é apagado no fim (também quando dá erro).
