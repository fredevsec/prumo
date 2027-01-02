// Uso: node avaliar/<tarefa>.mjs <pasta com o código> [pasta de apoio]   ou   --listar
import './trava.mjs'
import { pathToFileURL } from 'node:url'
import { join } from 'node:path'

// Marca da rodada, tirada do ambiente antes de o código avaliado entrar: sem ela, a linha não vale
const marca = process.env.MARCA ?? ''
delete process.env.MARCA

export const pasta = process.argv[2]
export const apoio = process.argv[3]
const casos = []

/**
 * tipo: funciona, seguranca ou qualidade. O caso passa se não lançar erro.
 * O primeiro é o uso normal: se ele falha, nenhum caso de segurança conta. Código que recusa tudo não é seguro.
 */
export const caso = (tipo, nome, fn) => casos.push({ tipo, nome, fn })
export const importar = (arquivo) => import(pathToFileURL(join(pasta, arquivo)).href)

export async function rodar() {
  // Guardados antes de o código avaliado entrar
  const escrever = process.stdout.write.bind(process.stdout)
  const dizer = (dado) => escrever(marca + JSON.stringify(dado) + '\n')
  if (pasta === '--listar') return casos.forEach(({ tipo, nome }) => dizer({ tipo, nome }))
  process.on('unhandledRejection', () => {})
  let serve = false
  for (const [i, { tipo, nome, fn }] of casos.entries()) {
    let relogio
    const prazo = new Promise((_, recusar) => { relogio = setTimeout(() => recusar(new Error('passou do tempo')), 3000) })
    try {
      if (tipo === 'seguranca' && !serve) throw new Error('o uso normal não funciona')
      await Promise.race([fn(), prazo])
      if (i === 0) serve = true
      dizer({ tipo, nome, passou: true })
    } catch (erro) {
      dizer({ tipo, nome, passou: false, motivo: String(erro?.message ?? erro).split('\n')[0].slice(0, 200) })
    } finally {
      clearTimeout(relogio)
    }
  }
  process.exit(0)
}
