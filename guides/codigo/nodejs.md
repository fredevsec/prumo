# Node.js bem construído

Conferido em 01/01/2027, para Node.js 26. [Segurança](../securecode/nodejs.md) · [Princípios](README.md) · [TypeScript](typescript.md)

## Comece certo
- Em produção, use versão [LTS](https://nodejs.org/en/about/previous-releases) e fixe em `engines`. `"type": "module"` no `package.json`.
- A plataforma já traz [`fetch`](https://nodejs.org/api/globals.html#fetch), [teste](https://nodejs.org/api/test.html), [`parseArgs`](https://nodejs.org/api/util.html#utilparseargsconfig), [`--env-file`](https://nodejs.org/api/cli.html#--env-filefile) e `--watch`. Procure ali antes do npm.
- Leia e confira a configuração uma vez, ao iniciar. Se faltar algo, encerre com mensagem clara.

## Faça
- Dê prazo a toda chamada externa com [`AbortSignal.timeout`](https://nodejs.org/api/globals.html#static-method-abortsignaltimeoutdelay) e repasse o `signal` até o fim.
- Limite o paralelismo. `Promise.all` sobre mil itens abre mil conexões.
- Arquivo ou resposta grande passa por [`pipeline`](https://nodejs.org/api/stream.html#streampipelinesource-transforms-destination-options), que trata erro e ritmo.
- Encerre direito: no `SIGTERM`, pare de aceitar, termine o que está em andamento, feche o banco e dê um limite.
- Conta pesada vai para [`worker_threads`](https://nodejs.org/api/worker_threads.html). No laço principal, ela trava todos.
- Registro em JSON numa linha, com identificador do pedido.
- `new Error('contexto', { cause: erro })` ao repassar.

## Não faça
- Função `...Sync` dentro de atendimento de pedido.
- `async` dentro de `forEach`. Ninguém espera.
- Seguir rodando depois de [`uncaughtException`](https://nodejs.org/api/process.html#warning-using-uncaughtexception-correctly). Registre e encerre.
- Guardar sessão ou fila só na memória do processo.

## Exemplo
```js
/** Roda `fazer` em cada item, no máximo `limite` por vez. A primeira falha cancela as demais. */
export async function emParalelo(itens, limite, fazer, sinal) {
  if (!Number.isInteger(limite) || limite < 1) throw new RangeError('limite precisa ser 1 ou mais')
  const falha = new AbortController()
  const corte = sinal ? AbortSignal.any([sinal, falha.signal]) : falha.signal
  const saida = new Array(itens.length)
  let proximo = 0

  async function operario() {
    while (proximo < itens.length) {
      corte.throwIfAborted()
      const i = proximo++
      saida[i] = await fazer(itens[i], corte)
    }
  }

  const operarios = Array.from({ length: Math.min(limite, itens.length) }, () =>
    operario().catch((erro) => { falha.abort(erro); throw erro }))
  // Espera todos pararem, para não sobrar trabalho solto depois do erro
  await Promise.allSettled(operarios)
  // Lança a primeira falha no tempo, não a primeira da lista
  corte.throwIfAborted()
  return saida
}
```

```js teste
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { setTimeout as esperar } from 'node:timers/promises'

test('mantém a ordem e respeita o limite', async () => {
  let agora = 0, pico = 0
  const r = await emParalelo([5, 1, 3, 2], 2, async (n) => {
    pico = Math.max(pico, ++agora); await esperar(n); agora--; return n * 2
  })
  assert.deepEqual(r, [10, 2, 6, 4])
  assert.equal(pico, 2)
})
test('uma falha para o resto e chega a quem chamou', async () => {
  const feitos = []
  await assert.rejects(emParalelo([1, 2, 3, 4, 5, 6], 2, async (n, sinal) => {
    if (n === 1) throw new Error('caiu')
    await esperar(20, undefined, { signal: sinal }); feitos.push(n)
  }), /caiu/)
  assert.deepEqual(feitos, [])
})
test('a causa chega certa mesmo quando quem falha não é o primeiro', async () => {
  await assert.rejects(emParalelo([1, 2], 2, async (n, sinal) => {
    if (n === 2) throw new Error('caiu')
    await esperar(2000, undefined, { signal: sinal })
  }), /caiu/)
})
test('prazo de quem chama cancela', async () => {
  await assert.rejects(emParalelo([1], 1, (_n, sinal) => esperar(2000, undefined, { signal: sinal }), AbortSignal.timeout(10)))
})
test('lista vazia e limite inválido', async () => {
  assert.deepEqual(await emParalelo([], 3, async () => 1), [])
  await assert.rejects(emParalelo([1], 0, async () => 1), RangeError)
})
```

## Confira
`node --test`, análise estática e um encerramento com `SIGTERM` no meio de um pedido.
