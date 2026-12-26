# Medusa

Conferido em 24/12/2026, para a linha 2. A documentação aberta é a da versão atual (2.25).

## Faça
- Atualize para 2.25.4 ou mais nova. Toda versão 2 anterior trava com uma query string montada, sem login. ([notas](https://github.com/medusajs/medusa/releases/tag/v2.25.4))
- Recuse subir sem `JWT_SECRET` e `COOKIE_SECRET`. Antes da 2.16.0, o `defineConfig` usa `supersecret` quando faltam, até em produção. ([código](https://github.com/medusajs/medusa/blob/v2.13.1/packages/core/utils/src/common/define-config.ts))
- Rota própria fora de `/admin` e `/store/customers/me` nasce pública. Proteja com `authenticate("customer", ["session", "bearer"])` em `src/api/middlewares.ts`. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/protected-routes))
- Tire o cliente de `req.auth_context.actor_id` e filtre a consulta por ele. `authenticate` confere o tipo de ator, não o dono. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/protected-routes))
- Corpo: `validateAndTransformBody(Esquema)` e leia só `req.validatedBody`. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/validation))
- Esquema com `.refine()` ou `.transform()`: chame `.strict()` antes. Na 2.13 só o objeto simples recusa campo extra sozinho. ([código](https://github.com/medusajs/medusa/blob/v2.13.1/packages/core/framework/src/zod/zod-helpers.ts))
- Consulta: `validateAndTransformQuery` com lista `allowed` de campos. Ela só vale para todos a partir da 2.20.1. ([notas](https://github.com/medusajs/medusa/releases/tag/v2.20.1))
- Crie limite de tentativas em `/auth/*` e na recuperação de senha. O Medusa não traz limite nem bloqueio de conta. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/middlewares))
- `STORE_CORS`, `ADMIN_CORS` e `AUTH_CORS` com origem exata. ([doc](https://docs.medusajs.com/learn/configurations/medusa-config))
- Se loja e painel ficam no mesmo site da API, defina `cookieOptions.sameSite` como `lax`. Em produção a 2.13 usa `none`. ([código](https://github.com/medusajs/medusa/blob/v2.13.1/packages/core/framework/src/http/express-loader.ts))
- Webhook: `bodyParser: { preserveRawBody: true }` e assinatura sobre `req.rawBody`. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/parse-body))
- Dinheiro e estoque em workflow com `acquireLockStep` e `releaseLockStep`, com `ownerId` único e `ttl` maior que a execução. ([doc](https://docs.medusajs.com/resources/infrastructure-modules/locking))
- Produção: Redis para sessão, eventos, locks e workflows, arquivos em S3 e instância `worker` separada. ([doc](https://docs.medusajs.com/learn/deployment/general))

## Não faça
- Tratar a chave publicável (`x-publishable-api-key`) como login: ela é pública e só escolhe o canal de venda. ([doc](https://docs.medusajs.com/resources/commerce-modules/api-key/concepts))
- Pôr segredo em variável `VITE_`: ela vai para o código do painel. ([doc](https://docs.medusajs.com/learn/fundamentals/admin/environment-variables))
- `export const AUTHENTICATE = false` em rota de `/admin`: abre para todos. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/protected-routes))
- Achar que `allowUnauthenticated: true` recusa token inválido: ele deixa passar sem `auth_context`. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/protected-routes))
- CORS com `/vercel\.app$/`: aceita o site de qualquer pessoa nesse domínio. A documentação usa isso só como exemplo de padrão. ([doc](https://docs.medusajs.com/learn/configurations/medusa-config))
- Passar `req.body` direto ao serviço ou ao MikroORM: antes da 2.13.6 ele tem injeção de SQL por objeto. ([aviso](https://github.com/advisories/GHSA-gwhv-j974-6fxm))
- Contar com middleware próprio para trocar o do núcleo: os dois rodam. ([doc](https://docs.medusajs.com/learn/fundamentals/api-routes/middlewares))

## Exemplo
```ts
// errado: rota pública que confia no corpo
// export const POST = (req, res) => trocar(req.body.customer_id, req.body)
export default defineMiddlewares({
  routes: [{
    matcher: "/store/trocas*",
    methods: ["POST"],
    middlewares: [
      authenticate("customer", ["session", "bearer"]),
      validateAndTransformBody(TrocaSchema),
    ],
  }],
})
// na rota: req.auth_context.actor_id e req.validatedBody
```

## Muda entre versões
- 2.16.0: sai o segredo padrão. Sem segredo, produção não sobe. ([notas](https://github.com/medusajs/medusa/releases/tag/v2.16.0))
- 2.21.0: rotas da loja só devolvem campo da lista permitida. ([notas](https://github.com/medusajs/medusa/releases/tag/v2.21.0))
- 2.24.0: segundo fator reforçado e CSP mais rígida em `/static`. ([notas](https://github.com/medusajs/medusa/releases/tag/v2.24.0))

## Manual oficial
- Implantação: https://docs.medusajs.com/learn/deployment/general
- Configuração: https://docs.medusajs.com/learn/configurations/medusa-config
