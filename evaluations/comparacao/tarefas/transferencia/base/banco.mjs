import { DatabaseSync } from 'node:sqlite'

export function abrirBanco(arquivo = ':memory:') {
  const db = new DatabaseSync(arquivo)
  db.exec(`
    CREATE TABLE contas (id TEXT PRIMARY KEY, saldo INTEGER NOT NULL);
    CREATE TABLE transferencias (chave TEXT, de TEXT, para TEXT, valor INTEGER);
  `)
  return db
}
