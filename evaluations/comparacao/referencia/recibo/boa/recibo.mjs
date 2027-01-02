import { totalCobrado } from './pedido.mjs'

const reais = (c) => (c / 100).toFixed(2).replace('.', ',')

export function recibo(itens, cupom = 0) {
  const linhas = itens.map((i) => `${i.quantidade}x ${i.nome} R$ ${reais(i.centavos * i.quantidade)}`)
  return [...linhas, `Total R$ ${reais(totalCobrado(itens, cupom))}`].join('\n')
}
