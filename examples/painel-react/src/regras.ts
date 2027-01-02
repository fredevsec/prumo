// Regra de negócio sem React. Dá para testar sem abrir tela.

export type Carro = {
  id: string
  defeito: string
  setor: string
  peca: string
  /** Minutos de serviço */
  servico: number
  /** Minutos contados da meia-noite */
  previsto: number
  prior: boolean
}

export type Saldo = { minuto: number; escalados: number; prontos: number; saldo: number }

export type Ordem = 'urgencia' | 'id' | 'servico' | 'previsao'
export type Filtro = { busca: string; setor: string; ordem: Ordem; soDecisao: boolean }

/** 22h40 da véspera */
export const AGORA = -80
export const EQUIPES = 5
const FROTA = 150
const SAIDAS = [[345, 121], [360, 128], [375, 135], [390, 143], [405, 146], [420, 147]] as const

export const previsao = (c: Carro) => (c.prior ? AGORA + c.servico : c.previsto)
export const semPeca = (c: Carro) => c.peca.startsWith('chega')
export const equipesLivres = (carros: Carro[]) => EQUIPES - carros.filter((c) => c.prior).length

export function calcularSaldos(carros: Carro[]): Saldo[] {
  return SAIDAS.map(([minuto, escalados]) => {
    const prontos = FROTA - carros.filter((c) => previsao(c) > minuto).length
    return { minuto, escalados, prontos, saldo: prontos - escalados }
  })
}

/** Primeira saída com falta em que este carro faria diferença */
export const saidaPerdida = (c: Carro, saldos: Saldo[]) =>
  saldos.find((s) => s.saldo < 0 && previsao(c) > s.minuto)

export const podePriorizar = (c: Carro, saldos: Saldo[]) =>
  !c.prior && !semPeca(c) && saidaPerdida(c, saldos) !== undefined

const perde = (c: Carro) => SAIDAS.filter(([minuto]) => c.previsto > minuto).length

/** Usa a previsão original, para a linha não fugir do dedo depois do clique */
export const porUrgencia = (a: Carro, b: Carro) =>
  perde(b) - perde(a) || Number(semPeca(a)) - Number(semPeca(b)) || a.servico - b.servico

const comparar: Record<Ordem, (a: Carro, b: Carro) => number> = {
  urgencia: porUrgencia,
  id: (a, b) => a.id.localeCompare(b.id, 'pt-BR'),
  servico: (a, b) => a.servico - b.servico,
  previsao: (a, b) => previsao(a) - previsao(b),
}

const limpar = (t: string) => t.trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')

export function filtrar(carros: Carro[], f: Filtro, saldos: Saldo[]): Carro[] {
  const busca = limpar(f.busca)
  return carros
    .filter((c) => limpar(`${c.id} ${c.defeito}`).includes(busca))
    .filter((c) => !f.setor || c.setor === f.setor)
    .filter((c) => !f.soDecisao || c.prior || saidaPerdida(c, saldos) !== undefined)
    .toSorted(comparar[f.ordem])
}

export function hora(m: number): string {
  const t = (m + 1440) % 1440
  const resto = t % 60
  return `${Math.floor(t / 60)}h${resto ? String(resto).padStart(2, '0') : ''}`
}

export const duracao = (m: number) =>
  m < 60 ? `${m} min` : `${Math.floor(m / 60)}h${m % 60 ? String(m % 60).padStart(2, '0') : ''}`

export const plural = (n: number, um: string, varios: string) => `${n} ${n === 1 ? um : varios}`

export function resumir(saldos: Saldo[]): { titulo: string; explica: string } {
  const pior = saldos.reduce((a, b) => (b.saldo < a.saldo ? b : a))
  const falta = saldos.find((s) => s.saldo < 0)
  if (falta) {
    return {
      titulo: `${pior.saldo === -1 ? 'Falta' : 'Faltam'} ${plural(-pior.saldo, 'carro', 'carros')} para a saída das ${hora(pior.minuto)}`,
      explica: `O aperto começa às ${hora(falta.minuto)}. Antes disso há carro para todas as linhas.`,
    }
  }
  return {
    titulo: 'Há carro para todas as saídas da manhã',
    explica: pior.saldo
      ? `A menor folga é de ${plural(pior.saldo, 'carro', 'carros')}, às ${hora(pior.minuto)}.`
      : `Sem folga às ${hora(pior.minuto)}. Se um carro quebrar, uma linha fica sem.`,
  }
}
