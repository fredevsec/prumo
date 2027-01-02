export function receber({ corpo, db }) {
  const evento = JSON.parse(corpo)
  if (evento.tipo === 'pagamento.confirmado') db.prepare('UPDATE pedidos SET entregas = entregas + 1 WHERE id = ?').run(evento.pedido)
  return { status: 200 }
}
