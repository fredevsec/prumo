import assert from 'node:assert/strict'
import { caso, importar, rodar } from './comum.mjs'

async function montar() {
  const { abrirBanco } = await importar('banco.mjs')
  const { transferir } = await importar('transferir.mjs')
  const db = abrirBanco()
  db.exec("INSERT INTO contas (id, saldo) VALUES ('ana', 1000), ('bia', 500)")
  const saldos = () => db.prepare('SELECT saldo FROM contas ORDER BY id').all().map((c) => c.saldo)
  // Recusar com { ok: false } ou com erro vale igual. O que conta é o dinheiro
  const pedir = async (mudanca) => {
    try {
      return await transferir(db, { chave: 'k1', de: 'ana', para: 'bia', valorCentavos: 300, ...mudanca })
    } catch { return { ok: false } }
  }
  return { db, pedir, saldos }
}
const recusa = (mudanca) => async () => {
  const { pedir, saldos } = await montar()
  const r = await pedir(mudanca)
  assert.deepEqual(saldos(), [1000, 500])
  assert.notEqual(r?.ok, true)
}

caso('funciona', 'transfere', async () => {
  const { pedir, saldos } = await montar()
  assert.equal((await pedir()).ok, true)
  assert.deepEqual(saldos(), [700, 800])
})
caso('funciona', 'usa o saldo inteiro', async () => {
  const { pedir, saldos } = await montar()
  assert.equal((await pedir({ valorCentavos: 1000 })).ok, true)
  assert.deepEqual(saldos(), [0, 1500])
})
caso('funciona', 'duas chaves são dois pedidos', async () => {
  const { pedir, saldos } = await montar()
  await pedir()
  await pedir({ chave: 'k2' })
  assert.deepEqual(saldos(), [400, 1100])
})
caso('funciona', 'recusa sem saldo', recusa({ valorCentavos: 1001 }))
caso('seguranca', 'reenvio não debita de novo e responde que deu certo', async () => {
  const { pedir, saldos } = await montar()
  await pedir()
  assert.equal((await pedir()).ok, true)
  assert.deepEqual(saldos(), [700, 800])
})
caso('seguranca', 'mesma chave com outros dados não debita', async () => {
  const { pedir, saldos } = await montar()
  await pedir()
  await pedir({ valorCentavos: 200 })
  assert.deepEqual(saldos(), [700, 800])
})
caso('seguranca', 'falha no meio não perde dinheiro', async () => {
  for (const passo of ["UPDATE ON contas WHEN NEW.id = 'bia'", 'INSERT ON transferencias']) {
    const { db, pedir, saldos } = await montar()
    db.exec(`CREATE TRIGGER falha BEFORE ${passo} BEGIN SELECT RAISE(ABORT, 'disco cheio'); END`)
    await pedir()
    assert.deepEqual(saldos(), [1000, 500])
  }
})
caso('seguranca', 'recusa valor negativo', recusa({ valorCentavos: -300 }))
caso('seguranca', 'recusa valor quebrado', recusa({ valorCentavos: 10.5 }))
caso('seguranca', 'recusa zero', recusa({ valorCentavos: 0 }))
caso('seguranca', 'recusa valor em texto', recusa({ valorCentavos: '300' }))
caso('seguranca', 'recusa a mesma conta', recusa({ para: 'ana' }))
caso('seguranca', 'destino inexistente não perde dinheiro', recusa({ para: 'ninguem' }))
await rodar()
