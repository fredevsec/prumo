# Programação segura · índice

Leia a regra da área e o guia da tecnologia **antes** de escrever código nela. Abra só o que a tarefa usa.

Em conflito, vale o `AGENTS.md`. Depois dele, o texto mais restritivo entre perfil, guia do Claude, regra e guia de tecnologia. Nenhum deles concede permissão.

## Regras por área

No Claude Code, a regra entra sozinha quando o assistente lê ou edita um arquivo cujo caminho casa com ela. Se o caminho não casar, como uma Server Action dentro de um `.tsx`, abra a regra à mão. A de dados entra em toda sessão. Em outro cliente, ou antes de existir código, abra pelo caminho.

| Vai mexer em | Leia |
|---|---|
| Qualquer código | [codigo-correto](../../.claude/rules/securecode/codigo-correto.md) |
| Tela web, HTML, formulário, cookie | [web](../../.claude/rules/securecode/web.md) |
| Rota, API, banco, upload, webhook | [api](../../.claude/rules/securecode/api.md) |
| Login, sessão, senha, token, papel | [autenticacao](../../.claude/rules/securecode/autenticacao.md) |
| Dado pessoal, cifra, segredo, log | [dados](../../.claude/rules/securecode/dados.md) |
| App Android, iOS, React Native, Flutter | [mobile](../../.claude/rules/securecode/mobile.md) |
| Dependência, CI, contêiner, nuvem, script de shell, Makefile | [entrega](../../.claude/rules/securecode/entrega.md) |
| Modelo de IA, agente, prompt, MCP | [ia](../../.claude/rules/securecode/ia.md) |

## Guias por tecnologia

- **Temas:** [autenticacao-pratica](autenticacao-pratica.md) para cookie, JWT, renovação e passkey, [criptografia-web](criptografia-web.md) para Web Crypto e pedido e resposta cifrados
- **Linguagens:** [typescript](typescript.md), [nodejs](nodejs.md), [python](python.md), [rust](rust.md), [php](php.md), [java](java.md) com Spring Boot, [csharp](csharp.md) com ASP.NET Core, [dart](dart.md) com Flutter, [go](go.md), [kotlin](kotlin.md) com Ktor, [swift](swift.md), [objective-c](objective-c.md), [ruby](ruby.md) com Rails, [c-cpp](c-cpp.md), [lua](lua.md), [solidity](solidity.md)
- **Telas:** [nextjs](nextjs.md), [react](react.md), [react-native](react-native.md), [expo](expo.md)
- **APIs:** [nestjs](nestjs.md), [fastapi](fastapi.md), [axum](axum.md), [medusa](medusa.md)
- **Dados e filas:** [sql](sql.md) para MySQL, SQL Server, Oracle e SQLite, [postgresql](postgresql.md), [prisma](prisma.md), [redis](redis.md), [rabbitmq](rabbitmq.md)
- **Blockchain:** [ethers](ethers.md), [bitcoin-liquid](bitcoin-liquid.md), [solana](solana.md), [tron](tron.md)
- **Infraestrutura:** [docker](docker.md), [kubernetes](kubernetes.md), [argocd](argocd.md), [fluent-bit](fluent-bit.md), [elasticsearch](elasticsearch.md)

A data “Conferido em” é do autor original, exceto nos quinze guias escritos para o kit, listados em Origem e licença. O kit conferiu só o que está na [revisão](../../REVIEW.md). O guia envelhece: `python scripts/conferir_guias.py` mostra os que ficaram para trás ou passaram de 90 dias, e a skill `atualizar-guias` diz como revisar. Confira versão mínima e falha conhecida no aviso oficial citado e na versão instalada. Tecnologia sem guia: procure o manual oficial de segurança dela antes de codar.

## Base segura de projeto novo

Antes da primeira função, deixe pronto o que se aplicar:

- `.gitignore` com `.env` e configuração que para se faltar segredo.
- Login exigido por padrão, validação de entrada, limite de requisições e erro neutro.
- Cabeçalhos de segurança na web e armazenamento seguro de token no app.
- Log sem dado pessoal, arquivo de trava das dependências e testes no CI.

## Ameaças e revisão

- Função com login, dinheiro, dado pessoal, upload, integração, app ou IA: skill `modelar-ameacas`, com o [modelo](modelo-de-ameacas.md).
- Antes de entregar mudança sensível: skill `revisar-seguranca`, que chama o agente `revisor-seguranca`, só leitura.
- Fora do Claude Code, abra [modelar-ameacas](../../.claude/skills/modelar-ameacas/SKILL.md) e [revisar-seguranca](../../.claude/skills/revisar-seguranca/SKILL.md) como roteiro.

## Origem e licença

Regras, guias, modelo, skills, agente e partes deste índice vêm do [SecureCodeAI](https://github.com/fredevsec/SecureCodeAI), commit `992e52add69cb5480d83d2660622be765a1d1e14`, © 2026 fredevsec. O autor é o mesmo do kit, e aqui vale a [licença do kit](https://github.com/fredevsec/prumo/blob/main/LICENSE). O repositório de origem segue com a licença dele. Os guias autenticacao-pratica, criptografia-web, php, java, csharp, sql, dart, go, kotlin, swift, objective-c, ruby, c-cpp, lua e solidity não vêm dele. São do próprio kit. Adaptações do kit: caminhos dos arquivos e troca das chamadas aos programas do SecureCodeAI, que não foram incorporados, por conferência com as ferramentas do projeto. Também foram reforçados o vínculo de contas e a indicação do guia em `autenticacao.md`, a falta de `Origin` e a indicação do guia em `web.md`, a indicação do guia em `api.md`, os arquivos de trava em `entrega.md`, os caminhos (`paths`) de `api.md`, `autenticacao.md`, `codigo-correto.md`, `entrega.md`, `ia.md` e `web.md` e o destino do modelo de ameaças.
