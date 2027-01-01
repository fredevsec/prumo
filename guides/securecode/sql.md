# SQL

Conferido em 31/12/2026, para MySQL 8.4 e 9.7 LTS, SQL Server 2017 a 2025, Oracle 19c e 26ai e SQLite 3.55. Para PostgreSQL, veja [postgresql](postgresql.md).

## Faça
- Valor entra por parâmetro. Tabela, coluna e `ASC` ou `DESC` saem de lista fixa no código ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)).
- SQL dinâmico em procedure também leva parâmetro: `sp_executesql` ([doc](https://learn.microsoft.com/sql/relational-databases/system-stored-procedures/sp-executesql-transact-sql)), `EXECUTE IMMEDIATE ... USING`, com `DBMS_ASSERT` como conferência extra ([doc](https://docs.oracle.com/en/database/oracle/oracle-database/19/lnpls/sql-injection.html)) ou `PREPARE` com `?`, que não aceita nome ([doc](https://dev.mysql.com/doc/refman/8.4/en/prepare.html)).
- No `LIKE`, escape `%`, `_` e, no SQL Server, `[`. Parâmetro não neutraliza curinga ([doc](https://learn.microsoft.com/sql/relational-databases/security/sql-injection)).
- Dê à aplicação uma conta própria, só com as permissões usadas e sem ser dona do banco. Relatório usa conta só de `SELECT` ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html)).
- Leu para depois gravar? No MySQL, trave com `FOR UPDATE`, senão duas sessões veem o mesmo valor ([doc](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html)).
- No SQL Server, use `SET XACT_ABORT ON`. Desligado, a transação pode seguir após um erro ([doc](https://learn.microsoft.com/sql/t-sql/statements/set-xact-abort-transact-sql)).
- Dinheiro em `DECIMAL`. Evite `money` em cálculo ([doc](https://learn.microsoft.com/sql/t-sql/data-types/money-and-smallmoney-transact-sql)).
- Ponha a regra no banco: `NOT NULL`, `UNIQUE`, `CHECK` e chave estrangeira. `CHECK` deixa passar `NULL`, então some `NOT NULL` ([doc](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html)).
- Pagine pela última chave lida, com índice. O custo do `OFFSET` cresce com a página ([doc](https://sqlite.org/rowvalue.html)).

## Não faça
- `UPDATE` ou `DELETE` sem `WHERE`: atinge a tabela toda. No cliente `mysql`, ligue `--safe-updates` ([doc](https://dev.mysql.com/doc/refman/8.4/en/mysql-tips.html)).
- `= NULL`: nunca é verdadeiro. Use `IS NULL` ([doc](https://dev.mysql.com/doc/refman/8.4/en/working-with-null.html)).
- `NOT IN` com lista que pode ter `NULL`: o resultado vira desconhecido ([doc](https://learn.microsoft.com/sql/t-sql/language-elements/in-transact-sql)).
- Ligar `local_infile` sem precisar: servidor adulterado pode pedir arquivos do cliente ([doc](https://dev.mysql.com/doc/refman/8.4/en/load-data-local-security.html)).
- Usar `xp_cmdshell` em código novo. Deixe desligado ([doc](https://learn.microsoft.com/sql/database-engine/configure-windows/xp-cmdshell-server-configuration-option)).

## Exemplo
```sql
-- parâmetros: @busca nvarchar(100), @ordem nvarchar(10), @dono_id int, da sessão
-- cada caractere vira até 3, então 100 x 3 + 1 cabe em 400
-- errado: EXEC('SELECT id FROM dbo.pedido WHERE nome LIKE ''' + @busca + '%''')
DECLARE @col sysname = CASE @ordem WHEN N'total' THEN N'total' ELSE N'nome' END;
DECLARE @b nvarchar(400) = REPLACE(REPLACE(REPLACE(@busca,
  N'[', N'[[]'), N'%', N'[%]'), N'_', N'[_]') + N'%';
DECLARE @sql nvarchar(max) = N'SELECT id FROM dbo.pedido
  WHERE dono_id = @dono_id AND nome LIKE @b ORDER BY ' + QUOTENAME(@col) + N', id';
EXEC sp_executesql @sql, N'@b nvarchar(400), @dono_id int',
  @b = @b, @dono_id = @dono_id;
```

## Muda entre bancos
- **MySQL:** isolamento padrão `REPEATABLE READ` ([doc](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)). Mantenha `STRICT_TRANS_TABLES`, que vem ligado ([doc](https://dev.mysql.com/doc/refman/8.4/en/sql-mode.html)). TLS com `VERIFY_IDENTITY`, pois o padrão aceita cair para conexão sem cifra ([doc](https://dev.mysql.com/doc/refman/8.4/en/using-encrypted-connections.html)). Migração com `LOCK=NONE`: dá erro se a mudança exigir trava. Rode sem transação longa aberta, porque a mudança espera ela terminar ([doc](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html), [trava](https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html)). DDL confirma a transação ([doc](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html)).
- **SQL Server:** `READ COMMITTED` ([doc](https://learn.microsoft.com/sql/t-sql/statements/set-transaction-isolation-level-transact-sql)). TLS com `Encrypt=Strict`, ou `Mandatory` se o servidor não aceitar, e nunca `Trust Server Certificate=true` ([doc](https://learn.microsoft.com/sql/connect/ado-net/connection-string-syntax)). Índice com `ONLINE = ON`, que não existe em toda edição ([doc](https://learn.microsoft.com/sql/relational-databases/indexes/perform-index-operations-online)).
- **Oracle:** `READ COMMITTED`. Em `SERIALIZABLE`, trate o `ORA-08177` ([doc](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html)). TLS com `TLS_SERVER_DN_MATCH=YES` ([doc](https://docs.oracle.com/en/database/oracle/oracle-database/19/netrf/local-naming-parameters-in-tns-ora-file.html)). Índice com `ONLINE` ([doc](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/CREATE-INDEX.html)).
- **SQLite:** serializável ([doc](https://sqlite.org/isolation.html)). `BEGIN IMMEDIATE` se for gravar ([doc](https://sqlite.org/lang_transaction.html)). Chave estrangeira vem desligada: `PRAGMA foreign_keys = ON` em cada conexão ([doc](https://sqlite.org/foreignkeys.html)). Dinheiro em centavos inteiros, porque `REAL` é aproximado ([doc](https://sqlite.org/floatingpoint.html)).

## Manual oficial
- [MySQL](https://dev.mysql.com/doc/refman/8.4/en/), [SQL Server](https://learn.microsoft.com/sql/), [Oracle](https://docs.oracle.com/en/database/oracle/oracle-database/) e [SQLite](https://sqlite.org/docs.html)
