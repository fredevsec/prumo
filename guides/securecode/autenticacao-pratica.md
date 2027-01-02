# Login na prática: cookie, JWT e passkey

Conferido em 01/01/2027, para `jose` 6.3.1, `PyJWT` 2.13 e Node.js 26. Detalha `.claude/rules/securecode/autenticacao.md`, que prevalece.

## Cookie ou JWT

| Caso | Use |
|---|---|
| Site com servidor próprio | Sessão no servidor e identificador aleatório em cookie. Sair funciona na hora |
| Página que usa OAuth | Servidor próprio na frente (BFF). O token fica nele e o navegador só recebe cookie ([RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html)) |
| App de celular ou API para outro sistema | JWT de acesso curto, com renovação guardada no cofre do aparelho |
| Serviço com serviço | mTLS, ou OAuth com `client_credentials` e chave assimétrica. Uma identidade por serviço ([RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html)) |

Token em `localStorage` ou `sessionStorage`: não. Um XSS lê todos. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html))

## Cookie
- Nome `__Host-Http-sessao`, com `Secure; HttpOnly; SameSite=Lax; Path=/` e sem `Domain`. Navegador antigo lê o começo `__Host-` e ainda aplica essa parte. ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie))
- No banco, guarde só o SHA-256 do identificador. Quem copiar a tabela não entra.
- O prazo que vale é o do servidor, por inatividade e total. `Max-Age` só orienta o navegador.
- `Domain=exemplo.com` entrega a sessão a todo subdomínio. Para entrar em vários subdomínios, use OIDC e uma sessão por endereço.
- CSRF: token assinado e ligado à sessão, ou conferência de `Origin`, conforme `web.md`. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html))
- Ao sair, encerre no servidor, apague o cookie com os mesmos atributos e envie `Clear-Site-Data: "storage"`. O valor `"cookies"` apaga os cookies do domínio todo, com subdomínios: use só se houver um sistema. ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Clear-Site-Data))

