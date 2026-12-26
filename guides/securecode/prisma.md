# Prisma

Conferido em 24/12/2026, para as linhas 6 e 7.

## Faça
- SQL cru só com `` $queryRaw`...` `` e `` $executeRaw`...` ``. O valor vira parâmetro ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- Lista no `IN` com `Prisma.join`. Trecho montado à parte com `Prisma.sql` ([doc](https://www.prisma.io/docs/orm/prisma-client/using-raw-sql/raw-queries)).
- Nome de tabela, coluna e `ASC` ou `DESC` não aceitam parâmetro. Escolha de uma lista fixa no código ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- Valide o tipo antes do `where`. O campo aceita objeto com `not`, `contains`, `in` e outros, então `{ "not": "" }` vindo do corpo vira filtro que casa com tudo ([doc](https://www.prisma.io/docs/orm/v7/reference/prisma-client-reference)).
- Ligue `strictUndefinedChecks` (Preview) e, no TypeScript, `exactOptionalPropertyTypes`. Para omitir de propósito, use `Prisma.skip` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/special-fields-and-types/null-and-undefined)).
- Ponha `omit` global para senha e segredo no `new PrismaClient`. Na resposta da API, use `select` com os campos permitidos ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/excluding-fields)).
- Saldo e estoque: `updateMany` com a condição no `where`, `decrement` no `data` e conferência de `count === 1` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)).
- Transação com leitura e gravação: `isolationLevel: Serializable` e nova tentativa limitada no erro `P2034` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)).
- Dentro de `$transaction(async (tx) => ...)`, use só `tx`. Mantenha curta e sem chamada de rede ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)).
- Na 7, defina `connectionTimeoutMillis` no adapter. Não conte com o padrão ([doc](https://www.prisma.io/docs/orm/v7/core-concepts/supported-databases/postgresql)).

## Não faça
- `$queryRawUnsafe` ou `Prisma.raw` com texto de fora: é injeção de SQL ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- `deleteMany({ where: { id } })` com `id` podendo ser `undefined`: o filtro some e apaga a tabela toda ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/special-fields-and-types/null-and-undefined)).
- `ssl: { rejectUnauthorized: false }` para calar o `P1010` na 7: desliga a conferência do certificado. Informe a CA ([doc](https://www.prisma.io/docs/orm/more/upgrade-guides/upgrading-versions/upgrading-to-prisma-7)).
- Misturar `sslmode` na URL com o objeto `ssl` do `pg`: a URL substitui o objeto e a CA informada se perde ([doc](https://node-postgres.com/features/ssl)).
- Registrar evento `query` em produção: ele traz `params`, com dado pessoal ([doc](https://www.prisma.io/docs/orm/v7/reference/prisma-client-reference)).

## Exemplo
```ts
// errado: token pode chegar como { "not": "" }
// await prisma.convite.findFirst({ where: { token: req.body.token } })

const { token } = z.object({ token: z.string().length(64) }).strict().parse(req.body)
const convite = await prisma.convite.findUnique({ where: { token } })
```

## Muda entre versões
Da 6 para a 7 ([guia](https://www.prisma.io/docs/orm/more/upgrade-guides/upgrading-versions/upgrading-to-prisma-7)):
- Driver adapter obrigatório: `new PrismaClient({ adapter: new PrismaPg({ connectionString }) })`.
- O certificado TLS do banco passa a ser validado. Na 6, confira isso à mão.
- `.env` não carrega sozinho. A URL sai do `schema.prisma` e vai para `prisma.config.ts`.
- `prisma.$use()` já saiu na [6.14.0](https://github.com/prisma/prisma/releases/tag/6.14.0). Filtro de tenant ou auditoria feito em middleware precisa ir para `$extends`, senão a proteção some.
- Gerador `prisma-client`, com `output` obrigatório, e pacote ESM. `migrate dev` não roda mais `generate` nem seed.
- As páginas sem `/v7/` no endereço já descrevem a 8, com API diferente (`db.transaction`). Use as de `/v7/`.

## Manual oficial
- [Consultas cruas e injeção](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)
- [Transações](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)
- [Avisos de segurança](https://github.com/prisma/prisma/security/advisories)
