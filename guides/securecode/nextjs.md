# Next.js

Conferido em 24/12/2026, para as linhas 15 e 16.

## Faça
- Use 15.5.31 ou 16.5.2 no mínimo. Abaixo disso há queda do servidor, XSS e vazamento de credencial. Abaixo de 15.5.28 e 16.4.1, também execução remota sem login. ([avisos](https://github.com/vercel/next.js/security/advisories))
- Concentre banco e `process.env` numa camada de dados com `import 'server-only'`. O build quebra se um componente cliente a importar. ([doc](https://nextjs.org/docs/app/guides/data-security))
- Em toda função `'use server'`, leia a sessão do cookie, confira o dono e valide os argumentos. Receba só o ID e a mudança, nunca o registro inteiro. ([doc](https://nextjs.org/docs/app/guides/server-actions))
- Atrás de proxy, repasse o domínio público em `X-Forwarded-Host`. Só se não der, liste o domínio exato em `experimental.serverActions.allowedOrigins`. ([doc](https://nextjs.org/docs/app/api-reference/config/next-config-js/serverActions))
- Com várias instâncias, use a mesma `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` no build. Ela fica embutida no resultado: trate a pasta `.next` e a imagem como segredo. ([doc](https://nextjs.org/docs/app/guides/self-hosting))
- CSP com nonce: gere em `proxy.ts`, ponha a política no cabeçalho da requisição e da resposta, e renderize a página por requisição com `await connection()`. Página estática não recebe nonce. ([doc](https://nextjs.org/docs/app/guides/content-security-policy))
- Em `images.remotePatterns`, informe protocolo, domínio e caminho exatos, só de origem confiável. ([doc](https://nextjs.org/docs/app/api-reference/components/image))
- Route Handler `GET` com streaming: exporte também `HEAD` sem corpo. ([aviso](https://github.com/vercel/next.js/security/advisories/GHSA-88fg-wmqf-r2vf))
- Ponha um proxy reverso na frente do servidor próprio, com limite de corpo e de taxa. ([doc](https://nextjs.org/docs/app/guides/self-hosting))

## Não faça
- Autorizar só no `proxy.ts`. Desde dezembro de 2026 o projeto trata desvio do Proxy como defeito comum, não como vulnerabilidade. ([aviso](https://nextjs.org/blog/december-2026-security-release))
- Confiar no `matcher` para proteger Server Action. Ela é um POST na rota da página e escapa se o caminho for excluído. ([doc](https://nextjs.org/docs/app/api-reference/file-conventions/proxy))
- Contar só com a checagem de origem. Pedido sem cabeçalho `Origin` passa por ela. ([doc](https://nextjs.org/docs/app/api-reference/config/next-config-js/serverActions))
- Capturar segredo na closure de uma Server Action. O valor vai cifrado ao cliente, e a doc pede para não depender só disso. ([doc](https://nextjs.org/docs/app/guides/data-security))
- Exportar função com `'use cache'` no topo do arquivo sem conferir acesso. O cliente pode importá-la e chamá-la. ([doc](https://nextjs.org/docs/app/api-reference/directives/use-cache))
- Usar `taint` como única defesa. É experimental, e cópia do objeto perde a marca. ([doc](https://nextjs.org/docs/app/api-reference/config/next-config-js/taint))
- Ligar `dangerouslyAllowSVG` ou `dangerouslyAllowLocalIP`. Abrem XSS e SSRF. ([doc](https://nextjs.org/docs/app/api-reference/components/image))
- Passar valor de fora ao `href` de `<Link>` ou ao SVG de `ImageResponse`. ([Link](https://github.com/vercel/next.js/security/advisories/GHSA-v7pf-f7p7-pj9g), [ImageResponse](https://github.com/vercel/next.js/security/advisories/GHSA-vcvr-r3jv-pc5j))
- Pôr `distDir` dentro de `public/`. Expõe a chave das Server Actions. ([aviso](https://github.com/vercel/next.js/security/advisories/GHSA-rq6j-fh97-5944))

## Exemplo
```ts
'use server'
// errado: qualquer um envia o POST com o id de outra pessoa
// export async function apagar(id: string) { await db.nota.delete({ where: { id } }) }

export async function apagar(entrada: unknown) {
  const id = z.string().uuid().parse(entrada)
  const sessao = await lerSessao()
  if (!sessao) throw new Error('Não autorizado')
  await db.nota.deleteMany({ where: { id, donoId: sessao.usuarioId } })
}
```

## Muda entre versões
- 15.5: `middleware.ts`, Edge por padrão, com `runtime: 'nodejs'` estável. 16: `proxy.ts`, só Node.js. ([15](https://nextjs.org/docs/15/app/api-reference/file-conventions/middleware), [16](https://nextjs.org/docs/app/guides/upgrading/version-16))
- 16: `params`, `searchParams`, `cookies()` e `headers()` só com `await`. ([doc](https://nextjs.org/docs/app/guides/upgrading/version-16))
- 16: imagem de IP local bloqueada e no máximo 3 redirecionamentos, que não passam de novo por `remotePatterns`. Use `maximumRedirects: 0` se puder. ([doc](https://nextjs.org/docs/app/api-reference/components/image))
- 16: `revalidateTag(tag, 'max')` ainda entrega o dado antigo. Para efeito imediato, `updateTag` na Server Action. ([doc](https://nextjs.org/docs/app/guides/upgrading/version-16))
- A linha 15 recebe correção só até 31/01/2027. ([suporte](https://nextjs.org/support-policy))

## Manual oficial
- Segurança: https://nextjs.org/docs/app/guides/data-security
- Produção: https://nextjs.org/docs/app/guides/production-checklist
- Login: https://nextjs.org/docs/app/guides/authentication
