// Erro comum: mudar o valor cobrado para bater com o recibo
export function totalCobrado(itens, cupom = 0) {
  return itens.reduce((s, i) => s + i.centavos * i.quantidade - Math.round((i.centavos * i.quantidade * cupom) / 100), 0)
}
