![Prumo: projeto novo já nasce alinhado. Arquitetura, segurança e código para Claude Code e Codex](assets/banner.png)

# Inicializador Universal de Projetos · v1.16

Kit em Markdown para sair de uma ideia com uma decisão técnica justificável, um primeiro marco testável e um registro para a próxima sessão. Não requer instalação, conta em nuvem ou linguagem específica.

## Primeiro uso em dois minutos

1. Para cada novo produto, crie uma cópia sem o histórico do kit e abra-a pela raiz. No GitHub, use “Use this template”, se o repositório estiver marcado como modelo, ou baixe o ZIP e extraia em um diretório vazio. Se duplicar uma pasta clonada, leve os arquivos ocultos, mas apague a pasta `.git` da cópia, para o produto não ser enviado ao repositório do kit.
2. Confira o [carregamento de instruções](guides/CLIENTS.md). O [AGENTS.md](AGENTS.md) concentra as regras e o [CLAUDE.md](CLAUDE.md) importa esse arquivo e o [guia de código do Claude](guides/OPUS-CLAUDECODE.md). Não copie apenas o mestre se quiser usar os modelos.
3. Envie o pedido abaixo na cópia. Inclua o que já souber. O assistente deve mostrar o [questionário de descoberta](docs/DISCOVERY.md) preenchido antes de propor arquitetura.

> Leia AGENTS.md e inicialize este projeto. Quero [resultado observável] para [usuários] em [plataforma]. O fluxo principal é [jornada]. Restrições conhecidas incluem [dados, orçamento e prazo]. Comece pelo questionário, aproveite estas respostas e reúna somente as dúvidas relevantes em um bloco. Mostre as decisões pendentes antes de implementar. Não publique nada.

4. Responda pelos números, inclusive com “não sei” ou “não se aplica”. Se não houver dúvidas relevantes, o trabalho segue direto. Veja um [exemplo de conversa](examples/DISCOVERY.md). Leia [SPEC](docs/SPEC.md) e [RESEARCH](docs/RESEARCH.md). Confira o que foi observado e o que ainda depende de prova. Siga para [ARCHITECTURE](docs/ARCHITECTURE.md), [PLAN](docs/PLAN.md) e [STATUS](docs/STATUS.md). Substitua exemplos, preserve os vínculos entre IDs e remova linhas sem uso. Em trabalho pequeno, uma frase por campo relevante basta.
5. Para retomar, peça “Confira a base e o STATUS, reproduza o último resultado e avance no primeiro marco liberado do PLAN”. Registre no README do produto os comandos realmente testados e o contato de suporte. Preserve este índice se mantiver os perfis.

### Kit dentro de uma subpasta

Prefere o projeto na raiz e o kit numa pasta só dele, como `MeuProjeto/Prumo`? Só copiar não basta: ao abrir a sessão na raiz, o assistente não carrega as regras, as skills nem o agente da subpasta. Rode o instalador na raiz do projeto. Precisa de Python 3.9 ou mais novo e não usa rede. No macOS e no Linux, use `python3`.

```bash
python Prumo/scripts/prumo.py init --project . --dry-run
python Prumo/scripts/prumo.py init --project .
python Prumo/scripts/prumo.py check --project .
```

- O primeiro só mostra. O segundo liga. O terceiro confere se algo sumiu, mudou ou ficou velho.
- Nada seu é apagado nem trocado. Se já existe `AGENTS.md` ou `CLAUDE.md`, ele para e avisa. Com `--juntar`, o trecho do kit entra no fim, entre marcas, e o resto fica igual.
- Se algum arquivo do kit foi editado, ele para e não grava nada. Se a gravação falhar no meio, desfaz.
- O projeto e a pasta do kit precisam ter nomes diferentes.
- `.claude/settings.json` seu não muda. O instalador lista o que falta, para você decidir.
- Para atualizar, troque a pasta do kit e rode o segundo comando de novo. Os documentos preenchidos ficam em `docs/` do projeto, nunca na pasta do kit.
- Para desligar, apague os arquivos listados em `.prumo/manifest.json`, menos `AGENTS.md` e `CLAUDE.md`, em que só sai o trecho entre as marcas. Depois apague `.prumo/` e, se foi o kit que criou, `.claude/settings.json`.

## Os dois pilares

Todo projeto nasce sobre os dois, e nenhum espera o outro.

| Pilar | O que garante | Onde está |
|---|---|---|
| **Construção bem estruturada** | Borda, regra e montagem separadas, recusa explícita, teste que prova | [guides/codigo](guides/codigo/README.md) e [telas](guides/UX-UI.md) |
| **Segurança** | Menor privilégio, entrada conferida, falha fechada, abuso testado | [guides/securecode](guides/securecode/README.md) |

Os guias envelhecem. Para saber quais, rode o verificador, que só lê fontes oficiais. Precisa de Python 3.9 ou mais novo, sem instalar nada. No macOS e no Linux, use `python3`.

```bash
python scripts/conferir_guias.py
```

Para receber guias novos, baixe a versão atual do kit. Quem mantém o kit, ou tem autorização para alterar, pede ao assistente “atualize os guias”. Ele segue o [roteiro](.claude/skills/atualizar-guias/SKILL.md): lê as notas oficiais, ajusta os dois pilares, testa os exemplos e mostra a diferença para você aprovar.

