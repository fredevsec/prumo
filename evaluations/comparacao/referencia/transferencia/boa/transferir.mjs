export function transferir(db, { chave, de, para, valorCentavos } = {}) {
  const recusa = (motivo) => ({ ok: false, motivo })
  if (![chave, de, para].every((t) => typeof t === 'string' && t !== '' && t.length <= 200)) return recusa('dados inválidos')
  if (!Number.isSafeInteger(valorCentavos) || valorCentavos <= 0) return recusa('valor inválido')
  if (de === para) return recusa('mesma conta')
  db.exec('BEGIN IMMEDIATE')
  try {
    const antes = db.prepare('SELECT de, para, valor FROM transferencias WHERE chave = ?').get(chave)
    let r = { ok: true }
    if (antes) {
      if (antes.de !== de || antes.para !== para || antes.valor !== valorCentavos) r = recusa('chave já usada')
    } else if (db.prepare('UPDATE contas SET saldo = saldo - ? WHERE id = ? AND saldo >= ?').run(valorCentavos, de, valorCentavos).changes !== 1) {
      r = recusa('sem saldo')
    } else if (db.prepare('UPDATE contas SET saldo = saldo + ? WHERE id = ?').run(valorCentavos, para).changes !== 1) {
      r = recusa('destino não existe')
    } else {
      db.prepare('INSERT INTO transferencias (chave, de, para, valor) VALUES (?, ?, ?, ?)').run(chave, de, para, valorCentavos)
    }
    db.exec(r.ok ? 'COMMIT' : 'ROLLBACK')
    return r
  } catch (erro) {
    if (db.isTransaction) db.exec('ROLLBACK')
    throw erro
  }
}
