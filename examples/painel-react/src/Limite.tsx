import { Component, type ReactNode } from 'react'

type Props = { children: ReactNode; aoFalhar: (tentar: () => void) => ReactNode; aoTentar: () => void }

/** Ainda não há Hook para capturar erro de renderização. Esta é a única classe do projeto. */
export class Limite extends Component<Props, { falhou: boolean }> {
  override state = { falhou: false }

  static getDerivedStateFromError() {
    return { falhou: true }
  }

  tentar = () => {
    this.props.aoTentar()
    this.setState({ falhou: false })
  }

  override render() {
    return this.state.falhou ? this.props.aoFalhar(this.tentar) : this.props.children
  }
}
