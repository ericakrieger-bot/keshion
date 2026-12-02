-- Usuário limitado do banco da clínica (Codex item 15, I1; decisão da Erica de 02/12/2026: "Entra agora").
-- Roteiro completo: USUARIO-LIMITADO.md. Quem roda este arquivo é o usuario_limitado.sh (modo "preparar"), como superusuário,
-- com as variáveis banco, dono e app (ex.: -v banco=clinica_teste -v dono=clinica_teste -v app=clinica_teste_app).
-- A senha vem só da variável de ambiente APP_DB_PASSWORD (lida do /opt/keshion/.env); nunca aparece no comando nem no Git.
-- Pode rodar de novo sem problema (não duplica nada).
\set ON_ERROR_STOP on
\getenv senha APP_DB_PASSWORD
SELECT coalesce(length(:'senha'), 0) < 20 AS senha_curta \gset
\if :senha_curta
  \echo 'ERRO: APP_DB_PASSWORD vazia ou curta demais. Nada foi feito.'
  SELECT 1 / 0;
\endif

-- 1. O usuário: só entra e mexe em linhas. Não cria banco, não cria usuário, não é superusuário.
SELECT format('CREATE ROLE %I LOGIN', :'app') WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'app') \gexec
ALTER ROLE :"app" WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 20;
SET log_statement = 'none';
ALTER ROLE :"app" PASSWORD :'senha';
RESET log_statement;

-- 2. Só este banco: tira o acesso padrão de "todo mundo" (PUBLIC) e dá só ao dono (que já tem) e ao _app.
REVOKE CONNECT, TEMPORARY ON DATABASE :"banco" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"banco" TO :"app";

-- 3. Dentro do banco: lê e grava linhas; a config só lê; não cria nem apaga tabela.
\c :"banco"
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO :"app";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO :"app";
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON config FROM :"app";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO :"app";
ALTER DEFAULT PRIVILEGES FOR ROLE :"dono" IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO :"app";
ALTER DEFAULT PRIVILEGES FOR ROLE :"dono" IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO :"app";

\echo 'usuário limitado pronto:' :app 'no banco' :banco
