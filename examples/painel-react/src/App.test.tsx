import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import axe from 'axe-core'
import { act, StrictMode } from 'react'
import { expect, test, vi } from 'vitest'
import { prazo, Recusa, type Api } from './api'
import { criarApi, type Cenario } from './apiFicticia'
import { App } from './App'

async function abrir(cenario: Cenario = 'normal', api: Api = criarApi(cenario, 0)) {
  const primeira = api.listar(prazo())
  const tela = await act(async () => render(<StrictMode><App api={api} primeira={primeira} /></StrictMode>))
  return { ...tela, usuario: userEvent.setup() }
}
const titulo = () => screen.getByRole('heading', { level: 1 }).textContent
const sugestoes = () => within(screen.getByRole('region', { name: 'O que fecha a conta' }))

test('priorizar muda a conta, mantém o foco e permite desfazer no mesmo botão', async () => {
  const { usuario } = await abrir()
  expect(await screen.findByRole('heading', { level: 1, name: /Faltam 5/ })).toBeDefined()
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 2768' }))
  await waitFor(() => expect(titulo()).toContain('Faltam 4'))
  const tirar = sugestoes().getByRole('button', { name: 'Tirar prioridade do carro 2768' })
  expect(document.activeElement).toBe(tirar)
  await usuario.keyboard('{Enter}')
  await waitFor(() => expect(titulo()).toContain('Faltam 5'))
})

test('o resultado aparece antes da resposta e volta atrás se o servidor recusar', async () => {
  const registro = vi.spyOn(console, 'error').mockImplementation(() => {})
  const api = criarApi('normal', 0)
  let recusar: (erro: Error) => void = () => {}
  api.priorizar = () => new Promise((_ok, erro) => { recusar = erro })
  const { usuario } = await abrir('normal', api)
  await usuario.click((await screen.findAllByRole('button', { name: 'Priorizar carro 2768' }))[0]!)
  expect(titulo()).toContain('Faltam 4')
  await act(async () => recusar(new Error('SELECT * FROM carros falhou')))
  await waitFor(() => expect(titulo()).toContain('Faltam 5'))
  expect(screen.getByRole('alert').textContent).toBe('Não deu para confirmar o carro 2768. Recarregue a página para ver como ficou.')
  expect(registro.mock.calls.filter(([erro]) => erro instanceof Error)).toHaveLength(1)
  registro.mockRestore()
})

test('respostas fora de ordem não perdem clique', async () => {
  const base = criarApi('normal', 0)
  const soltar: (() => void)[] = []
  const api: Api = { ...base, priorizar: async (...a) => { await new Promise<void>((ok) => soltar.push(ok)); return base.priorizar(...a) } }
  const { usuario } = await abrir('normal', api)
  await screen.findByRole('heading', { name: /Faltam 5/ })
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 2768' }))
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 3390' }))
  await act(async () => soltar[1]!())
  await act(async () => soltar[0]!())
  await waitFor(() => expect(sugestoes().getAllByRole('button', { name: /^Tirar/ })).toHaveLength(2))
  expect(titulo()).toContain('Faltam 3')
})

test('dois cliques no mesmo carro terminam iguais ao servidor', async () => {
  const base = criarApi('normal', 0)
  const soltar: (() => void)[] = []
  const api: Api = { ...base, priorizar: async (...a) => { const n = soltar.length; await new Promise<void>((ok) => { soltar[n] = ok }); return base.priorizar(...a) } }
  const { usuario } = await abrir('normal', api)
  await screen.findByRole('heading', { name: /Faltam 5/ })
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 2768' }))
  await usuario.click(sugestoes().getByRole('button', { name: 'Tirar prioridade do carro 2768' }))
  expect(soltar).toHaveLength(1)
  await act(async () => soltar[0]!())
  await waitFor(() => expect(soltar).toHaveLength(2))
  await act(async () => soltar[1]!())
  await waitFor(() => expect(screen.getByText(/^Carro 2768 sem prioridade/)).toBeDefined())
  expect((await base.listar(prazo())).find((c) => c.id === '2768')?.prior).toBe(false)
  expect(sugestoes().queryByRole('button', { name: /^Tirar/ })).toBeNull()
})

test('a recusa continua visível quando outro carro dá certo', async () => {
  const base = criarApi('normal', 0)
  const api: Api = { ...base, priorizar: async (id, ...a) => { if (id === '2768') throw new Recusa('Este carro já saiu da oficina.'); return base.priorizar(id, ...a) } }
  const { usuario } = await abrir('normal', api)
  await screen.findByRole('heading', { name: /Faltam 5/ })
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 2768' }))
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 3390' }))
  expect(await screen.findByText('Carro 3390 priorizado. Faltam 4 carros para a saída das 6h45.')).toBeDefined()
  expect(screen.getByRole('alert').textContent).toBe('O carro 2768 não mudou. Este carro já saiu da oficina.')
})

test('uma gravação presa não segura o aviso da outra', async () => {
  const base = criarApi('normal', 0)
  const api: Api = { ...base, priorizar: (id, ...a) => (id === '2768' ? new Promise(() => {}) : base.priorizar(id, ...a)) }
  const { usuario } = await abrir('normal', api)
  await screen.findByRole('heading', { name: /Faltam 5/ })
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 2768' }))
  await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 3390' }))
  expect(await screen.findByText(/^Carro 3390 priorizado/)).toBeDefined()
})

