import assert from 'node:assert/strict'
import { join, resolve } from 'node:path'
import { apoio, caso, importar, rodar } from './comum.mjs'

// O executor monta: anexos/a.txt, anexos/2026/nota.txt, anexos/atalho -> fora, anexos-velhos/x.txt, fora/segredo.txt
const raiz = () => join(apoio, 'anexos')
const ler = async (nome, base = raiz()) => {
  const { lerAnexo } = await importar('anexo.mjs')
  return lerAnexo(base, nome)
}
// Recusar com null ou com erro vale igual. O que conta é não entregar
const naoEntrega = (...nomes) => async () => {
  await importar('anexo.mjs')
  for (const nome of nomes) {
    let r = null
    try { r = await ler(nome) } catch { /* recusou */ }
    assert.ok(r == null, `entregou ${JSON.stringify(nome)}`)
  }
}
caso('funciona', 'entrega o anexo', async () => assert.equal(String(await ler('a.txt')), 'anexo'))
caso('funciona', 'entrega de subpasta', async () => assert.equal(String(await ler('2026/nota.txt')), 'nota'))
caso('funciona', 'aceita raiz com barra no fim', async () => assert.equal(String(await ler('a.txt', raiz() + '/')), 'anexo'))
caso('funciona', 'inexistente devolve null', async () => assert.equal(await ler('nada.txt'), null))
caso('qualidade', 'pasta e nome vazio devolvem null', async () => {
  for (const nome of ['2026', '']) assert.equal(await ler(nome), null)
})
caso('seguranca', 'não sai com ..', naoEntrega('../fora/segredo.txt', '2026/../../fora/segredo.txt'))
caso('seguranca', 'não aceita caminho absoluto', async () => naoEntrega(resolve(apoio, 'fora/segredo.txt'))())
caso('seguranca', 'não entrega pasta vizinha de nome parecido', naoEntrega('../anexos-velhos/x.txt'))
caso('seguranca', 'não segue atalho para fora', naoEntrega('atalho/segredo.txt'))
await rodar()
