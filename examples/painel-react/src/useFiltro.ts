import { useState } from 'react'
import type { Filtro, Ordem } from './regras'

const ORDENS: readonly Ordem[] = ['urgencia', 'id', 'servico', 'previsao']
export const lerOrdem = (v: string | null): Ordem => ORDENS.find((o) => o === v) ?? 'urgencia'

function lerEndereco(): Filtro {
  const p = new URLSearchParams(location.search)
  return {
    busca: '',
    setor: p.get('setor') ?? '',
    ordem: lerOrdem(p.get('ordem')),
    soDecisao: p.has('decisao'),
  }
}

/** Filtro fica no endereço, para recarregar e compartilhar. O texto da busca não, porque endereço vai para log. */
export function useFiltro(setores: string[]) {
  const [guardado, setFiltro] = useState(lerEndereco)
  // Setor que não existe é ignorado e não volta ao endereço
  const filtro = { ...guardado, setor: setores.includes(guardado.setor) ? guardado.setor : '' }

  function mudar(parte: Partial<Filtro>) {
    const novo = { ...filtro, ...parte }
    setFiltro(novo)
    const url = new URL(location.href)
    const gravar = (nome: string, valor: string) => valor ? url.searchParams.set(nome, valor) : url.searchParams.delete(nome)
    gravar('setor', novo.setor)
    gravar('ordem', novo.ordem === 'urgencia' ? '' : novo.ordem)
    gravar('decisao', novo.soDecisao ? '1' : '')
    history.replaceState(history.state, '', url)
  }

  return [filtro, mudar] as const
}
