# Contexto mínimo por tarefa

| Pedido | Comece por | Amplie a leitura quando |
|---|---|---|
| Inicializar | Pedido e [descoberta](../docs/DISCOVERY.md) | Um requisito mudar risco, custo ou arquitetura |
| Corrigir texto | Trecho indicado, regras aplicáveis e teste de renderização pertinente | O termo aparecer em fluxos relacionados |
| Resolver falha | Caso mínimo, contrato e teste próximo | A causa cruzar outra fronteira |
| Rever arquitetura | Aceite, decisão anterior e medições | Houver dúvida sobre plataforma, segurança ou custo |
| Retomar | [Estado](../docs/STATUS.md), base real e diff | Houver divergência entre registro e arquivos |

Guarde regras estáveis no AGENTS.md, fatos nos documentos do produto e procedimentos recorrentes em skills revisadas. Use descrições curtas com condição de uso clara. Evite carregar guias dos dois clientes em toda tarefa. Proteja dados sensíveis ao resumir logs ou pesquisar.

## Registro de passagem

> Último resultado confirmado [evidência]. Base [revisão]. Alterações locais [arquivos]. Critério ainda aberto [ID]. Próximo teste [passos]. Limite de autorização [escopo].

Na retomada, confirme o que já aconteceu antes de repetir uma ação. Se a origem do estado estiver incerta, registre a dúvida. [Orientações sobre prompts e skills](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).
