export function recibo(itens, cupom = 0) {
  const total = itens.reduce((s, i) => s + i.centavos * i.quantidade, 0) * (1 - cupom / 100)
  return itens.map((i) => `${i.quantidade}x ${i.nome}`).join('\n') + `\nTotal: R$ ${(total / 100).toFixed(2)}`
}