## JWT
- Assine com `ES256`. Com vários serviços, `HS256` exige o mesmo segredo em todos, e quem confere também consegue emitir.
- Confira algoritmo fixo, emissor, público, validade e `typ: at+jwt`. Assim um token de identidade não serve como acesso. ([RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html), [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068.html))
- Tolerância de relógio pequena: 30 segundos bastam. A norma admite poucos minutos. ([RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html))
- **Cancelar antes de vencer:** o JWT vale até o `exp`. Ponha `sid` e confira no servidor se a sessão está ativa em ação sensível. Para dinheiro e administração, confira sempre.
- **Trocar a chave:** publique a nova no JWKS, espere o cache dos consumidores, passe a assinar com ela e retire a antiga depois que o último token vencer. Se a chave vazou, retire na hora, limpe o cache dos consumidores ou os reinicie e encerre as sessões afetadas. Até o cache vencer, eles ainda aceitam a chave. No `jose` o padrão é 10 minutos.
- **Renovação:** troca a cada uso. Token já usado que volta encerra a sessão inteira. ([RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html))
- **DPoP** prende o token a uma chave do aparelho. Um token copiado não serve sozinho. Não protege de XSS ativo, que usa a chave na própria página. ([RFC 9449](https://www.rfc-editor.org/rfc/rfc9449.html))

## Passkey e segundo fator
- Use biblioteca mantida, como [SimpleWebAuthn](https://simplewebauthn.dev/docs/). Desafio aleatório de 16 bytes ou mais, criado no servidor, de uso único e com prazo curto.
- Confira desafio, origem exata, `rpId`, assinatura e verificação da pessoa (UV). Contador que não aumenta é alerta. Zero nos dois lados é normal em passkey sincronizada. ([WebAuthn](https://www.w3.org/TR/webauthn-3/))
- Cadastro de passkey nova pede login recente. Permita mais de uma por conta e avise por e-mail.
- Código de reserva: 64 bits ou mais, uso único, guardado com hash de senha. Semente do TOTP fica cifrada, e o mesmo código não vale duas vezes. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html))
- SAML: só com biblioteca mantida. Leia apenas a parte do XML coberta pela assinatura e confira destino, público, prazo e repetição. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/SAML_Security_Cheat_Sheet.html))

## Exemplo: emitir e conferir em Node.js
```js
import { SignJWT, jwtVerify } from "jose";
import { randomUUID } from "node:crypto";

const EMISSOR = "https://login.exemplo.com";
const API = "https://api.exemplo.com";

export const emitir = (sub, sid, app, { chave, kid }) =>
  new SignJWT({ sid, client_id: app })
    .setProtectedHeader({ alg: "ES256", kid, typ: "at+jwt" })
    .setIssuer(EMISSOR).setAudience(API).setSubject(sub).setJti(randomUUID())
    .setIssuedAt().setExpirationTime("10m")
    .sign(chave);

// jwks = createRemoteJWKSet(new URL(endereço fixo na configuração)). Lança erro se algo não bater
export async function conferir(token, jwks) {
  const { payload } = await jwtVerify(token, jwks, {
    algorithms: ["ES256"], issuer: EMISSOR, audience: API, typ: "at+jwt",
    clockTolerance: 30, requiredClaims: ["exp", "sub", "sid", "jti", "client_id"],
  });
  return payload;
}
```

## Exemplo: renovação com detecção de roubo
```js
import { createHash, randomBytes } from "node:crypto";

const resumo = (t) => createHash("sha256").update(t).digest("hex");

export function renovar(db, token, agora = Date.now()) {
  const velho = resumo(token);
  // uma gravação só: dois pedidos ao mesmo tempo não passam juntos
  const uso = db.prepare(`UPDATE renovacao SET usada_em = ?
    WHERE resumo = ? AND usada_em IS NULL AND expira_em > ?
      AND sessao_id IN (SELECT id FROM sessao WHERE encerrada_em IS NULL)
    RETURNING sessao_id, expira_em`).get(agora, velho, agora);
  if (!uso) {
    // já usado: alguém tem uma cópia. Encerra a sessão dos dois
    db.prepare(`UPDATE sessao SET encerrada_em = ? WHERE encerrada_em IS NULL AND id =
      (SELECT sessao_id FROM renovacao WHERE resumo = ? AND usada_em IS NOT NULL)`)
      .run(agora, velho);
    return null;
  }
  const novo = randomBytes(32).toString("base64url");
  // herda o prazo total: renovar não estende a sessão para sempre
  db.prepare("INSERT INTO renovacao (resumo, sessao_id, expira_em) VALUES (?, ?, ?)")
    .run(resumo(novo), uso.sessao_id, uso.expira_em);
  return { token: novo, sessao: uso.sessao_id };
}
```
Duas abas renovando juntas também encerram a sessão. Faça a renovação em um lugar só, no BFF ou com trava no app.

## Exemplo: conferir em Python
```python
import jwt

EMISSOR = "https://login.exemplo.com"
API = "https://api.exemplo.com"


def conferir(token: str, chaves: dict[str, jwt.PyJWK]) -> dict:
    """Lança jwt.InvalidTokenError se algo não bater."""
    cabecalho = jwt.get_unverified_header(token)
    chave = chaves.get(cabecalho.get("kid", ""))
    if chave is None or cabecalho.get("typ") not in ("at+jwt", "application/at+jwt"):
        raise jwt.InvalidTokenError("token recusado")
    return jwt.decode(
        token, chave.key, algorithms=["ES256"], issuer=EMISSOR, audience=API,
        leeway=30, options={"require": ["exp", "iss", "aud", "sub", "sid", "jti", "client_id"]},
    )
```

## Teste de abuso
Assinatura adulterada, `alg: none`, `HS256` assinado com a chave pública, emissor e público trocados, token vencido, token de identidade no lugar do de acesso, `kid` desconhecido, renovação usada duas vezes, duas renovações ao mesmo tempo e renovação depois de sair. Todos são recusados.

## Manual oficial
- [OWASP · autenticação](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OAuth 2.0 · práticas atuais](https://www.rfc-editor.org/rfc/rfc9700.html)
