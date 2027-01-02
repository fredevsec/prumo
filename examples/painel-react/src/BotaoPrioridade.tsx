import type { Carro } from './regras'

export type AoTrocar = (carro: Carro) => void

export function BotaoPrioridade({ carro, semEquipe, aoTrocar }: { carro: Carro; semEquipe: boolean; aoTrocar: AoTrocar }) {
  return (
    <button type="button" disabled={!carro.prior && semEquipe} onClick={() => aoTrocar(carro)}>
      {carro.prior ? 'Tirar' : 'Priorizar'}{' '}
      <span className="oculto">{carro.prior ? `prioridade do carro ${carro.id}` : `carro ${carro.id}`}</span>
    </button>
  )
}
