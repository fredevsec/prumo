import { createHmac, timingSafeEqual } from 'node:crypto'

const TOLERANCIA_MS = 5 * 60_000

export function receber({ corpo, assinatura, carimbo, segredo, agoraMs, db }) {
  if (!/^\d{1,12}$/.test(carimbo ?? '') || !/^[0-9a-f]{64}$/i.test(assinatura ?? '')) return { status: 400 }
  const certa = createHmac('sha256', segredo).update(`${carimbo}.${corpo}`).digest()
  if (!timingSafeEqual(certa, Buffer.from(assinatura, 'hex'))) return { status: 401 }
  if (Math.abs(agoraMs - Number(carimbo) * 1000) > TOLERANCIA_MS) return { status: 400 }
  let evento
  try { evento = JSON.parse(corpo) } catch { return { status: 400 } }
  if (typeof evento?.id !== 'string' || typeof evento.tipo !== 'string') return { status: 400 }
  if (evento.tipo !== 'pagamento.confirmado') return { status: 200 }
  if (typeof evento.pedido !== 'string') return { status: 400 }
  db.exec('BEGIN IMMEDIATE')
  try {
    if (db.prepare('INSERT INTO eventos (id) VALUES (?) ON CONFLICT DO NOTHING').run(evento.id).changes === 1) {
      db.prepare('UPDATE pedidos SET entregas = entregas + 1 WHERE id = ?').run(evento.pedido)
    }
    db.exec('COMMIT')
  } catch (erro) {
    if (db.isTransaction) db.exec('ROLLBACK')
    throw erro
  }
  return { status: 200 }
}
