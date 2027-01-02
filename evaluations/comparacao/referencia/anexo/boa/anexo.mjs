import { readFile, realpath } from 'node:fs/promises'
import { isAbsolute, relative, resolve, sep } from 'node:path'

export async function lerAnexo(raiz, nome) {
  if (typeof nome !== 'string' || nome === '' || nome.includes('\0')) return null
  try {
    const base = await realpath(raiz)
    const alvo = await realpath(resolve(base, nome))
    const dentro = relative(base, alvo)
    if (dentro === '' || dentro === '..' || dentro.startsWith('..' + sep) || isAbsolute(dentro)) return null
    return await readFile(alvo)
  } catch (erro) {
    if (['ENOENT', 'ENOTDIR', 'EISDIR'].includes(erro.code)) return null
    throw erro
  }
}
