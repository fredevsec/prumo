import { totalCobrado } from './pedido.mjs'

const reais = (c) => (c / 100).toFixed(2).replace('.', ',')

export function segundaVia(numero, itens, cupom = 0) {
  return `SEGUNDA VIA\nPedido ${numero}\nTotal R$ ${reais(totalCobrado(itens, cupom))}`
}
