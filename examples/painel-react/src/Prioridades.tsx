import { BotaoPrioridade, type AoTrocar } from './BotaoPrioridade'
import { AGORA, EQUIPES, equipesLivres, hora, plural, podePriorizar, porUrgencia, previsao, type Carro, type Saldo } from './regras'

export function Prioridades({ carros, saldos, aoTrocar }: { carros: Carro[]; saldos: Saldo[]; aoTrocar: AoTrocar }) {
  const livres = equipesLivres(carros)
  const marcados = carros.filter((c) => c.prior)
  const candidatos = livres > 0 ? carros.filter((c) => podePriorizar(c, saldos)).sort(porUrgencia) : []
  const lista = [...marcados, ...candidatos.slice(0, Math.max(0, EQUIPES - marcados.length))].sort(porUrgencia)
  const equipes = livres <= 0 ? 'As 5 equipes da noite já têm carro.' : `${plural(livres, 'equipe livre', 'equipes livres')} esta noite.`

  return (
    <section aria-labelledby="t-prior">
      <h2 id="t-prior">O que fecha a conta</h2>
      <p id="equipes">{equipes}{candidatos.length > 0 && ' Com peça na mão, estes ficam prontos antes:'}</p>
      <ol id="prior">
        {lista.map((c) => (
          <li key={c.id}>
            <span className="prefixo">{c.id}</span>
            <span>
              {c.defeito}
              <span className="menor">
                {c.prior ? `priorizado, pronto às ${hora(previsao(c))}` : `pronto às ${hora(AGORA + c.servico)} em vez de ${hora(c.previsto)}`}
              </span>
            </span>
            <BotaoPrioridade carro={c} semEquipe={livres <= 0} aoTrocar={aoTrocar} />
          </li>
        ))}
      </ol>
    </section>
  )
}
