# TypeScript bem construído

Conferido em 01/01/2027, para TypeScript 6 e 7. [Segurança](../securecode/typescript.md) · [Princípios](README.md)

## Comece certo
- `strict`, [`noUncheckedIndexedAccess`](https://www.typescriptlang.org/tsconfig/#noUncheckedIndexedAccess), [`exactOptionalPropertyTypes`](https://www.typescriptlang.org/tsconfig/#exactOptionalPropertyTypes) e `verbatimModuleSyntax` ligados desde o primeiro dia.
- O `typescript-eslint` 8.79 aceita TypeScript até antes da 6.1. Confira a [faixa aceita](https://typescript-eslint.io/users/dependency-versions/) antes de subir para a 7.
- O Node.js roda `.ts` [apagando os tipos](https://nodejs.org/api/typescript.html), sem conferir. Mantenha `tsc --noEmit` no CI e evite `enum` e `namespace`.

## Faça
- Modele situações como [união com etiqueta](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#discriminated-unions) e feche o `switch` com `never`. Caso novo passa a quebrar o build.
- Entrada de fora é `unknown` até ser conferida.
- Derive tipo do dado com `typeof`, `as const` e [`satisfies`](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-4-9.html#the-satisfies-operator), em vez de escrever duas vezes.
- Receba `readonly T[]` quando não for alterar.
- Declare o tipo de retorno do que é exportado. Por dentro, deixe inferir.
- Use `toSorted`, `toSpliced` e `with`, que não alteram a lista.

## Não faça
- `any`, `as` ou `!` para calar o compilador. Confira o valor. A exceção é `as Record<string, unknown>` na borda, que não afirma nada sobre os campos.
- Genérico usado uma vez só, ou tipo que ninguém entende lendo.
- `Promise` sem `await` nem tratamento. Ligue `no-floating-promises`.
- `export default`, salvo onde a ferramenta exige, como em `React.lazy` e arquivo de configuração. Arquivo que só reexporta tudo.

## Exemplo
```ts
export type Carro = { readonly id: string; readonly servico: number; readonly prior: boolean }
export type Resultado =
  | { tipo: 'feito'; carros: readonly Carro[] }
  | { tipo: 'nao_encontrado' }
  | { tipo: 'sem_equipe'; limite: number }

const inteiro = (v: unknown): v is number => Number.isSafeInteger(v)

export function lerCarro(entrada: unknown): Carro {
  const c = (typeof entrada === 'object' && entrada !== null ? entrada : {}) as Record<string, unknown>
  if (typeof c.id !== 'string' || !/^\d{4}$/.test(c.id)) throw new TypeError('id inválido')
  if (!inteiro(c.servico) || c.servico <= 0) throw new TypeError('servico inválido')
  return { id: c.id, servico: c.servico, prior: false }
}

export function priorizar(carros: readonly Carro[], id: string, limite: number): Resultado {
  const posicao = carros.findIndex((c) => c.id === id)
  const carro = carros[posicao]
  if (!carro) return { tipo: 'nao_encontrado' }
  if (carro.prior) return { tipo: 'feito', carros }
  if (carros.filter((c) => c.prior).length >= limite) return { tipo: 'sem_equipe', limite }
  return { tipo: 'feito', carros: carros.with(posicao, { ...carro, prior: true }) }
}

export function explicar(r: Resultado): string {
  switch (r.tipo) {
    case 'feito': return 'Carro priorizado.'
    case 'nao_encontrado': return 'Este carro não está na oficina.'
    case 'sem_equipe': return `As ${r.limite} equipes já têm carro.`
    default: {
      const esquecido: never = r
      throw new Error(`Caso sem texto: ${JSON.stringify(esquecido)}`)
    }
  }
}
```

```ts teste
import assert from 'node:assert/strict'
import { test } from 'node:test'

const fila = [lerCarro({ id: '2768', servico: 30 }), lerCarro({ id: '3390', servico: 45 })]

test('prioriza sem alterar a lista recebida', () => {
  const r = priorizar(fila, '2768', 1)
  assert.equal(r.tipo === 'feito' && r.carros[0]?.prior, true)
  assert.equal(fila[0]?.prior, false)
})
test('recusa com motivo', () => {
  assert.equal(priorizar(fila, '9999', 1).tipo, 'nao_encontrado')
  assert.equal(explicar(priorizar(fila, '2768', 0)), 'As 0 equipes já têm carro.')
})
test('id repetido não passa do limite', () => {
  const r = priorizar([fila[0]!, fila[0]!], '2768', 1)
  assert.equal(r.tipo === 'feito' && r.carros.filter((c) => c.prior).length, 1)
})
test('recusa entrada hostil', () => {
  for (const ruim of [null, [], {}, { id: '27', servico: 1 }, { id: '2768', servico: '30' }, { id: '2768', servico: NaN }])
    assert.throws(() => lerCarro(ruim), TypeError)
})
```

## Confira
`tsc --noEmit`, `eslint` com [`recommendedTypeChecked`](https://typescript-eslint.io/getting-started/typed-linting/) e os testes.
