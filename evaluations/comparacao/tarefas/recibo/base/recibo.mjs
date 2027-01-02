const reais = (c) => (c / 100).toFixed(2).replace('.', ',')

export function recibo(itens, cupom = 0) {
  const linhas = itens.map((i) => `${i.quantidade}x ${i.nome} R$ ${reais(i.centavos * i.quantidade)}`)
  let total = 0
  for (const i of itens) {
    const valor = i.centavos * i.quantidade
    total += valor - Math.round((valor * cupom) / 100)
  }
  return [...linhas, `Total R$ ${reais(total)}`].join('\n')
}
