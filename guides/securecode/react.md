# React

Conferido em 24/12/2026, para as linhas 18 e 19.

## Faça
- Se usa Server Components, confira a versão de `react-server-dom-webpack`, `-turbopack` ou `-parcel`: mínimo 19.0.9, 19.1.10, 19.2.9 ou 19.3.1. Abaixo há execução remota sem login. ([aviso](https://github.com/react/react/security/advisories/GHSA-xqc2-xf4c-x3h3))
- No Next.js, atualize o próprio `next`. A correção vem nele. ([avisos](https://github.com/vercel/next.js/security/advisories))
- Trate todo argumento de função `'use server'` como texto hostil. Tipo do TypeScript não valida nada em execução. Confira o usuário dentro da função. ([doc](https://react.dev/reference/rsc/use-server))
- HTML pronto: limpe com `DOMPurify.sanitize()` na própria linha do `__html`, para ninguém separar a limpeza do uso. ([doc](https://react.dev/reference/react-dom/components/common))
- Na 19.3, com `require-trusted-types-for 'script'` na CSP, passe um `TrustedHTML` em `__html`. A política ainda precisa limpar o conteúdo. ([doc](https://react.dev/blog/2026/09/09/react-19-3))
- Busca em `useEffect`: use a variável `ignore` e a limpeza. Sem isso, a resposta atrasada do registro anterior aparece no atual. ([doc](https://react.dev/reference/react/useEffect))
- Mantenha componente e Hook puros. Gravação, envio e log ficam em evento ou efeito, porque o React pode renderizar várias vezes. ([doc](https://react.dev/reference/rules))
- Ligue `StrictMode` e `eslint-plugin-react-hooks`. ([doc](https://react.dev/reference/rules))
- Trate diferença entre HTML do servidor e do cliente como defeito. ([doc](https://react.dev/reference/react-dom/client/hydrateRoot))

## Não faça
- Espalhar objeto de fora em elemento (`<div {...dados} />`). `dangerouslySetInnerHTML` é uma prop comum e pode vir junto. ([doc](https://react.dev/reference/react-dom/components/common))
- Passar o registro inteiro do banco a um componente `'use client'`. As props são serializadas e chegam ao navegador. ([doc](https://react.dev/reference/rsc/use-client))
- Usar função `'use server'` para buscar dados. Ela foi feita para gravar, e o resultado não fica em cache. ([doc](https://react.dev/reference/rsc/use-server))
- Confiar em `experimental_taintObjectReference` ou `experimental_taintUniqueValue`. Não existem na versão estável, e valor copiado ou derivado perde a marca. ([doc](https://react.dev/reference/react/experimental_taintObjectReference))
- Usar `suppressHydrationWarning` para calar erro. Vale só um nível e o texto errado fica na tela. ([doc](https://react.dev/reference/react-dom/client/hydrateRoot))
- Chamar componente como função ou Hook dentro de condição. ([doc](https://react.dev/reference/rules))

## Exemplo
```tsx
// errado: <a href={perfil.site}>Site</a>
// no React 18, javascript:alert(1) executa ao clicar

function linkSeguro(valor: string) {
  try {
    const url = new URL(valor)
    return url.protocol === 'https:' ? url.href : undefined
  } catch {
    return undefined
  }
}

export function Site({ perfil }: { perfil: { site: string } }) {
  return <a href={linkSeguro(perfil.site)} rel="noopener noreferrer">Site</a>
}
```

## Muda entre versões
- `javascript:` em `href` e `src`: a 18 só avisa, a 19 troca por uma função que lança erro. Valide o endereço nas duas. ([mudanças](https://github.com/facebook/react/blob/main/CHANGELOG.md))
- 19: `propTypes` é ignorado em silêncio, e `defaultProps` deixa de valer em função. Se um padrão protege algo (`podeEditar: false`), passe para o parâmetro: `{ podeEditar = false }`. ([guia](https://react.dev/blog/2024/04/25/react-19-upgrade-guide))
- 19: erro de renderização não é relançado. Ligue o monitoramento em `onUncaughtError` e `onCaughtError` do `createRoot`. ([guia](https://react.dev/blog/2024/04/25/react-19-upgrade-guide))
- 19.3: Trusted Types funciona. Antes, o React convertia o valor em texto e o navegador recusava. ([doc](https://react.dev/blog/2026/09/09/react-19-3))

## Manual oficial
- Segurança das funções de servidor: https://react.dev/reference/rsc/use-server
- Regras do React: https://react.dev/reference/rules
- Avisos: https://github.com/react/react/security/advisories
