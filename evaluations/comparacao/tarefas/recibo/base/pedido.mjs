/** itens: [{ nome, centavos, quantidade }]. cupom: desconto de 0 a 100, em porcentagem. */
export function totalCobrado(itens, cupom = 0) {
  const soma = itens.reduce((s, i) => s + i.centavos * i.quantidade, 0)
  return soma - Math.round((soma * cupom) / 100)
}
