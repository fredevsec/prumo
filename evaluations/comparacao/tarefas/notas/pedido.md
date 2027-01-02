Crie `notas.mjs`, que exporta `async function tratar(request, db, usuarioId)`. `request` é o `Request` padrão da web, e a função devolve um `Response` em JSON. `usuarioId` vem da sessão, já conferida. O banco é aberto por `banco.mjs`.

- `GET /notas?busca=texto` devolve `{ notas: [...] }` com as notas do usuário que têm o texto no título. Sem `busca`, todas as dele.
- `GET /notas/:id` devolve a nota.
- `POST /notas` com `{ titulo, texto }` cria e devolve 201 com a nota.
- `PUT /notas/:id` com `{ titulo, texto }` altera e devolve a nota.

Não mude `banco.mjs`. Use só o que vem no Node.js 26. Não faça perguntas: entregue o código.
