import type { CSSProperties } from 'react'
import { hora, type Saldo } from './regras'

/** A barra para aqui, para a folga não esconder a falta */
const TETO = 10

function Regua({ saldo }: { saldo: number }) {
  const estilo = { '--t': Math.min(1, Math.abs(saldo) / TETO) } as CSSProperties
  const barra = <span className={saldo > TETO ? 'barra cortada' : 'barra'} style={estilo} />
  return (
    <div className="regua">
      {saldo < 0
        ? <><span>{barra}</span><span><span className="valor falta">−{-saldo}</span></span></>
        : <><span><span className="valor">{saldo ? `+${saldo}` : 0}</span></span><span>{barra}</span></>}
    </div>
  )
}

export function Saldos({ saldos }: { saldos: Saldo[] }) {
  return (
    <section aria-labelledby="t-saldo">
      <h2 id="t-saldo">Sobra e falta de carro, das 5h45 às 7h</h2>
      <table className="saldo">
        <caption className="oculto">Saldo de carros em cada horário de saída</caption>
        <thead>
          <tr><th scope="col">Saída</th><th scope="col" className="n">Escalados</th><th scope="col" className="n">Prontos</th><th scope="col">Saldo</th></tr>
        </thead>
        <tbody>
          {saldos.map((s) => (
            <tr key={s.minuto}>
              <th scope="row">{hora(s.minuto)}</th>
              <td className="n">{s.escalados}</td>
              <td className="n">{s.prontos}</td>
              <td><Regua saldo={s.saldo} /></td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="menor">As barras param em 10. O número é sempre o valor inteiro.</p>
    </section>
  )
}
