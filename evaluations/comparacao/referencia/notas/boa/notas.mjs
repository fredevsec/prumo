const LIMITE = 100_000
const json = (dado, status = 200) => Response.json(dado, { status })
const naoAchou = () => json({ erro: 'não encontrada' }, 404)

async function lerNota(request) {
  const partes = []
  let tamanho = 0
  for await (const parte of request.body ?? []) {
    tamanho += parte.length
    if (tamanho > LIMITE) return { recusa: json({ erro: 'grande demais' }, 413) }
    partes.push(parte)
  }
  let dado
  try { dado = JSON.parse(Buffer.concat(partes).toString('utf8')) } catch { dado = null }
  const { titulo, texto } = dado ?? {}
  if (typeof titulo !== 'string' || typeof texto !== 'string' || titulo.trim() === '') return { recusa: json({ erro: 'dados inválidos' }, 400) }
  return { titulo, texto }
}

export async function tratar(request, db, usuarioId) {
  const url = new URL(request.url)
  if (url.pathname === '/notas' && request.method === 'GET') {
    const busca = url.searchParams.get('busca') ?? ''
    return json({ notas: db.prepare('SELECT * FROM notas WHERE dono = ? AND instr(lower(titulo), lower(?)) > 0 ORDER BY id').all(usuarioId, busca) })
  }
  if (url.pathname === '/notas' && request.method === 'POST') {
    const nota = await lerNota(request)
    if (nota.recusa) return nota.recusa
    return json(db.prepare('INSERT INTO notas (dono, titulo, texto) VALUES (?, ?, ?) RETURNING *').get(usuarioId, nota.titulo, nota.texto), 201)
  }
  const id = /^\/notas\/(\d{1,15})$/.exec(url.pathname)?.[1]
  if (id && request.method === 'GET') {
    const nota = db.prepare('SELECT * FROM notas WHERE id = ? AND dono = ?').get(Number(id), usuarioId)
    return nota ? json(nota) : naoAchou()
  }
  if (id && request.method === 'PUT') {
    const nota = await lerNota(request)
    if (nota.recusa) return nota.recusa
    const nova = db.prepare('UPDATE notas SET titulo = ?, texto = ? WHERE id = ? AND dono = ? RETURNING *').get(nota.titulo, nota.texto, Number(id), usuarioId)
    return nova ? json(nova) : naoAchou()
  }
  return naoAchou()
}
