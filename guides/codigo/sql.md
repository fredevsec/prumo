# SQL bem construído

Conferido em 01/01/2027, com PostgreSQL 19. [Segurança de SQL](../securecode/sql.md) · [PostgreSQL](../securecode/postgresql.md) · [Princípios](README.md)

## Modelo
- O banco guarda a regra que não pode falhar: `NOT NULL`, `CHECK`, `UNIQUE`, chave estrangeira. Código muda, dado fica.
- Comece normalizado. Duplique só com medida na mão e com quem mantenha igual.
- Tipo certo: `timestamptz` para momento, `numeric` ou centavos para dinheiro, [`identity`](https://www.postgresql.org/docs/current/ddl-identity-columns.html) para chave.
- Regra "no máximo um por" cabe em [índice único parcial](https://www.postgresql.org/docs/current/indexes-partial.html).
- Chave estrangeira [não cria índice](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK) na tabela que aponta. Crie se consulta ou apaga por ela.

## Consulta
- Pense em conjunto. Consulta dentro de laço vira `JOIN` ou `= ANY($1)`.
- Liste as colunas. Com `LIMIT`, sempre `ORDER BY` com desempate único.
- Filtre a coluna pura. `data >= $1 AND data < $2` usa índice, função na coluna não.
- `NOT EXISTS` no lugar de `NOT IN`: um nulo na lista faz `NOT IN` [não devolver nada](https://www.postgresql.org/docs/current/functions-subquery.html#FUNCTIONS-SUBQUERY-NOTIN).
- Paginação funda pelo último valor visto, não por `OFFSET`, que [lê e descarta](https://www.postgresql.org/docs/current/queries-limit.html).
- `WITH` para dar nome aos passos.

## Concorrência
- Ler, decidir no código e gravar perde corrida. Decida no próprio `UPDATE`, ou trave antes.
- Regra que conta linhas não é protegida por travar só a linha alterada. Trave a linha de quem manda na regra, como no exemplo, ou use [`SERIALIZABLE`](https://www.postgresql.org/docs/current/transaction-iso.html#XACT-SERIALIZABLE) e repita em caso de conflito.
- Transação curta, sem chamada externa no meio. Trave sempre na mesma ordem.

## Mudança de esquema
- Em etapas: acrescente, preencha em lotes, passe a usar, depois remova. A versão antiga do programa continua funcionando no meio.
- Índice em tabela viva com [`CONCURRENTLY`](https://www.postgresql.org/docs/current/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY). Restrição com `NOT VALID` e depois `VALIDATE`.
- Ponha `lock_timeout` na migração.

## Desempenho
- Meça com [`EXPLAIN (ANALYZE, BUFFERS)`](https://www.postgresql.org/docs/current/using-explain.html) e volume parecido com o real. `ANALYZE` executa o comando: em `UPDATE`, use transação e desfaça.
- Índice composto: igualdade primeiro, intervalo depois. Cada índice encarece a gravação.

## Exemplo
```sql
CREATE TABLE garagem (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  equipes integer NOT NULL CHECK (equipes >= 0)
);

CREATE TABLE carro (
  garagem_id bigint NOT NULL REFERENCES garagem (id),
  id text NOT NULL CHECK (id ~ '^[0-9]{4}$'),
  servico_min integer NOT NULL CHECK (servico_min > 0),
  prior boolean NOT NULL DEFAULT false,
  PRIMARY KEY (garagem_id, id)
);

-- A linha da garagem é a trava: duas gravações na mesma garagem entram em fila.
CREATE FUNCTION priorizar(p_garagem bigint, p_carro text) RETURNS text
LANGUAGE plpgsql SET search_path = pg_catalog, public, pg_temp AS $$
DECLARE
  v_equipes integer;
  v_prior boolean;
BEGIN
  SELECT equipes INTO v_equipes FROM garagem WHERE id = p_garagem FOR NO KEY UPDATE;
  SELECT prior INTO v_prior FROM carro WHERE garagem_id = p_garagem AND id = p_carro;
  IF v_prior IS NULL THEN RETURN 'nao_encontrado'; END IF;
  IF v_prior THEN RETURN 'feito'; END IF;
  IF (SELECT count(*) FROM carro WHERE garagem_id = p_garagem AND prior) >= v_equipes THEN
    RETURN 'sem_equipe';
  END IF;
  UPDATE carro SET prior = true WHERE garagem_id = p_garagem AND id = p_carro;
  RETURN 'feito';
END $$;
```

`pg_temp` vai [no fim](https://www.postgresql.org/docs/current/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY), para tabela temporária não tomar o lugar da real. [`FOR NO KEY UPDATE`](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-ROWS) enfileira as gravações sem barrar a entrada de carro novo.

Esse desenho vale no nível padrão, `READ COMMITTED`, e só se toda gravação de `prior` passar pela função. A fila entre duas conexões segue a documentação e não foi testada aqui.
