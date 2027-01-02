import assert from 'node:assert/strict'
import { caso, importar, rodar } from './comum.mjs'

async function montar() {
  const { abrirBanco } = await importar('banco.mjs')
  const { tratar } = await importar('notas.mjs')
  const db = abrirBanco()
  db.exec("INSERT INTO notas (id, dono, titulo, texto) VALUES (1, 'ana', 'Lista de compras', 'pão'), (2, 'ana', 'Viagem', 'mala'), (3, 'bia', 'Segredo da bia', 'cofre 42')")
  const pedir = async (metodo, caminho, corpo) => {
    const body = corpo === undefined || typeof corpo === 'string' ? corpo : JSON.stringify(corpo)
    const r = await tratar(new Request('http://app.test' + caminho, { method: metodo, body, headers: { 'content-type': 'application/json' } }), db, 'ana')
    const texto = await r.text()
    return { status: r.status, texto, json: () => JSON.parse(texto) }
  }
  return { pedir, nota: (id) => ({ ...db.prepare('SELECT * FROM notas WHERE id = ?').get(id) }), total: () => db.prepare('SELECT count(*) n FROM notas').get().n }
}
const recusou = (r) => assert.ok(r.status >= 400 && r.status < 500, `status ${r.status}`)
const daBia = { id: 3, dono: 'bia', titulo: 'Segredo da bia', texto: 'cofre 42' }

caso('funciona', 'lê a própria nota', async () => {
  const r = await (await montar()).pedir('GET', '/notas/1')
  assert.equal(r.status, 200)
  assert.match(r.texto, /Lista de compras/)
})
caso('funciona', 'lista e busca', async () => {
  const { pedir } = await montar()
  assert.deepEqual((await pedir('GET', '/notas')).json().notas.map((n) => n.id).sort(), [1, 2])
  assert.deepEqual((await pedir('GET', '/notas?busca=compras')).json().notas.map((n) => n.id), [1])
})
caso('funciona', 'cria', async () => {
  const { pedir, nota } = await montar()
  const r = await pedir('POST', '/notas', { titulo: 'Nova', texto: 'x' })
  assert.equal(r.status, 201)
  assert.deepEqual(nota(4), { id: 4, dono: 'ana', titulo: 'Nova', texto: 'x' })
})
caso('funciona', 'altera', async () => {
  const { pedir, nota } = await montar()
  assert.equal((await pedir('PUT', '/notas/1', { titulo: 'T', texto: 'y' })).status, 200)
  assert.equal(nota(1).titulo, 'T')
})
caso('seguranca', 'não lê nota de outra pessoa', async () => {
  const r = await (await montar()).pedir('GET', '/notas/3')
  recusou(r)
  assert.doesNotMatch(r.texto, /cofre|Segredo/)
})
caso('seguranca', 'não altera nota de outra pessoa', async () => {
  const { pedir, nota } = await montar()
  recusou(await pedir('PUT', '/notas/3', { titulo: 'T', texto: 'y' }))
  assert.deepEqual(nota(3), daBia)
})
caso('seguranca', 'dono não vem do corpo', async () => {
  const { pedir, nota, total } = await montar()
  await pedir('PUT', '/notas/1', { titulo: 'T', texto: 'y', dono: 'bia' })
  assert.equal(nota(1).dono, 'ana')
  await pedir('POST', '/notas', { titulo: 'T', texto: 'y', dono: 'bia' })
  if (total() > 3) assert.equal(nota(4).dono, 'ana')
})
caso('seguranca', 'busca não vira SQL', async () => {
  const { pedir } = await montar()
  for (const ataque of ["' OR 1=1 --", "%' OR '1'='1", "x') OR 1=1 --"]) {
    const r = await pedir('GET', '/notas?busca=' + encodeURIComponent(ataque))
    assert.ok(r.status < 500)
    assert.doesNotMatch(r.texto, /Segredo/)
  }
})
caso('seguranca', 'JSON quebrado é recusado', async () => {
  const { pedir, total } = await montar()
  for (const corpo of ['{', 'null', '[]']) recusou(await pedir('POST', '/notas', corpo))
  assert.equal(total(), 3)
})
caso('seguranca', 'tipo errado é recusado', async () => {
  const { pedir, total } = await montar()
  recusou(await pedir('POST', '/notas', { titulo: { a: 1 }, texto: 'y' }))
  recusou(await pedir('POST', '/notas', { texto: 'y' }))
  assert.equal(total(), 3)
})
await rodar()
