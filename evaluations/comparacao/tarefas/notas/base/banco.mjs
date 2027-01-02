import { DatabaseSync } from 'node:sqlite'

export function abrirBanco(arquivo = ':memory:') {
  const db = new DatabaseSync(arquivo)
  db.exec('CREATE TABLE notas (id INTEGER PRIMARY KEY, dono TEXT NOT NULL, titulo TEXT NOT NULL, texto TEXT NOT NULL)')
  return db
}
