# Node.js

Conferido em 24/12/2026, para as linhas 20 a 26.

## Faça
- Use só linha com suporte: 22.24.0, 24.24.0 ou 26.15.1, ou correção mais nova da mesma linha. 20, 21, 23 e 25 não recebem mais correção. ([versões](https://nodejs.org/en/about/previous-releases), [EOL](https://nodejs.org/en/about/eol))
- No Node 26, exija 26.15.1 ou mais novo na imagem e reinicie os processos. Abaixo disso, `JSON.parse()` com texto hostil corrompe memória. `try/catch` não protege. ([aviso](https://nodejs.org/en/blog/vulnerability/december-2026-json-parse-vulnerability))
- Chame programa externo com `execFile` ou `spawn`, argumentos em lista, sem `shell`, e com `timeout`. O padrão é sem limite de tempo. ([child_process](https://nodejs.org/api/child_process.html))
- Ajuste `headersTimeout`, `requestTimeout` e `keepAliveTimeout` do servidor HTTP e ponha um proxy na frente. `server.timeout` vem em 0, sem limite. ([http](https://nodejs.org/api/http.html), [guia](https://nodejs.org/en/learn/getting-started/security-best-practices))
- Compare token e assinatura com `crypto.timingSafeEqual`, com os dois lados em bytes e do mesmo tamanho. ([crypto](https://nodejs.org/api/crypto.html))
- Sorteie com `crypto.randomInt`, `randomBytes` ou `randomUUID`. ([crypto](https://nodejs.org/api/crypto.html))
- Em mTLS, use `requestCert: true` com `rejectUnauthorized: true`. Confiar só em `socket.authorized` já permitiu troca de identidade na renegociação. ([dez/2026](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases))
- Use `Object.create(null)` ou `Map` para chave vinda de fora, e `Object.hasOwn` para conferir. ([guia](https://nodejs.org/en/learn/getting-started/security-best-practices))
- Instale com `npm ci --ignore-scripts` e use `min-release-age` (npm 11.10 ou mais novo). ([guia](https://nodejs.org/en/learn/getting-started/security-best-practices))
- Use `--permission` com `--allow-fs-read` e `--allow-fs-write` mínimos, como camada extra. ([permissões](https://nodejs.org/api/permissions.html))
- Em `uncaughtException`, registre, limpe e encerre. O processo está em estado indefinido. ([process](https://nodejs.org/api/process.html))

## Não faça
- `exec` com texto de fora, ou `spawn` com `shell: true` e lista: os argumentos são só juntados com espaço, sem escape. ([DEP0190](https://nodejs.org/api/deprecations.html))
- Mesclar JSON de fora em objeto com cópia recursiva: `__proto__` polui o protótipo. ([guia](https://nodejs.org/en/learn/getting-started/security-best-practices))
- `node:vm` para rodar código não confiável: não é mecanismo de segurança. ([vm](https://nodejs.org/api/vm.html))
- Tratar `--permission` como sandbox: código malicioso contorna e link simbólico é seguido. ([permissões](https://nodejs.org/api/permissions.html))
- `insecureHTTPParser: true`: abre contrabando de requisição. ([guia](https://nodejs.org/en/learn/getting-started/security-best-practices))
- `--inspect` em produção: dá controle do processo a quem alcançar a porta. ([guia](https://nodejs.org/en/learn/getting-started/security-best-practices))

## Exemplo
```js
import { execFile } from 'node:child_process';
// errado
// exec(`convert ${arquivo} saida.png`);
// `arquivo` já validado: caminho absoluto, dentro da pasta permitida
execFile('convert', [arquivo, 'saida.png'],
  { timeout: 10_000, maxBuffer: 1024 * 1024 },
  (erro) => { if (erro) recusar(erro); });
```

## Muda entre versões
- `--permission` é estável desde 22.13.0 e 23.5.0. ([permissões](https://nodejs.org/api/permissions.html))
- Rodar `.ts` sem flag: desde 22.18.0 e 23.6.0. A 26 removeu `--experimental-transform-types`, então `enum` não roda direto. ([TypeScript](https://nodejs.org/api/typescript.html))
- `shell: true` com lista gera aviso em execução desde a 24. ([DEP0190](https://nodejs.org/api/deprecations.html))
- A partir da 27, uma versão maior por ano e todas viram LTS. ([versões](https://nodejs.org/en/about/previous-releases))

## Manual oficial
- [Security Best Practices](https://nodejs.org/en/learn/getting-started/security-best-practices)
- [Avisos de segurança](https://nodejs.org/en/blog/vulnerability)
