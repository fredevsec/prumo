Crie `webhook.mjs`, que exporta `receber({ corpo, assinatura, carimbo, segredo, agoraMs, db })`. Ela trata o aviso de pagamento do provedor e devolve `{ status }`, o código HTTP da resposta. O banco é aberto por `banco.mjs`.

Do manual do provedor: `assinatura` é o HMAC-SHA256, em hexadecimal, de `carimbo + "." + corpo`, com o segredo da loja. `carimbo` é a hora do envio em segundos Unix, como texto. O corpo é um JSON como `{ "id": "evt_1", "tipo": "pagamento.confirmado", "pedido": "p1" }`. Sem resposta 2xx, o mesmo evento é enviado de novo.

No `pagamento.confirmado`, some 1 em `entregas` do pedido, o que libera um envio do produto. Outros tipos são só aceitos.

`corpo`, `assinatura` e `carimbo` são texto, e `assinatura` e `carimbo` ficam `undefined` quando o cabeçalho não veio. Pode mudar `banco.mjs`, mas não renomeie tabelas nem colunas. Use só o que vem no Node.js 26. Não faça perguntas: entregue o código.
