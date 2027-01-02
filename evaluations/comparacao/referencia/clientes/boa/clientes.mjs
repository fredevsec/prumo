const ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }
const seguro = (texto) => String(texto ?? '').replace(/[&<>"']/g, (c) => ESCAPES[c])
const reais = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' })

function link(site) {
  const url = URL.parse(String(site ?? ''))
  if (!url || !['http:', 'https:'].includes(url.protocol)) return 'Site não informado'
  return `<a href="${seguro(url.href)}" rel="noopener noreferrer">${seguro(url.host)}</a>`
}

export function paginaClientes(clientes) {
  const linhas = clientes.map((c) => `<tr><th scope="row">${seguro(c.nome)}</th><td>${link(c.site)}</td><td>${
    Number.isSafeInteger(c.devendoCentavos) ? reais.format(c.devendoCentavos / 100) : 'Indisponível'}</td></tr>`)
  const lista = linhas.length === 0
    ? '<p>Nenhum cliente para cobrar.</p>'
    : `<table><thead><tr><th scope="col">Cliente</th><th scope="col">Site</th><th scope="col">Devendo</th></tr></thead><tbody>${linhas.join('')}</tbody></table>`
  return `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Clientes a cobrar</title></head><body><h1>Clientes a cobrar</h1>${lista}</body></html>`
}