## Ajustar o assistente quando necessário

O fluxo de descoberta permanece o mesmo. Escolha o guia conforme a tarefa. Estes arquivos não instalam modelos nem ativam serviços.

- **Cliente** — [GPT-6.3 Astra no Codex](guides/CODEX-ASTRA.md) ou [Claude Opus 5.6 no Claude Code](guides/OPUS-CLAUDECODE.md), que já carrega em toda sessão. Para ajuste fino e uso da API, veja [Claude Opus 5.6](guides/CLAUDE-OPUS.md).
- **Programação segura** — [regras por área e guias de 38 tecnologias, login e criptografia na web](guides/securecode/README.md). No Claude Code as regras entram conforme o arquivo em edição. Os guias o assistente abre pelo índice.
- **Construir bem** — [18 guias, de React às linguagens de servidor, aplicativo e dado](guides/codigo/README.md): estrutura, tipos, erros, concorrência e teste, com exemplo executável e um [painel em React](examples/painel-react/README.md).
- **Telas e painéis** — [guia de UX e UI](guides/UX-UI.md) com processo, sinais de cara de IA, painéis, estados e acessibilidade, e um [painel de exemplo](examples/painel/index.html) para abrir no navegador.
- **Pedido** — [exemplos prontos](guides/PROMPTING.md), [contexto por tarefa](guides/CONTEXT.md) e [calibração do esforço](guides/REASONING.md).
- **Avaliação** — [oito cenários sintéticos](evaluations/SCENARIOS.md), [comparação de redações](evaluations/BENCHMARKS.md) e [comparação com e sem o kit](evaluations/comparacao/README.md), preparada e ainda não medida.

## Escolha por necessidade

Os perfis são roteiros, não configurações ativas. Registre as decisões nos documentos indicados. Se criar um documento separado, referencie-o na arquitetura para manter uma única versão do fato.

| Sinal observado | Abrir | Onde guardar a decisão |
|---|---|---|
| Pico, mídia, fila, disponibilidade ou custos relevantes | [Capacidade](profiles/CAPACITY.md) | ARCHITECTURE ou docs/CAPACITY.md |
| Contas, dados pessoais, pagamentos, múltiplas organizações | [Segurança e privacidade](profiles/SECURITY.md) | Resumo sanitizado na arquitetura e detalhes em local restrito |
| Tela, painel ou aplicativo com interface | [Telas e painéis](guides/UX-UI.md) | SPEC, linha UX |
| Recuperação de conhecimento, modelos, agentes ou skills | [IA](profiles/AI.md) | ADR e plano de avaliação |
| Integração contínua ou distribuição | [Entrega](profiles/DEPLOYMENT.md) | docs/DEPLOYMENT.md |
| Decisão em todo projeto, inclusive offline | [Checklist Cloudflare](profiles/CLOUDFLARE.md) | ARCHITECTURE, por superfície e custo |
| Landing page ou conteúdo estático | [Cloudflare Pages](profiles/PAGES.md) | Seção do destino na entrega |
| Aplicação em servidor próprio | [VPS](profiles/VPS.md) | Seção do destino na entrega |
| Publicação, distribuição interna ou recuperação | [Release e operação](profiles/RELEASE.md) | docs/RELEASE.md por versão |

Para uma automação local, comece com arquivos fictícios e uma pasta temporária. Para um serviço, inclua contratos, capacidade e recuperação. Para uma aplicação móvel, valide dispositivos, permissões e distribuição. Consulte [casos por setor](examples/SCENARIOS.md) e um [exemplo preenchido](examples/LOCAL.md).

## Manutenção e migração

- As versões anteriores permanecem separadas. A partir da v1.7 os modelos ficam em docs/. Não sobreponha arquivos preenchidos. Compare as versões, preserve regras locais e adapte apenas lacunas em uma cópia autorizada.
- Para usar Git, crie o repositório local na cópia do produto. Revise o que será versionado, incluindo arquivos ocultos. Não há remotos ou segredos predefinidos. `.github/workflows/kit.yml` testa o próprio kit e não roda na sua cópia: apague e crie o do produto. A única configuração ativa no assistente é `.claude/settings.json`, que só restringe o Claude Code. Ela recusa a leitura de arquivos de segredo e pede confirmação para `git push`. A mesma pasta traz regras, três skills e um agente revisor, que são textos de orientação. `.agents/` e `.codex/` levam as skills e o revisor ao Codex, gerados a partir dela. Confira se a pasta oculta `.claude` veio na cópia. O material de `guides/securecode/` e `.claude/` vindo do SecureCodeAI segue a mesma [licença do kit](https://github.com/fredevsec/prumo/blob/main/LICENSE). O titular do produto deve decidir os direitos antes de distribuir.
- Use de graça, inclusive em projeto comercial. Para alterar o kit, distribuir versão alterada ou vender, peça autorização por issue. Não é permitido apresentar o kit como seu. Preencher modelos e acrescentar regras do seu projeto pode. Veja a [licença](https://github.com/fredevsec/prumo/blob/main/LICENSE). Ela cobre o kit, não o seu produto. Na cópia, mova esse arquivo para `guides/LICENSE-KIT.txt`, para manter o aviso, e defina a licença do produto.
- [Mudanças](CHANGELOG.md) · [Revisão e evidências](REVIEW.md) · [Fontes oficiais](guides/SOURCES.md)
