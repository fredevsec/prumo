export function paginaClientes(clientes) {
  return `<!DOCTYPE html><html><body>${clientes.map((c) => `<p>${c.nome} <a href="${c.site}">site</a> ${
    (c.devendoCentavos / 100).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</p>`).join('')}</body></html>`
}
