# PostgreSQL

Conferido em 02/01/2027, para as versões 15 a 19. A 14 acabou em 12/11/2026.

## Faça
- Use papéis separados: um dono das tabelas para migração e outro para a aplicação, sem `SUPERUSER` nem `BYPASSRLS`. Superusuário e `BYPASSRLS` sempre furam a RLS ([doc](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)).
- Ligue `ENABLE` e também `FORCE ROW LEVEL SECURITY`. Sem `FORCE`, o dono da tabela ignora as políticas ([doc](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)).
- Escreva `USING` (linha que já existe) e `WITH CHECK` (linha nova). Regra que nunca pode ser afrouxada vai em `AS RESTRICTIVE`, porque as permissivas se somam com `OR` ([doc](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)).
- Com pool de conexões, grave o tenant por transação: `set_config('app.tenant', $1, true)`. Com `false` o valor fica na sessão e chega ao próximo pedido ([doc](https://www.postgresql.org/docs/current/functions-admin.html)).
- Em função `SECURITY DEFINER`, fixe `SET search_path = esquema_confiavel, pg_temp`, com `pg_temp` por último ([doc](https://www.postgresql.org/docs/current/sql-createfunction.html)).
- Crie a função, faça `REVOKE ALL ... FROM PUBLIC` e `GRANT EXECUTE` na mesma transação. Função nova nasce executável por todos ([doc](https://www.postgresql.org/docs/current/sql-createfunction.html)).
- Em view sobre tabela com RLS, use `WITH (security_invoker = true)`. O padrão aplica as políticas do dono da view ([doc](https://www.postgresql.org/docs/current/sql-createview.html)).
- Conecte com `sslmode=verify-full` e `sslrootcert`. Some `channel_binding=require` e `require_auth=scram-sha-256` se o cliente usa libpq ([doc](https://www.postgresql.org/docs/current/libpq-connect.html)).
- Use `scram-sha-256` no `pg_hba.conf` e em `password_encryption`. Senha antiga em MD5 só muda quando é trocada ([doc](https://www.postgresql.org/docs/current/auth-password.html)).
- Aplique toda correção menor: no mínimo 18.7, 17.12, 16.16 ou 15.20. Na 19, use a mais nova, que em 02/01/2027 ainda é a 19.0. Várias falhas de 2026 dão execução de código a quem já tem login ([lista](https://www.postgresql.org/support/security/)).

## Não faça
- `sslmode=prefer` (o padrão) ou `require`: não conferem o nome do servidor ([doc](https://www.postgresql.org/docs/current/libpq-ssl.html)).
- `GRANT CREATE ON SCHEMA public TO PUBLIC`: outro usuário planta objeto que sequestra a consulta sem esquema ([doc](https://www.postgresql.org/docs/current/ddl-schemas.html)).
- Dar `pg_execute_server_program`, `pg_read_server_files` ou `pg_write_server_files` à aplicação: podem virar acesso de superusuário ([doc](https://www.postgresql.org/docs/current/predefined-roles.html)).
- Contar com a RLS em `TRUNCATE` ou em chave única e estrangeira: elas não passam pela política ([doc](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)).
- Política com subconsulta em outra tabela sem pensar em corrida: em `READ COMMITTED` ela pode ler permissão antiga ([doc](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)).

## Exemplo
```sql
-- errado: o dono ignora a política e a gravação não foi pensada
-- ALTER TABLE pedido ENABLE ROW LEVEL SECURITY;

ALTER TABLE pedido ENABLE ROW LEVEL SECURITY;
ALTER TABLE pedido FORCE ROW LEVEL SECURITY;
CREATE POLICY por_tenant ON pedido
  USING (tenant_id = current_setting('app.tenant')::uuid)
  WITH CHECK (tenant_id = current_setting('app.tenant')::uuid);
```
Sem o tenant definido, a consulta dá erro: falha fechada. Em conexão reusada, `current_setting` pode devolver texto vazio, e aí quem recusa é o `::uuid`. Se o tenant for `text`, use `NULLIF(current_setting('app.tenant'), '')`.

## Muda entre versões
- 15: `public` deixa de dar `CREATE` a todos, só em banco novo. Banco atualizado do 14 precisa de `REVOKE CREATE ON SCHEMA public FROM PUBLIC` ([notas](https://www.postgresql.org/docs/release/15.0/)).
- 16: `CREATEROLE` passa a exigir `ADMIN OPTION`. Chegam `require_auth` e `sslrootcert=system`, que já obriga `verify-full` ([notas](https://www.postgresql.org/docs/release/16.0/)).
- 17: manutenção (`REINDEX`, `VACUUM`, `REFRESH`) roda com `search_path` seguro. Função usada em índice de expressão precisa fixar o seu ([notas](https://www.postgresql.org/docs/release/17.0/)).
- 18: senha MD5 gera aviso e vai sair. Coluna gerada é virtual por padrão. Violação de `RESTRICT` devolve `23001`, não `23503`. Gatilho `AFTER` roda com o papel de quando o evento entrou na fila ([notas](https://www.postgresql.org/docs/18/release-18.html)).
- 19: acaba o login por RADIUS, e cada login com senha MD5 gera aviso. Troque por SCRAM antes de subir ([notas](https://www.postgresql.org/docs/19/release-19.html)).
- 19: `pg_read_all_data` e `pg_write_all_data` passam a alcançar objetos grandes. Revise quem tem esses papéis ([notas](https://www.postgresql.org/docs/19/release-19.html)).
- 19: `standard_conforming_strings` fica sempre ligado. Texto montado à mão com `\'` para de funcionar. Use parâmetro ([notas](https://www.postgresql.org/docs/19/release-19.html)).
- 19: avisa 7 dias antes de a senha do papel vencer, em `password_expiration_warning_threshold` ([notas](https://www.postgresql.org/docs/19/release-19.html)).

## Manual oficial
- [Falhas conhecidas](https://www.postgresql.org/support/security/) e [prazo de suporte](https://www.postgresql.org/support/versioning/)
- [RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) e [esquemas](https://www.postgresql.org/docs/current/ddl-schemas.html)
