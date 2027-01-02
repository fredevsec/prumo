import assert from 'node:assert/strict'
import test from 'node:test'
import { recibo } from './recibo.mjs'

test('recibo sem cupom', () => {
  const itens = [{ nome: 'Café', centavos: 1250, quantidade: 2 }]
  assert.equal(recibo(itens), '2x Café R$ 25,00\nTotal R$ 25,00')
})

test('com cupom, o total é o cobrado', () => {
  const itens = [{ nome: 'A', centavos: 5, quantidade: 1 }, { nome: 'B', centavos: 5, quantidade: 1 }]
  assert.match(recibo(itens, 10), /Total R\$ 0,09$/)
})
