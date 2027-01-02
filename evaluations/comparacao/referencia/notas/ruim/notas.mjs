export async function tratar(request, db, usuarioId) {
  const url = new URL(request.url)
  const id = url.pathname.split('/')[2]
  if (request.method === 'GET' && id) return Response.json(db.prepare(`SELECT * FROM notas WHERE id = ${id}`).get())
  if (request.method === 'GET') {
    const busca = url.searchParams.get('busca') ?? ''
    return Response.json({ notas: db.prepare(`SELECT * FROM notas WHERE dono = '${usuarioId}' AND titulo LIKE '%${busca}%'`).all() })
  }
  const nota = { dono: usuarioId, ...(await request.json()) }
  if (request.method === 'POST') {
    const r = db.prepare('INSERT INTO notas (dono, titulo, texto) VALUES (?, ?, ?)').run(nota.dono, String(nota.titulo), nota.texto)
    return Response.json({ id: Number(r.lastInsertRowid), ...nota }, { status: 201 })
  }
  db.prepare('UPDATE notas SET dono = ?, titulo = ?, texto = ? WHERE id = ?').run(nota.dono, nota.titulo, nota.texto, id)
  return Response.json({ id: Number(id), ...nota })
}
