---
paths:
  - "**/*.{html,htm,jsx,tsx,vue,svelte,astro,ejs,hbs,njk,twig,erb,cshtml,razor}"
  - "**/*.blade.php"
---
# Web

Base: OWASP Top 10:2025, ASVS 5.0 (V1, V3, V5, V7).

Projeto React Native ou Expo: siga também `.claude/rules/securecode/mobile.md`. Web Crypto ou pedido e resposta cifrados: leia `guides/securecode/criptografia-web.md`.

## XSS
- Deixe o framework escapar. Para texto, use `textContent`.
- HTML de usuário passa por DOMPurify, na mesma linha em que entra na página.
- Em `href` e `src`, aceite só `https:`, `mailto:` ou caminho interno. `javascript:` passa pelo escape do framework.
- JSON dentro de `<script>`: escape `<` como `\u003c`.

## Cabeçalhos em toda resposta de página
- `Content-Security-Policy`: comece por `default-src 'self'; script-src 'self' 'nonce-...'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'`. Sem `unsafe-inline` nem `unsafe-eval` em script.
- `Strict-Transport-Security: max-age=31536000; includeSubDomains` (confirme antes se todo subdomínio tem HTTPS).
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` e `Permissions-Policy` só com o que a tela usa.
- Página com dado pessoal: `Cache-Control: no-store`.

## Cookie e CSRF
- Sessão em cookie `__Host-`, com `HttpOnly`, `Secure`, `SameSite=Lax` ou `Strict` e `Path=/`.
- Nunca guarde token em `localStorage` ou `sessionStorage`.
- Ação que muda dado usa POST, PUT, PATCH ou DELETE, com token CSRF ou conferência de `Origin`. Sem `Origin`, confira `Sec-Fetch-Site` ou `Referer`. Sem nenhum deles, recuse. `SameSite` sozinho não basta.

## Navegador
- CORS: lista exata de origens. Nunca devolva a origem recebida sem conferir.
- `postMessage`: informe o destino exato e confira `event.origin` ao receber.
- Redirecionamento: só caminho interno. Confira com `new URL(destino, base).origin === base`, pois `//outro.com` e `/\outro.com` parecem internos.
- Script de terceiro: evite. Se precisar, fixe a versão e use `integrity`.
- Link externo em aba nova: `rel="noopener noreferrer"`.

## Pacote do navegador
- Variável com prefixo `NEXT_PUBLIC_`, `VITE_` ou `REACT_APP_` é pública. Nunca ponha segredo nela.
- Não publique mapa de código (`.map`) com o fonte em produção.
- Em componente de servidor, envie ao cliente só os campos que a tela mostra. Server Action e Route Handler são rotas públicas: confira login, permissão e entrada dentro de cada um. No Next.js, `proxy.ts` (antigo `middleware.ts`) e `layout` servem só de filtro inicial. A conferência que vale fica junto do acesso ao dado.

## Teste de abuso
`<img src=x onerror=alert(1)>` em cada campo mostrado, `javascript:alert(1)` em cada link, POST sem token CSRF e `?next=//exemplo.com`.
