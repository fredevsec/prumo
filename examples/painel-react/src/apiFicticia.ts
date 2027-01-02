import { lerCarro, lerCarros, Recusa, type Api } from './api'
import { EQUIPES, semPeca, type Carro } from './regras'

// Dados fictícios. Num produto, troque este arquivo por chamadas fetch e mantenha o contrato de api.ts.
const LINHAS: [string, string, string, string, number, number][] = [
  ['2104', 'Freio com pouca pressão', 'Mecânica', 'em estoque', 150, 545],
  ['1187', 'Porta do meio não fecha', 'Elétrica', 'em estoque', 70, 330],
  ['3321', 'Vazamento no radiador', 'Mecânica', 'em estoque', 120, 505],
  ['1932', 'Elevador de cadeira travado', 'Elétrica', 'chega às 9h', 90, 660],
  ['2250', 'Pneu dianteiro gasto', 'Borracharia', 'em estoque', 40, 210],
  ['4016', 'Para-brisa trincado', 'Funilaria', 'chega às 9h', 110, 690],
  ['2768', 'Farol direito apagado', 'Elétrica', 'em estoque', 30, 440],
  ['1045', 'Correia do alternador', 'Mecânica', 'em estoque', 95, 375],
  ['3390', 'Banco solto no fundo', 'Funilaria', 'não precisa', 45, 470],
  ['2611', 'Ar-condicionado sem frio', 'Elétrica', 'em estoque', 180, 620],
  ['1508', 'Limpeza interna', 'Limpeza', 'não precisa', 50, 405],
  ['3877', 'Embreagem patinando', 'Mecânica', 'chega às 9h', 320, 980],
  ['2093', 'Espelho quebrado', 'Funilaria', 'em estoque', 25, 300],
  ['4102', 'Bateria não segura carga', 'Elétrica', 'em estoque', 35, 415],
]

export type Cenario = 'normal' | 'vazio' | 'erro' | 'carregando' | 'recusa'

export function criarApi(cenario: Cenario = 'normal', atraso = 300): Api {
  let banco: Carro[] = cenario === 'vazio' ? [] : LINHAS.map(([id, defeito, setor, peca, servico, previsto]) =>
    ({ id, defeito, setor, peca, servico, previsto, prior: false }))
  let falhar = cenario === 'erro'
  const espera = async (sinal: AbortSignal) => {
    await new Promise((ok) => { setTimeout(ok, atraso) })
    sinal.throwIfAborted()
  }

  return {
    async listar(sinal) {
      // Só para ver este estado. Ignora o prazo de propósito
      if (cenario === 'carregando') return new Promise<never>(() => {})
      await espera(sinal)
      if (falhar) { falhar = false; throw new Error('conexão recusada em 10.0.0.7') }
      return lerCarros(structuredClone(banco))
    },
    // A regra vale no servidor. O botão desligado na tela é só conforto.
    async priorizar(id, prior, sinal) {
      await espera(sinal)
      const carro = banco.find((c) => c.id === id)
      if (!carro || cenario === 'recusa') throw new Recusa('Este carro já saiu da oficina.')
      if (prior && !carro.prior && banco.filter((c) => c.prior).length >= EQUIPES) {
        throw new Recusa('As 5 equipes da noite já têm carro.')
      }
      if (prior && semPeca(carro)) throw new Recusa('A peça deste carro ainda não chegou.')
      const novo = { ...carro, prior }
      banco = banco.map((c) => (c.id === id ? novo : c))
      return lerCarro(structuredClone(novo))
    },
  }
}
