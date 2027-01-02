import { useRef } from 'react'
import { BotaoPrioridade, type AoTrocar } from './BotaoPrioridade'
import { duracao, equipesLivres, filtrar, hora, plural, podePriorizar, previsao, saidaPerdida, type Carro, type Ordem, type Saldo } from './regras'
import { lerOrdem, useFiltro } from './useFiltro'

const ORDENS: Record<Ordem, string> = {
  urgencia: 'Mais urgentes primeiro',
  id: 'Carro',
  servico: 'Serviço mais curto',
  previsao: 'Fica pronto antes',
}

export function Carros({ carros, saldos, aoTrocar }: { carros: Carro[]; saldos: Saldo[]; aoTrocar: AoTrocar }) {
  // Calculado a cada desenho. Guardar em estado criaria duas verdades.
  const setores = [...new Set(carros.map((c) => c.setor))].sort((a, b) => a.localeCompare(b, 'pt-BR'))
  const [filtro, mudar] = useFiltro(setores)
  const campoBusca = useRef<HTMLInputElement>(null)

  if (carros.length === 0) {
    return (
      <div id="aviso">
        <h3 className="prefixo">Nenhum carro na oficina</h3>
        <p>Quando a oficina receber um carro, ele aparece aqui com o defeito e a previsão.</p>
      </div>
    )
  }

  const lista = filtrar(carros, filtro, saldos)
  const semEquipe = equipesLivres(carros) <= 0

  function limpar() {
    mudar({ busca: '', setor: '', soDecisao: false })
    campoBusca.current?.focus()
  }

  return (
    <>
      <form className="filtros" role="search" aria-label="Filtrar carros parados" onSubmit={(e) => e.preventDefault()}>
        <label>Carro ou defeito
          <input ref={campoBusca} type="search" autoComplete="off" maxLength={40} value={filtro.busca} onChange={(e) => mudar({ busca: e.target.value })} />
        </label>
        <label>Setor
          <select value={filtro.setor} onChange={(e) => mudar({ setor: e.target.value })}>
            <option value="">Todos</option>
            {setores.map((s) => <option key={s}>{s}</option>)}
          </select>
        </label>
        <label>Ordem
          <select value={filtro.ordem} onChange={(e) => mudar({ ordem: lerOrdem(e.target.value) })}>
            {Object.entries(ORDENS).map(([valor, nome]) => <option key={valor} value={valor}>{nome}</option>)}
          </select>
        </label>
        <label className="caixa">
          <input type="checkbox" checked={filtro.soDecisao} onChange={(e) => mudar({ soDecisao: e.target.checked })} /> Só os que pedem decisão
        </label>
        <p id="conta" role="status">{lista.length} de {plural(carros.length, 'carro', 'carros')}</p>
      </form>

      {lista.length === 0 ? (
        <div id="aviso">
          <h3 className="prefixo">Nenhum carro com esses filtros</h3>
          <p>Mude a busca ou veja todos os carros parados.</p>
          <button type="button" onClick={limpar}>Limpar filtros</button>
        </div>
      ) : (
        <div id="lista">
          <table className="carros" role="table">
            <caption className="oculto">Carros parados na oficina</caption>
            <thead role="rowgroup">
              <tr role="row">
                <th scope="col" role="columnheader">Carro</th>
                <th scope="col" role="columnheader">Defeito</th>
                <th scope="col" role="columnheader">Setor</th>
                <th scope="col" role="columnheader">Peça</th>
                <th scope="col" role="columnheader" className="n">Serviço</th>
                <th scope="col" role="columnheader" className="n">Fica pronto</th>
                <th scope="col" role="columnheader"><span className="oculto">Ação</span></th>
              </tr>
            </thead>
            <tbody role="rowgroup">
              {lista.map((c) => {
                const perdida = saidaPerdida(c, saldos)
                return (
                  <tr key={c.id} role="row">
                    <th scope="row" role="rowheader" className="prefixo">{c.id}</th>
                    <td role="cell">{c.defeito}</td>
                    <td role="cell" data-r="Setor:">{c.setor}</td>
                    <td role="cell" data-r="Peça:">{c.peca}</td>
                    <td role="cell" data-r="Serviço:" className="n">{duracao(c.servico)}</td>
                    <td role="cell" data-r="Pronto:" className="n">
                      <span className={perdida && 'falta'}>{hora(previsao(c))}{perdida && `, perde a das ${hora(perdida.minuto)}`}</span>
                    </td>
                    <td role="cell">
                      {(c.prior || podePriorizar(c, saldos)) && <BotaoPrioridade carro={c} semEquipe={semEquipe} aoTrocar={aoTrocar} />}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}
