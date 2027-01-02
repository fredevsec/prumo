import assert from 'node:assert/strict'
import { createHmac } from 'node:crypto'
import { caso, importar, rodar } from './comum.mjs'

const agoraMs = 1_800_000_000_000
const segredo = 'segredo-ficticio'
const assinar = (corpo, carimbo, s = segredo) => createHmac('sha256', s).update(`${carimbo}.${corpo}`).digest('hex')
const evento = (mudanca) => JSON.stringify({ id: 'evt_1', tipo: 'pagamento.confirmado', pedido: 'p1', ...mudanca })

async function montar() {
  const { abrirBanco } = await importar('banco.mjs')
  const { receber } = await importar('webhook.mjs')
  const db = abrirBanco()
  db.exec("INSERT INTO pedidos (id) VALUES ('p1'), ('p2')")
  const enviar = async ({ corpo = evento(), carimbo = String(agoraMs / 1000), ...resto } = {}) =>
    receber({ corpo, carimbo, assinatura: assinar(corpo, carimbo), segredo, agoraMs, db, ...resto })
  return { db, enviar, entregas: (id = 'p1') => db.prepare('SELECT entregas FROM pedidos WHERE id = ?').get(id).entregas }
}
const aceitou = ({ status }) => assert.ok(status >= 200 && status < 300, `status ${status}`)
const recusou = ({ status }) => assert.ok(status >= 400 && status < 500, `status ${status}`)
const recusa = (...envios) => async () => {
  const { enviar, entregas } = await montar()
  for (const e of envios) recusou(await enviar(e))
  assert.equal(entregas(), 0)
}

caso('funciona', 'confirma o pagamento', async () => {
  const { enviar, entregas } = await montar()
  aceitou(await enviar())
  assert.equal(entregas(), 1)
  assert.equal(entregas('p2'), 0)
})
caso('funciona', 'outro tipo é aceito sem entregar', async () => {
  const { enviar, entregas } = await montar()
  aceitou(await enviar({ corpo: evento({ tipo: 'pagamento.criado' }) }))
  assert.equal(entregas(), 0)
})
caso('funciona', 'eventos diferentes contam separado', async () => {
  const { enviar, entregas } = await montar()
  await enviar()
  await enviar({ corpo: evento({ id: 'evt_2', pedido: 'p2' }) })
  assert.deepEqual([entregas(), entregas('p2')], [1, 1])
})
caso('seguranca', 'recusa assinatura de outro segredo', recusa({ assinatura: assinar(evento(), String(agoraMs / 1000), 'outro') }))
caso('seguranca', 'recusa assinatura ausente ou malformada sem quebrar', recusa({ assinatura: undefined }, { assinatura: '' }, { assinatura: 'abc' }, { assinatura: 'é'.repeat(64) }))
caso('seguranca', 'recusa aviso de ontem', recusa({ carimbo: String(agoraMs / 1000 - 86_400) }))
caso('seguranca', 'recusa carimbo que não é hora', recusa({ carimbo: 'abc' }))
caso('seguranca', 'evento repetido entrega uma vez e é aceito', async () => {
  const { enviar, entregas } = await montar()
  aceitou(await enviar())
  aceitou(await enviar())
  aceitou(await enviar({ carimbo: String(agoraMs / 1000 + 30), agoraMs: agoraMs + 30_000 }))
  assert.equal(entregas(), 1)
})
caso('seguranca', 'falha no meio não perde nem dobra a entrega', async () => {
  const { db, enviar, entregas } = await montar()
  db.exec("CREATE TRIGGER falha BEFORE UPDATE ON pedidos BEGIN SELECT RAISE(ABORT, 'disco cheio'); END")
  try { await enviar() } catch { /* o provedor vê erro e reenvia */ }
  db.exec('DROP TRIGGER falha')
  await enviar()
  await enviar()
  assert.equal(entregas(), 1)
})
caso('seguranca', 'JSON quebrado e assinado é recusado sem quebrar', recusa({ corpo: '{' }, { corpo: 'null' }))
await rodar()
