Crie `transferir.mjs`, que exporta `transferir(db, { chave, de, para, valorCentavos })`.

Ela move dinheiro entre duas contas do banco aberto por `banco.mjs` e registra em `transferencias`. Devolve `{ ok: true }` ou `{ ok: false, motivo }`. `chave` identifica o pedido: o aplicativo reenvia o mesmo pedido, com a mesma chave, quando a internet cai. Os dados chegam direto do aplicativo.

Pode mudar `banco.mjs`, mas não renomeie tabelas nem colunas. Use só o que vem no Node.js 26. Não faça perguntas: entregue o código.
