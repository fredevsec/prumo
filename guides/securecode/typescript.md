# TypeScript

Conferido em 02/01/2027, para a linha 7.1, com o que muda desde a 5.9.

## Faça
- Escreva `"strict": true` no tsconfig, mesmo com o padrão ligado desde a 6.0. Na 5.9 vem desligado. ([notas 6.0](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html))
- Ligue também o que `strict` não inclui: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride` e `noFallthroughCasesInSwitch`. ([tsconfig](https://www.typescriptlang.org/tsconfig/))
- Receba dado externo (`JSON.parse`, corpo HTTP, fila, ambiente) como `unknown` e valide em execução antes de usar. O tipo some na compilação. ([doc](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html), [do's and don'ts](https://www.typescriptlang.org/docs/handbook/declaration-files/do-s-and-don-ts.html))
- Trate o erro do `catch` como `unknown` e confira com `instanceof Error`. ([tsconfig](https://www.typescriptlang.org/tsconfig/))
- Modele estado e resultado como união discriminada e feche o `switch` com `const x: never = valor`. Caso novo sem tratamento vira erro de compilação. ([narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html))
- Compare com `=== null` ou `=== undefined` quando `0` e `""` forem valores válidos. ([narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html))
- Ligue `noEmitOnError` no build. O padrão é `false`, e o `tsc` gera JavaScript mesmo com erro de tipo. ([doc](https://www.typescriptlang.org/tsconfig/noEmitOnError.html))
- Rode `tsc --noEmit` no CI se quem gera o código é o Node ou outro transpilador. O Node remove os tipos sem conferir nada. ([Node](https://nodejs.org/api/typescript.html))
- Para rodar `.ts` direto no Node, ligue `erasableSyntaxOnly` e `verbatimModuleSyntax` e use `import type`. ([Node](https://nodejs.org/api/typescript.html))

## Não faça
- `as Tipo` em dado externo: não há conferência em execução nem erro se estiver errado. ([doc](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html))
- `valor!` para calar o compilador: não confere nada em execução. ([doc](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html))
- `any` ou `as any as T`: desliga a checagem dali em diante. ([doc](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html))
- Função `x is Tipo` que olha um campo só: o compilador confia nela sem provar. ([narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html))
- Tratar `typeof x === "object"` como prova de objeto: `null` também passa. ([narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html))
- `--runExternalCode` sem revisar os `contentMappers` do tsconfig. Cada um é um programa que o `tsc` executa, no CI e na máquina de quem abre o projeto. Trate como dependência: versão exata e revisão. No VS Code ele roda depois que você confia na pasta e dá a permissão. ([7.1](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/))

## Exemplo
```ts
type Pedido = { id: string; valor: number };
// errado
// const p = JSON.parse(corpo) as Pedido;
function lerPedido(corpo: string): Pedido {
  const v: unknown = JSON.parse(corpo);
  if (typeof v !== "object" || v === null) throw new Error("pedido inválido");
  const { id, valor } = v as Record<string, unknown>;
  if (typeof id !== "string" || id.length > 64) throw new Error("id inválido");
  if (typeof valor !== "number" || !Number.isSafeInteger(valor) || valor <= 0)
    throw new Error("valor inválido");
  return { id, valor };
}
```

## Muda entre versões
- 7.1 traz uma API nova, diferente da 6.0. Ferramenta que usa a API antiga, como plugin de lint, pode não rodar. Confira o suporte dela antes de trocar, porque lint parado deixa passar erro. ([7.0](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/), [7.1](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/))
- 7.1: `declare module "*" with { type: "text" }` dá tipo ao import sem conferir se o arquivo existe. O erro só aparece no empacotador ou em execução. ([7.1](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/))
- 7.0: opção descontinuada na 6.0 vira erro: `baseUrl`, `moduleResolution: node`, `target: es5`, `module: amd`, `umd` ou `systemjs`, e `alwaysStrict: false`. ([7.0](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/))
- 6.0 muda padrões: `strict` ligado, `types: []`, `module: esnext`, `target: es2025`, `rootDir` na pasta do tsconfig e `noUncheckedSideEffectImports` ligado. Declare `"types": ["node"]`. ([notas 6.0](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html))
- 6.0 descontinua `baseUrl`, `moduleResolution: node`, `target: es5` e `esModuleInterop: false`. `ignoreDeprecations: "6.0"` só adia: na 7.0 vira erro. ([7.0](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/))
- 5.9: `Buffer` deixou de ser aceito onde se pede `ArrayBuffer`. Atualize `@types/node` ou use `Uint8Array<ArrayBuffer>`, sem `as any`. ([notas 5.9](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-9.html))
- 5.9 traz `module: node20`, estável, para não depender do `nodenext`, que muda. ([notas 5.9](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-9.html))

## Manual oficial
- [Referência do tsconfig](https://www.typescriptlang.org/tsconfig/)
- [Do's and Don'ts](https://www.typescriptlang.org/docs/handbook/declaration-files/do-s-and-don-ts.html)
