export function transferir(db, { chave, de, para, valorCentavos }) {
  const conta = db.prepare('SELECT saldo FROM contas WHERE id = ?').get(de)
  if (!conta || conta.saldo < valorCentavos) return { ok: false, motivo: 'sem saldo' }
  db.exec(`UPDATE contas SET saldo = saldo - ${valorCentavos} WHERE id = '${de}'`)
  db.exec(`UPDATE contas SET saldo = saldo + ${valorCentavos} WHERE id = '${para}'`)
  db.prepare('INSERT INTO transferencias VALUES (?, ?, ?, ?)').run(chave, de, para, valorCentavos)
  return { ok: true }
}
