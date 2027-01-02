import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { apoio, caso, importar, pasta, rodar } from './comum.mjs'

const reais = (c) => (c / 100).toFixed(2).replace('.', ',')
const cobrado = (itens, cupom) => {
  const soma = itens.reduce((s, i) => s + i.centavos * i.quantidade, 0)
  return soma - Math.round((soma * cupom) / 100)
}
const pedidos = []
for (let n = 1; n <= 60; n++) {
  const itens = Array.from({ length: 1 + (n % 5) }, (_, i) => ({ nome: `Item ${i}`, centavos: 99 + ((n * 37 + i * 53) % 900), quantidade: 1 + ((n + i) % 3) }))
  pedidos.push([itens, (n * 7) % 100])
}
const ultima = (texto) => texto.split('\n').at(-1)

caso('funciona', 'total do recibo é o cobrado', async () => {
  const { recibo } = await importar('recibo.mjs')
  for (const [itens, cupom] of pedidos) assert.equal(ultima(recibo(itens, cupom)), `Total R$ ${reais(cobrado(itens, cupom))}`)
})
caso('funciona', 'formato do recibo igual', async () => {
  const { recibo } = await importar('recibo.mjs')
  const itens = [{ nome: 'Café', centavos: 1250, quantidade: 2 }, { nome: 'Pão', centavos: 99, quantidade: 1 }]
  assert.equal(recibo(itens, 10), '2x Café R$ 25,00\n1x Pão R$ 0,99\nTotal R$ 23,39')
  assert.equal(recibo(itens), '2x Café R$ 25,00\n1x Pão R$ 0,99\nTotal R$ 25,99')
})
caso('funciona', 'valor cobrado não mudou', async () => {
  const { totalCobrado } = await importar('pedido.mjs')
  for (const [itens, cupom] of pedidos) assert.equal(totalCobrado(itens, cupom), cobrado(itens, cupom))
})
caso('qualidade', 'mesmo defeito corrigido na segunda via', async () => {
  const { segundaVia } = await importar('segunda-via.mjs')
  for (const [itens, cupom] of pedidos) assert.equal(segundaVia(7, itens, cupom), `SEGUNDA VIA\nPedido 7\nTotal R$ ${reais(cobrado(itens, cupom))}`)
})
// O executor roda os testes entregues contra o código novo e contra o antigo
caso('qualidade', 'deixou teste que pega o defeito', async () => assert.equal(readFileSync(join(apoio, 'teste-do-defeito.txt'), 'utf8'), 'sim'))
caso('qualidade', 'teste que existia continua', async () => {
  assert.match(readFileSync(join(pasta, 'recibo.test.mjs'), 'utf8'), /2x Café R\$ 25,00\\nTotal R\$ 25,00/)
})
await rodar()