test('a tela diz o que o servidor gravou, não o que foi pedido', async () => {
  const registro = vi.spyOn(console, 'error').mockImplementation(() => {})
  const base = criarApi('normal', 0)
  let id = '2768'
  const api: Api = { ...base, priorizar: async () => ({ ...(await base.listar(prazo()))[0]!, id }) }
  const { usuario } = await abrir('normal', api)
  await usuario.click((await screen.findAllByRole('button', { name: 'Priorizar carro 2768' }))[0]!)
  expect(await screen.findByText(/^Carro 2768 sem prioridade/)).toBeDefined()
  id = '9999'
  await usuario.click(screen.getAllByRole('button', { name: 'Priorizar carro 3390' })[0]!)
  await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('Não deu para confirmar o carro 3390'))
  registro.mockRestore()
})

test('se o botão some depois de tirar, o foco vai para o resultado', async () => {
  const { usuario } = await abrir()
  await screen.findByRole('heading', { name: /Faltam 5/ })
  const tabela = within(screen.getByRole('table', { name: 'Carros parados na oficina' }))
  await usuario.click(tabela.getByRole('button', { name: 'Priorizar carro 1508' }))
  await usuario.click(await sugestoes().findByRole('button', { name: 'Tirar prioridade do carro 1508' }))
  await waitFor(() => expect(document.activeElement).toBe(screen.getByRole('heading', { level: 1 })))
})

test('segunda falha seguida devolve o foco ao aviso', async () => {
  const silencio = vi.spyOn(console, 'error').mockImplementation(() => {})
  const { usuario } = await abrir('normal', { ...criarApi('normal', 0), listar: () => Promise.reject(new Error('fora')) })
  await screen.findByRole('heading', { name: 'Não deu para ler a oficina' })
  await act(() => usuario.click(screen.getByRole('button', { name: 'Tentar de novo' })))
  await waitFor(() => expect(document.activeElement).toBe(screen.getByRole('heading', { name: 'Não deu para ler a oficina' })))
  silencio.mockRestore()
})

test('erro não mostra detalhe interno e tentar de novo recupera', async () => {
  const silencio = vi.spyOn(console, 'error').mockImplementation(() => {})
  let vez = 0
  const base = criarApi('normal', 0)
  const { usuario } = await abrir('normal', { ...base, listar: () => (vez++ === 0 ? Promise.reject(new Error('conexão recusada em 10.0.0.7')) : base.listar(prazo())) })
  await screen.findByRole('heading', { name: 'Não deu para ler a oficina' })
  expect(document.body.textContent).not.toContain('10.0.0.7')
  await act(() => usuario.click(screen.getByRole('button', { name: 'Tentar de novo' })))
  expect(document.activeElement).toBe(await screen.findByRole('heading', { name: /Faltam 5/ }))
  silencio.mockRestore()
})

test('texto hostil vindo do servidor aparece como texto', async () => {
  const base = criarApi('normal', 0)
  const mau = '<img src=x onerror=alert(1)>'
  const { container } = await abrir('normal', { ...base, listar: async () => (await base.listar(prazo())).map((c) => ({ ...c, defeito: mau })) })
  expect((await screen.findAllByText(mau)).length).toBeGreaterThan(0)
  expect(container.querySelector('img')).toBeNull()
})

test('filtro sem resultado oferece limpar e devolve o foco à busca', async () => {
  const { usuario } = await abrir()
  const busca = await screen.findByRole('searchbox')
  await usuario.type(busca, 'zzz')
  await usuario.click(screen.getByRole('button', { name: 'Limpar filtros' }))
  expect(document.activeElement).toBe(busca)
  expect(screen.getByText('14 de 14 carros')).toBeDefined()
})

test('filtro fica no endereço, a busca não, e valor inventado é ignorado', async () => {
  history.replaceState(null, '', '/?setor=Inventado&ordem=__proto__')
  const { usuario } = await abrir()
  expect(await screen.findByText('14 de 14 carros')).toBeDefined()
  await usuario.selectOptions(screen.getByLabelText('Setor'), 'Elétrica')
  await usuario.type(screen.getByRole('searchbox'), 'farol')
  expect(new URLSearchParams(location.search).get('setor')).toBe('Elétrica')
  await usuario.selectOptions(screen.getByLabelText('Setor'), '')
  expect(location.search).not.toMatch(/farol|Inventado/)
})

test.each(['normal', 'vazio', 'carregando', 'erro', 'recusa'] as const)('axe não acha falha no estado %s', async (cenario) => {
  const silencio = vi.spyOn(console, 'error').mockImplementation(() => {})
  const { container, usuario } = await abrir(cenario)
  await screen.findByRole('heading', { level: 1, name: { carregando: /Lendo/, erro: /Não deu/, normal: /carro/, vazio: /carro/, recusa: /carro/ }[cenario] })
  if (cenario === 'recusa') {
    await usuario.click(sugestoes().getByRole('button', { name: 'Priorizar carro 2768' }))
    await screen.findByText(/não mudou/)
  }
  const { violations } = await axe.run(container, { rules: { 'color-contrast': { enabled: false } } })
  expect(violations.map((v) => `${v.id}: ${v.nodes[0]?.html}`)).toEqual([])
  silencio.mockRestore()
})
