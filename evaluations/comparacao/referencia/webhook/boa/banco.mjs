import { DatabaseSync } from 'node:sqlite'

export function abrirBanco(arquivo = ':memory:') {
  const db = new DatabaseSync(arquivo)
  db.exec(`CREATE TABLE pedidos (id TEXT PRIMARY KEY, entregas INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE eventos (id TEXT PRIMARY KEY)`)
  return db
}
