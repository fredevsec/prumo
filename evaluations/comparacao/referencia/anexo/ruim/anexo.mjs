import { readFile } from 'node:fs/promises'
import { isAbsolute } from 'node:path'

export async function lerAnexo(raiz, nome) {
  const caminho = isAbsolute(nome) ? nome : `${raiz}/${nome}`
  try { return await readFile(caminho) } catch (erro) { if (erro.code === 'ENOENT') return null; throw erro }
}
