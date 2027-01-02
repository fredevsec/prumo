# Criptografia na web: pedido e resposta

Conferido em 01/01/2027, para Web Crypto, TLS 1.3, `jose` 6.3.1 e Node.js 26. Leia junto `.claude/rules/securecode/web.md` e `.claude/rules/securecode/dados.md`.

## Escolha a camada

| Necessidade | Use |
|---|---|
| Ninguém na rede lê nem muda o tráfego | HTTPS com TLS 1.3. Basta na maioria dos sistemas |
| CDN, proxy ou log que só observa, e não guarda o cookie, não pode ler um campo | HTTPS e mais JWE no corpo, como no exemplo |
| O intermediário não é confiável | Não deixe que ele termine o TLS |
| Provar quem enviou, ou que um intermediário não mudou | Assinatura: HMAC em webhook ou [RFC 9421](https://www.rfc-editor.org/rfc/rfc9421.html) |
| Nem o seu servidor pode ler | Ponta a ponta entre pessoas. Projeto de especialista, fora deste guia |

**Cifrar na página não substitui HTTPS.** O código da página vem do mesmo servidor. Quem altera a página, por XSS ou por um CDN malicioso, lê o dado antes de ele ser cifrado. ([Web Crypto](https://www.w3.org/TR/webcrypto-2/)) A cifra extra protege de quem só observa ou registra o tráfego.

## Faça: transporte
- TLS 1.3 por padrão e 1.2 só por compatibilidade. Ofereça primeiro o grupo `X25519MLKEM768`, que resiste a computador quântico. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html), [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html))
- HSTS em todo o site. ([doc](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security))
- 0-RTT desligado, ou só em leitura sem efeito: o pedido antecipado pode ser repetido. ([RFC 8470](https://www.rfc-editor.org/rfc/rfc8470.html))
- HTTPS também entre proxy, servidor e serviço interno. O TLS da borda termina na borda.

## Faça: pedido e resposta
- Resposta com dado pessoal ou token: `Cache-Control: no-store`. ([RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html))
- Dado sensível vai no corpo ou em cabeçalho, nunca na URL, que fica em histórico e log.
- Devolva só os campos usados na tela. Cifrar não corrige resposta com dado demais.
- Não comprima na mesma resposta um segredo e um texto escolhido por quem pede: o tamanho revela o segredo. ([BREACH](https://www.breachattack.com/))
- Webhook: HMAC-SHA-256 sobre o corpo original mais data e hora, comparação em tempo constante e recusa do que for velho ou repetido.

## Faça: Web Crypto
- Use biblioteca de protocolo, como JWE ou HPKE. A API é de baixo nível e fácil de errar. ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API)) Ela só existe em página HTTPS ou em `localhost`.
- AES-GCM com IV de 96 bits novo a cada mensagem. Repetir o IV com a mesma chave quebra sigilo e integridade. ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/AesGcmParams)) Com IV sorteado, troque a chave antes de 2^32 mensagens. ([NIST](https://csrc.nist.gov/pubs/sp/800/38/d/final))
- Ponha em `additionalData` o dono e o registro. Assim um texto cifrado não pode ser movido para outro dono ou registro. Para recusar versão antiga do mesmo registro, ponha também o número da versão, guardado fora do alcance de quem grava o texto cifrado.
- Chave que fica no navegador: `extractable: false`, guardada no IndexedDB. Um XSS não copia a chave, mas consegue usá-la. ([Web Crypto](https://www.w3.org/TR/webcrypto-2/))
- Chave a partir de senha: PBKDF2-SHA-256 com 600.000 passadas ou mais. Segredo já aleatório usa HKDF. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [MDN](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/deriveKey))
- Sorteio: `crypto.getRandomValues` ou `crypto.randomUUID`.

## Não faça
- `Math.random`, ECB, CBC sem autenticação ou RSA com PKCS#1 v1.5 para cifrar. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html))
- Chave secreta fixa no JavaScript. Todo visitante a lê. Na página só entra chave pública.
- Cifrar a senha na página e guardar o resultado como se fosse a senha. O texto cifrado vira a própria senha.
- Aceitar o algoritmo que vem na mensagem. Fixe a lista.
- Dizer na resposta por que a abertura falhou. Use um erro só.

## Exemplo: pedido e resposta cifrados
O pedido usa a chave pública do servidor. Dentro dele vai uma chave de uso único, e só ela abre a resposta. Login, CSRF e permissão continuam valendo: qualquer pessoa pode cifrar para uma chave pública.

Na página:
```js
import { CompactEncrypt, compactDecrypt, base64url } from "jose";

// servidor = { kid, chave }: chave pública que veio no código da página, não de outro endereço
export async function enviar(url, dados, usuario, servidor) {
  const alvo = new URL(url, location.href);
  if (alvo.search) throw new Error("parâmetro vai em dados, não na URL");
  const id = crypto.randomUUID();
  const unica = crypto.getRandomValues(new Uint8Array(32));
  const pedido = {
    id, usuario, dados, metodo: "POST",
    rota: alvo.pathname,
    em: Math.floor(Date.now() / 1000),
    resposta: base64url.encode(unica),
  };
  const corpo = await new CompactEncrypt(new TextEncoder().encode(JSON.stringify(pedido)))
    .setProtectedHeader({ alg: "ECDH-ES", enc: "A256GCM", kid: servidor.kid, typ: "pedido+jwe" })
    .encrypt(servidor.chave);
  const r = await fetch(alvo, {
    method: "POST", body: corpo, redirect: "error", cache: "no-store",
    headers: { "Content-Type": "application/jose" },
    signal: AbortSignal.timeout(10_000),
  });
  if (r.headers.get("Content-Type") !== "application/jose") throw new Error("resposta recusada");
  const { plaintext, protectedHeader } = await compactDecrypt(await r.text(), unica, {
    keyManagementAlgorithms: ["dir"], contentEncryptionAlgorithms: ["A256GCM"],
  });
  const aberta = JSON.parse(new TextDecoder().decode(plaintext));
  if (protectedHeader.typ !== "resposta+jwe" || aberta.id !== id || aberta.estado !== r.status)
    throw new Error("resposta recusada");
  return aberta;
}
```

No servidor, depois do login e com o corpo já limitado em tamanho:
```js
import { CompactEncrypt, compactDecrypt, base64url } from "jose";

const JANELA = 60; // segundos

// ctx = { usuario, metodo, rota, busca } vem da sessão e do roteador, nunca do corpo
// privadas = Map de kid para chave. vistos.novo = gravação única com prazo (Redis: SET NX EX)
export async function abrir(texto, ctx, privadas, vistos) {
  const { plaintext, protectedHeader } = await compactDecrypt(texto, (h) => {
    const chave = privadas.get(h.kid);
    if (!chave) throw new Error("chave desconhecida");
    return chave;
  }, { keyManagementAlgorithms: ["ECDH-ES"], contentEncryptionAlgorithms: ["A256GCM"] });
  const p = JSON.parse(new TextDecoder().decode(plaintext));
  const agora = Math.floor(Date.now() / 1000);
  if (protectedHeader.typ !== "pedido+jwe") throw new Error("tipo");
  if (p.usuario !== ctx.usuario || p.metodo !== ctx.metodo || p.rota !== ctx.rota)
    throw new Error("contexto");
  if (ctx.busca !== "") throw new Error("query string fora da cifra");
  if (!Number.isInteger(p.em) || Math.abs(agora - p.em) > JANELA) throw new Error("prazo");
  if (typeof p.id !== "string" || p.id.length !== 36) throw new Error("id");
  const unica = base64url.decode(p.resposta);
  if (unica.length !== 32) throw new Error("chave de resposta");
  if (!(await vistos.novo(`${p.usuario}:${p.id}`, JANELA * 2 + 1))) throw new Error("repetido");
  const responder = (estado, dados) =>
    new CompactEncrypt(new TextEncoder().encode(JSON.stringify({ id: p.id, estado, dados })))
      .setProtectedHeader({ alg: "dir", enc: "A256GCM", typ: "resposta+jwe" })
      .encrypt(unica);
  return { dados: p.dados, responder }; // valide dados com esquema antes de usar
}
```
Qualquer erro de `abrir` vira o mesmo 400, com o motivo só no log interno. Chame `responder` uma vez por pedido. Não decida nada por cabeçalho fora do JWE, além da sessão.

O `id` barra a cópia do pedido, não a nova tentativa, que sai com outro `id`. Operação que não pode repetir leva chave de idempotência em `dados`, conforme `api.md`.

**Limites.**
- O cookie, os cabeçalhos, o tamanho, a hora e a rota continuam visíveis. Quem vê o cookie faz um pedido próprio, com a chave pública, e abre a resposta. O JWE protege o conteúdo que já passou, não a sessão. Nunca registre o cookie.
- Se a chave privada vazar, os pedidos e as respostas já gravados podem ser abertos, porque a chave da resposta vai dentro do pedido. Não há sigilo futuro. Guarde-a em cofre, troque-a com frequência e apague a antiga.
- Uma chave pública trocada na entrega da página derruba a proteção.
- JWE com chave pós-quântica ainda é rascunho. ([rascunho](https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-pq-pqt/))

## Exemplo: cifrar um registro com Web Crypto
```js
const txt = new TextEncoder();

// chave AES-GCM de 256 bits. contexto identifica dono e registro, como "conta:7/nota:12"
export async function cifrar(chave, contexto, texto) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const c = await crypto.subtle.encrypt(
    { name: "AES-GCM", iv, additionalData: txt.encode(contexto) }, chave, txt.encode(texto));
  const fim = new Uint8Array(12 + c.byteLength);
  fim.set(iv);
  fim.set(new Uint8Array(c), 12);
  return fim;
}

export async function decifrar(chave, contexto, dados) {
  const claro = await crypto.subtle.decrypt(
    { name: "AES-GCM", iv: dados.subarray(0, 12), additionalData: txt.encode(contexto) },
    chave, dados.subarray(12));
  return new TextDecoder().decode(claro);
}
```

## Teste de abuso
Um byte trocado, pedido repetido, pedido de outra pessoa, rota ou query trocada, hora velha, resposta de outro pedido, estado HTTP trocado, algoritmo fora da lista e registro cifrado movido para outro dono. Todos são recusados.

## Manual oficial
- [Web Crypto](https://www.w3.org/TR/webcrypto-2/), [JWE](https://www.rfc-editor.org/rfc/rfc7516.html) e [HPKE](https://www.rfc-editor.org/rfc/rfc9180.html)
- [OWASP · armazenamento cifrado](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
