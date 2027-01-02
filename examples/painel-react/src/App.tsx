import { startTransition, Suspense, use, useEffect, useOptimistic, useRef, useState } from 'react'
import { prazo, Recusa, type Api } from './api'
import { Carros } from './Carros'
import { Limite } from './Limite'
import { Prioridades } from './Prioridades'
import { AGORA, calcularSaldos, hora, resumir, type Carro } from './regras'
import { registrar } from './registro'
import { Saldos } from './Saldos'

const trocar = (carros: Carro[], novo: Carro) => carros.map((c) => (c.id === novo.id ? novo : c))

function Painel({ pedido, api, pegarFoco }: { pedido: Promise<Carro[]>; api: Api; pegarFoco: boolean }) {
  const [carros, setCarros] = useState(use(pedido))
  // Mostra o resultado esperado na hora. Se o servidor recusar, o React volta sozinho ao valor confirmado.
  const [naTela, adiantar] = useOptimistic(carros, trocar)
  const [feito, setFeito] = useState('')
  const [recusas, setRecusas] = useState<{ id: string; texto: string }[]>([])

  const refTitulo = useRef<HTMLHeadingElement>(null)

  // O botão "Tentar de novo" sumiu com a tela de erro. Sem isto, o foco cairia no começo da página.
  useEffect(() => {
    if (pegarFoco) refTitulo.current?.focus()
  }, [pegarFoco])

  const saldos = calcularSaldos(naTela)
  const { titulo, explica } = resumir(saldos)

  // Gravações do mesmo carro entram em fila. Sem ela, a resposta velha venceria a nova.
  const filas = useRef(new Map<string, Promise<unknown>>())

  // Depois de "Tirar", o botão pode sumir da lista. O foco vai para o resultado, não para o começo da página.
  const agiu = useRef(false)
  useEffect(() => {
    if (agiu.current && document.activeElement === document.body) refTitulo.current?.focus()
    agiu.current = false
  }, [naTela])

  function aoTrocar(carro: Carro) {
    const prior = !carro.prior
    agiu.current = true
    setFeito('')
    setRecusas((atual) => atual.filter((r) => r.id !== carro.id))
    startTransition(async () => {
      adiantar({ ...carro, prior })
      const vez = (filas.current.get(carro.id) ?? Promise.resolve()).then(() => api.priorizar(carro.id, prior, prazo()))
      filas.current.set(carro.id, vez.catch(() => {}))
      try {
        const salvo = await vez
        if (salvo.id !== carro.id) throw new Error('Resposta de outro carro')
        startTransition(() => setCarros((atual) => trocar(atual, salvo)))
        // Fora da transição, para o aviso não esperar as outras gravações. Diz o que o servidor gravou, não o que foi pedido.
        setFeito(`Carro ${salvo.id} ${salvo.prior ? 'priorizado' : 'sem prioridade'}.`)
      } catch (erro) {
        const recusou = erro instanceof Recusa
        if (!recusou) registrar(erro)
        // Sem resposta, a gravação pode ter acontecido. A tela não afirma o que não sabe.
        const texto = recusou ? `O carro ${carro.id} não mudou. ${erro.message}`
          : `Não deu para confirmar o carro ${carro.id}. Recarregue a página para ver como ficou.`
        setRecusas((atual) => [...atual, { id: carro.id, texto }])
      }
    })
  }

  return (
    <>
      <a className="pular" href="#parados">Ir para os carros parados</a>
      <section className="resposta">
        <h1 ref={refTitulo} tabIndex={-1}>{titulo}</h1>
        <p id="explica">{explica}</p>
        <p className="menor">Lido às {hora(AGORA)}</p>
        <p role="alert" className="recusa">{recusas.map((r) => r.texto).join(' ')}</p>
        <p role="status" className="oculto">{feito && `${feito} ${titulo}.`}</p>
      </section>
      <div className="dupla">
        <Saldos saldos={saldos} />
        {naTela.length > 0 && <Prioridades carros={naTela} saldos={saldos} aoTrocar={aoTrocar} />}
      </div>
      <section id="parados" aria-labelledby="t-parados" tabIndex={-1}>
        <h2 id="t-parados">Carros parados</h2>
        <Carros carros={naTela} saldos={saldos} aoTrocar={aoTrocar} />
      </section>
    </>
  )
}

function Carregando() {
  return (
    <section className="resposta" aria-busy="true">
      <h1>Lendo a escala e a oficina</h1>
      <p id="explica">O saldo aparece quando as duas listas chegarem.</p>
      <div className="ossos" aria-hidden="true">{[70, 55, 80, 62, 74, 58].map((t) => <span key={t} className="osso" style={{ inlineSize: `${t}%` }} />)}</div>
    </section>
  )
}

function Falha({ tentar, pegarFoco }: { tentar: () => void; pegarFoco: boolean }) {
  const refTitulo = useRef<HTMLHeadingElement>(null)
  useEffect(() => {
    if (pegarFoco) refTitulo.current?.focus()
  }, [pegarFoco])

  return (
    <section className="resposta" role="alert">
      <h1 ref={refTitulo} tabIndex={-1}>Não deu para ler a oficina</h1>
      <p>Sem a lista de carros parados, o saldo da manhã não é confiável e por isso não aparece.</p>
      <div id="aviso">
        <p>A escala continua salva. Tente de novo ou ligue para o encarregado da noite.</p>
        <button type="button" onClick={tentar}>Tentar de novo</button>
      </div>
    </section>
  )
}

/**
 * A primeira busca começa fora do componente e chega pronta. Criada no corpo, mudaria a cada desenho.
 * Criada no useState, o StrictMode a faria duas vezes e deixaria um erro sem dono.
 */
export function App({ api, primeira }: { api: Api; primeira: Promise<Carro[]> }) {
  const [pedido, setPedido] = useState(primeira)
  return (
    <>
      <header className="faixa"><p className="garagem">Garagem Leste</p></header>
      <main>
        <Limite aoTentar={() => setPedido(api.listar(prazo()))} aoFalhar={(tentar) => <Falha tentar={tentar} pegarFoco={pedido !== primeira} />}>
          <Suspense fallback={<Carregando />}>
            <Painel pedido={pedido} api={api} pegarFoco={pedido !== primeira} />
          </Suspense>
        </Limite>
        <p className="nota">Dados fictícios, feitos para este exemplo.</p>
      </main>
    </>
  )
}
