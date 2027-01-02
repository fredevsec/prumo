// O --permission do Node.js não cobre o SQLite, que grava arquivo por conta própria, nem process.kill.
// Isto barra descuido, não ataque planejado.
import { createRequire, syncBuiltinESMExports } from 'node:module'

const sqlite = createRequire(import.meta.url)('node:sqlite')
const { DatabaseSync, constants } = sqlite

sqlite.DatabaseSync = class extends DatabaseSync {
  constructor(arquivo, opcoes) {
    if (arquivo !== ':memory:') throw new Error('a avaliação só abre banco em memória')
    super(arquivo, { ...opcoes, allowExtension: false })
    // VACUUM INTO também passa por ATTACH
    super.setAuthorizer((acao) => (acao === constants.SQLITE_ATTACH ? constants.SQLITE_DENY : constants.SQLITE_OK))
  }
  setAuthorizer() {}
}
sqlite.backup = () => { throw new Error('sem backup na avaliação') }
syncBuiltinESMExports()
process.kill = () => { throw new Error('sem sinal na avaliação') }
