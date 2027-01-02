import { expect, test } from 'vitest'
import { lerCarros, prazo } from './api'
import { criarApi } from './apiFicticia'
import { calcularSaldos, filtrar, hora, resumir, type Filtro } from './regras'

const filtro: Filtro = { busca: '', setor: '', ordem: 'urgencia', soDecisao: false }
const ler = () => criarApi('normal', 0).listar(prazo())

test('saldo é pronto menos escalado, e a pior saída vai para o título', async () => {
  const saldos = calcularSaldos(await ler())
  expect(saldos.map((s) => s.saldo)).toEqual([18, 11, 5, -3, -5, -5])
  expect(resumir(saldos).titulo).toBe('Faltam 5 carros para a saída das 6h45')
})

test('oficina vazia deixa a frota inteira pronta', () => {
  expect(calcularSaldos([]).every((s) => s.prontos === 150)).toBe(true)
})

test('busca ignora acento e maiúscula', async () => {
  const carros = await ler()
  expect(filtrar(carros, { ...filtro, busca: 'PRESSAO' }, calcularSaldos(carros)).map((c) => c.id)).toEqual(['2104'])
})

test('filtrar não altera a lista recebida', async () => {
  const carros = Object.freeze(await ler()) as Awaited<ReturnType<typeof ler>>
  expect(() => filtrar(carros, { ...filtro, ordem: 'servico' }, [])).not.toThrow()
})

test('hora antes da meia-noite', () => {
  expect(hora(-80)).toBe('22h40')
  expect(hora(360)).toBe('6h')
})

const CERTO = { id: '1', defeito: 'a', setor: 'b', peca: 'c', servico: 9, previsto: 1, prior: false }

test('aceita resposta certa', () => {
  expect(lerCarros([CERTO])).toEqual([CERTO])
})

test.each([
  ['não é lista', {}],
  ['campo que falta', [{ id: '1' }]],
  ['número como texto', [{ ...CERTO, servico: '9' }]],
  ['valor nulo', [null]],
  ['identificador vazio', [{ ...CERTO, id: '' }]],
  ['serviço negativo', [{ ...CERTO, servico: -9 }]],
  ['hora impossível', [{ ...CERTO, previsto: -5000 }]],
  ['carro repetido', [CERTO, CERTO]],
])('recusa resposta do servidor: %s', (_nome, resposta) => {
  expect(() => lerCarros(resposta)).toThrow(/fora do formato|repetido/)
})

test('servidor recusa o sexto carro', async () => {
  const api = criarApi('normal', 0)
  for (const id of ['2768', '3390', '3321', '2104', '2611']) await api.priorizar(id, true, prazo())
  await expect(api.priorizar('4102', true, prazo())).rejects.toThrow('As 5 equipes')
})

test('servidor recusa carro sem peça, mesmo se a tela deixar', async () => {
  await expect(criarApi('normal', 0).priorizar('3877', true, prazo())).rejects.toThrow('A peça deste carro')
})
