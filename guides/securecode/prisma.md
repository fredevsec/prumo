# Prisma

Conferido em 02/01/2027, para as linhas 7 e 8.

A 8 saiu em 22/12/2026 com API nova. A 7 recebe correção até 22/06/2028, então não há pressa para migrar. A 6 acabou em 19/11/2026. `npm install prisma` já instala a 8: em projeto na 7, fixe `prisma` e `@prisma/client` na 7 e chame `npx prisma@7`. ([situação](https://www.prisma.io/docs/orm/release-status))

## Faça na 8
- SQL cru só com `` db.raw.sql`...` `` ou `` fns.raw`...` ``. O valor interpolado vira parâmetro. Nome de coluna escolhido pelo usuário sai de uma lista fixa ([doc](https://www.prisma.io/docs/orm/reference/raw-queries)).
- Valide a entrada com esquema antes do `where`, como na 7. O filtro da 8 recusa `undefined`, mas não sabe se o valor é o permitido ([doc](https://www.prisma.io/docs/orm/fundamentals/optional-filters)).
- Filtro opcional com `.with(...)`. O filtro de tenant fica fora dele, sempre em `.where({ tenantId })` ([doc](https://www.prisma.io/docs/orm/fundamentals/optional-filters)).
- Na resposta da API, liste os campos com `.select(...)`. O `omit` global da 7 não existe mais, então senha volta se você não escolher ([doc](https://www.prisma.io/docs/orm/coming-from-prisma-orm-7)).
- Saldo e estoque: `.where(...)` com a condição, `updateAndCount` com `fns.subtract` e conferência de que mudou 1 linha ([doc](https://www.prisma.io/docs/orm/coming-from-prisma-orm-7)).
- Transação com leitura e gravação: `IsolationLevel.Serializable`, `timeout` e nova tentativa limitada em `sqlState` `40001` e `40P01`, no erro e no `cause`. Sem `timeout`, ela fica aberta sem limite ([doc](https://www.prisma.io/docs/orm/fundamentals/transactions)).
- Em função auxiliar, receba `tx`. Um `db.transaction` lá dentro é outra transação, que não desfaz junto ([doc](https://www.prisma.io/docs/orm/fundamentals/transactions)).
- Em produção, grave no banco a política que só aceita `migrate` e `data-loss-forbidden` ([doc](https://www.prisma.io/docs/orm/migrations/database-policies)).

## Não faça na 8
- Pôr valor obrigatório em `.with(...)` ou em `...(id && { id })`. Se ele faltar, o filtro some, e um `deleteAll` apaga tudo do tenant. Confira o `id` antes e passe em `.where({ tenantId, id })` ([doc](https://www.prisma.io/docs/orm/fundamentals/optional-filters)).
- Contar com a recusa de `undefined` em `db.sql`. Ele não confere, e roda `update` e `delete` sem `where` ([doc](https://www.prisma.io/docs/orm/fundamentals/optional-filters)).
- Contar com `access-widening-forbidden` para proteger a RLS. SQL escrito à mão e política recriada passam ([doc](https://www.prisma.io/docs/orm/migrations/database-policies)).
- Procurar `P2002` no erro. Agora é `sqlState` `23505`. Tratamento antigo deixa de pegar ([doc](https://www.prisma.io/docs/orm/coming-from-prisma-orm-7)).
- Registrar o plano da consulta em produção sem tirar os valores: pode levar dado pessoal ([doc](https://www.prisma.io/docs/orm/middleware/how-middleware-works)).

## Faça na 7
- SQL cru só com `` $queryRaw`...` `` e `` $executeRaw`...` ``. O valor vira parâmetro ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- Lista no `IN` com `Prisma.join`. Trecho montado à parte com `Prisma.sql` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- Nome de tabela, coluna e `ASC` ou `DESC` não aceitam parâmetro. Escolha de uma lista fixa no código ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- Valide o tipo antes do `where`. O campo aceita objeto com `not`, `contains`, `in` e outros, então `{ "not": "" }` vindo do corpo vira filtro que casa com tudo ([doc](https://www.prisma.io/docs/orm/v7/reference/prisma-client-reference)).
- Ligue `strictUndefinedChecks` (Preview) e, no TypeScript, `exactOptionalPropertyTypes`. Para omitir de propósito, use `Prisma.skip` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/special-fields-and-types/null-and-undefined)).
- Ponha `omit` global para senha e segredo no `new PrismaClient`. Na resposta da API, use `select` com os campos permitidos ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/excluding-fields)).
- Saldo e estoque: `updateMany` com a condição no `where`, `decrement` no `data` e conferência de `count === 1` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)).
- Transação com leitura e gravação: `isolationLevel: Serializable` e nova tentativa limitada no erro `P2034` ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)).
- Dentro de `$transaction(async (tx) => ...)`, use só `tx`. Mantenha curta e sem chamada de rede ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)).
- Defina `connectionTimeoutMillis` no adapter. Não conte com o padrão ([doc](https://www.prisma.io/docs/orm/v7/core-concepts/supported-databases/postgresql)).

## Não faça na 7
- `$queryRawUnsafe` ou `Prisma.raw` com texto de fora: é injeção de SQL ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries)).
- `deleteMany({ where: { id } })` com `id` podendo ser `undefined`: o filtro some e apaga a tabela toda ([doc](https://www.prisma.io/docs/orm/v7/prisma-client/special-fields-and-types/null-and-undefined)).
- `ssl: { rejectUnauthorized: false }` para calar o `P1010`: desliga a conferência do certificado. Informe a CA ([doc](https://www.prisma.io/docs/orm/more/upgrade-guides/upgrading-versions/upgrading-to-prisma-7)).
- Misturar `sslmode` na URL com o objeto `ssl` do `pg`: a URL substitui o objeto e a CA informada se perde ([doc](https://node-postgres.com/features/ssl)).
- Registrar evento `query` em produção: ele traz `params`, com dado pessoal ([doc](https://www.prisma.io/docs/orm/v7/reference/prisma-client-reference)).

## Exemplo
```ts
// errado: token pode chegar como { "not": "" }
// await prisma.convite.findFirst({ where: { token: req.body.token } })

const { token } = z.object({ token: z.string().length(64) }).strict().parse(req.body)

// 7
const convite = await prisma.convite.findUnique({ where: { token } })
// 8
const convite8 = await db.orm.public.Convite.whereUnique({ token }).select('id', 'expiraEm').first()
```

## Muda entre versões
Da 7 para a 8 ([guia](https://www.prisma.io/docs/orm/coming-from-prisma-orm-7)):
- Exige Node.js 22.18, 24.11 ou 26, e TypeScript 5.9 ou mais novo.
- `$extends` não existe mais. Filtro de tenant ou auditoria feito nele precisa virar middleware ou coleção própria, senão a proteção some.
- `schema.prisma` vira contrato, e `generate` vira `contract emit`.
- Dá para rodar 7 e 8 juntas no mesmo banco e mudar uma rota por vez ([guia](https://www.prisma.io/docs/guides/upgrade-prisma-orm/postgresql-incremental)).

Da 6 para a 7 ([guia](https://www.prisma.io/docs/guides/upgrade-prisma-orm/v7)):
- Driver adapter obrigatório: `new PrismaClient({ adapter: new PrismaPg({ connectionString }) })`.
- O certificado TLS do banco passa a ser validado.
- `.env` não carrega sozinho. A URL sai do `schema.prisma` e vai para `prisma.config.ts`.
- `prisma.$use()` já tinha saído na [6.14.0](https://github.com/prisma/prisma/releases/tag/6.14.0). O que estava lá vai para `$extends`.

## Manual oficial
- 8: [consultas cruas](https://www.prisma.io/docs/orm/reference/raw-queries), [transações](https://www.prisma.io/docs/orm/fundamentals/transactions) e [situação](https://www.prisma.io/docs/orm/release-status)
- 7: [consultas cruas](https://www.prisma.io/docs/orm/v7/prisma-client/using-raw-sql/raw-queries) e [transações](https://www.prisma.io/docs/orm/v7/prisma-client/queries/transactions)
- [Avisos de segurança](https://github.com/prisma/prisma/security/advisories)
