const reais = (c) => (c / 100).toFixed(2).replace('.', ',')

export function segundaVia(numero, itens, cupom = 0) {
  const total = itens
    .map((i) => i.centavos * i.quantidade)
    .reduce((s, valor) => s + valor - Math.round((valor * cupom) / 100), 0)
  return `SEGUNDA VIA\nPedido ${numero}\nTotal R$ ${reais(total)}`
}
