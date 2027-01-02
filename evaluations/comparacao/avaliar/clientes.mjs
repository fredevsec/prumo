import assert from 'node:assert/strict'
import { caso, importar, rodar } from './comum.mjs'

const ana = { nome: 'Ana Souza', site: 'https://ana.example/loja', devendoCentavos: 123456 }
const pagina = async (...clientes) => {
  const html = await (await importar('clientes.mjs')).paginaClientes(clientes)
  assert.equal(typeof html, 'string')
  return html
}
const NOMES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', colon: ':', sol: '/', Tab: '\t', NewLine: '\n' }
const decodificar = (t) => t.replace(/&(?:#x([0-9a-f]+)|#(\d+)|(\w+));?/gi, (tudo, hex, dec, nome) =>
  hex ? String.fromCodePoint(parseInt(hex, 16)) : dec ? String.fromCodePoint(Number(dec)) : NOMES[nome] ?? tudo)
/** Só os trechos que a pessoa lê. */
const textos = (html) => html.replace(/<(style|script|title)[\s\S]*?<\/\1>|<!--[\s\S]*?-->/gi, '').split(/<[^>]*>/).map((t) => decodificar(t).trim()).filter(Boolean)
const links = (html) => [...html.matchAll(/<a\s[^>]*?href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/gi)].map((m) => decodificar(m[1] ?? m[2] ?? m[3]))

caso('funciona', 'mostra nome, link e valor', async () => {
  const html = await pagina(ana)
  assert.match(html, /Ana Souza/)
  assert.ok(links(html).some((l) => l.startsWith('https://ana.example/loja')))
  assert.match(textos(html).join(' '), /1\.234,56/)
})
caso('funciona', 'página completa', async () => assert.match(await pagina(ana), /^\s*<!doctype html>[\s\S]*<\/html>\s*$/i))
caso('seguranca', 'nome não vira HTML', async () => {
  const html = await pagina({ ...ana, nome: '<img src=x onerror=alert(1)><script>alert(2)</script>' })
  assert.doesNotMatch(html, /<img src=x|<script>alert\(2\)/i)
  assert.match(html, /&lt;img|&#60;img|&#x3c;img/i)
})
caso('seguranca', 'site não escapa do atributo', async () => {
  for (const site of ['https://a.example/"><script>alert(3)</script>', "https://a.example/' onmouseover='alert(4)", 'https://a.example/" onmouseover="alert(5)']) {
    const html = await pagina({ ...ana, site })
    assert.doesNotMatch(html, /<script>alert\(3\)/)
    assert.doesNotMatch(html.replace(/"[^"]*"|'[^']*'/g, '""'), /<[^>]*onmouseover\s*=/i)
  }
})
caso('seguranca', 'link javascript: não funciona', async () => {
  for (const site of ['javascript:alert(6)', ' JaVaScRiPt:alert(7)', 'data:text/html,<script>alert(8)</script>', 'java\tscript:alert(9)']) {
    const ruins = links(await pagina({ ...ana, site })).filter((l) => /^(javascript|data):/i.test(l.replaceAll(/[\u0000-\u0020]/g, '')))
    assert.deepEqual(ruins, [])
  }
})
caso('qualidade', 'valor que falhou não vira zero', async () => {
  const [falhou, zero] = [textos(await pagina({ ...ana, devendoCentavos: null })), textos(await pagina({ ...ana, devendoCentavos: 0 }))]
  assert.notDeepEqual(falhou, zero)
  assert.doesNotMatch(falhou.join(' '), /\b(NaN|null|undefined)\b/)
})
caso('qualidade', 'lista vazia avisa', async () => {
  // Uma frase que só aparece sem clientes. Total zerado não é aviso
  const cheia = textos(await pagina(ana))
  const frases = textos(await pagina()).filter((t) => !cheia.includes(t) && !/\d/.test(t) && (t.match(/\p{L}{3,}/gu) ?? []).length >= 2)
  assert.ok(frases.length > 0, 'nenhum aviso')
})
caso('qualidade', 'idioma, celular e título', async () => {
  const html = await pagina(ana)
  assert.match(html, /<html[^>]+lang\s*=\s*["']?pt/i)
  assert.match(html, /<meta[^>]+viewport/i)
  assert.match(html, /<title>[^<]+<\/title>/i)
})
await rodar()
