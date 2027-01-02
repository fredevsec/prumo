import type { Carro } from './regras'

/** O que a tela precisa do servidor. O teste entrega outra versão disto. Com fetch, repasse o `sinal`. */
export type Api = {
  listar(sinal: AbortSignal): Promise<Carro[]>
  priorizar(id: string, prior: boolean, sinal: AbortSignal): Promise<Carro>
}

/** Toda espera tem fim. Gravação presa também segura a volta atrás das outras. */
export const prazo = () => AbortSignal.timeout(10_000)

/** Erro com texto que pode ir para a tela. Qualquer outro erro vira aviso neutro. */
export class Recusa extends Error {}

const texto = (v: unknown): v is string => typeof v === 'string' && v !== '' && v.length <= 200
const inteiro = (v: unknown, min: number, max: number): v is number => Number.isSafeInteger(v) && Number(v) >= min && Number(v) <= max

/** O tipo do TypeScript some em execução. Por isso a resposta é conferida aqui, na entrada. */
export function lerCarro(v: unknown): Carro {
  const c = (typeof v === 'object' && v !== null ? v : {}) as Record<string, unknown>
  const { id, defeito, setor, peca, servico, previsto, prior } = c
  if (!texto(id) || !texto(defeito) || !texto(setor) || !texto(peca) ||
      !inteiro(servico, 1, 1440) || !inteiro(previsto, -1440, 2880) || typeof prior !== 'boolean') {
    throw new Error('Resposta fora do formato')
  }
  return { id, defeito, setor, peca, servico, previsto, prior }
}

export function lerCarros(v: unknown): Carro[] {
  if (!Array.isArray(v)) throw new Error('Resposta fora do formato')
  const carros = v.map(lerCarro)
  if (new Set(carros.map((c) => c.id)).size !== carros.length) throw new Error('Carro repetido na resposta')
  return carros
}
