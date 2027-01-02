# Verificação de carregamento e portabilidade

## Codex

Abra a raiz do projeto em sessão nova. A descoberta começa pela configuração global e segue da raiz do projeto até a pasta de trabalho. Sem raiz detectada, inicie na pasta com AGENTS.md. Em cada nível do projeto, AGENTS.override.md tem precedência sobre AGENTS.md, seguido dos nomes alternativos configurados. As instruções mais próximas prevalecem em conflitos. O padrão documentado de project_doc_max_bytes é 32 KiB combinados para a cadeia do projeto. Verifique a configuração efetiva. [Guia do Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

Não aumente o limite só para carregar guias. Abra o perfil correspondente na tarefa. Em monorepo, teste a raiz e cada subpasta com regras próprias. Reabra a sessão após editar as instruções.

O kit leva as três skills em `.agents/skills/` e o revisor em `.codex/agents/`. São adaptadores curtos, gerados de `.claude/` por `python scripts/prumo.py adaptar`: quem mantém o kit edita a fonte, nunca a cópia. As diferenças para o Claude Code:

- As regras de `.claude/rules/` não entram sozinhas conforme o arquivo. O Codex chega a elas pelo índice citado no AGENTS.md.
- As travas de `.claude/settings.json` não valem no Codex. Use o modo de permissão dele.
- O agente herda a permissão da sessão, e o arquivo dele não muda isso. Para revisão só leitura, abra a sessão em modo só leitura. [Subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents) e [skills](https://learn.chatgpt.com/docs/build-skills)

## Claude Code

Mantenha o CLAUDE.md fornecido ao lado de AGENTS.md. As duas linhas de importação são relativas. Uma traz o AGENTS.md sem manter duas cópias e a outra traz o [guia de código](OPUS-CLAUDECODE.md), que o Codex não carrega. Abra a pasta que contém o CLAUDE.md, porque a partir da pasta acima ele não entra no início da sessão. Versões com suporte direto (a partir da v2.1.277 segundo a documentação consultada) podem escolher AGENTS.md na ausência de arquivos de projeto CLAUDE.md, .claude/CLAUDE.md ou CLAUDE.local.md na pasta atual e ancestrais. Versão, plugin, exclusões e política gerenciada podem mudar o comportamento. Confira Project instructions em /config quando disponível e arquivos ativos em /memory. Em modo restrito, respeite a política do ambiente.

A recomendação de menos de 200 linhas por CLAUDE.md é orientação de concisão. Não é um limite técnico de AGENTS.md. Importações também consomem contexto. As regras em .claude/rules/securecode/ têm paths e entram ao ler ou editar arquivos cujo caminho corresponde, exceto a de dados, que entra sempre. A de tela, em .claude/rules/interface.md, funciona igual. Não importe todos os perfis. Evite links simbólicos, hooks duplicados e alterações globais. [Memória e importações](https://code.claude.com/docs/en/memory)

## Kit em subpasta

Com o kit em `Prumo/`, o instalador põe na raiz o que cada cliente procura. O passo a passo está no [README](../README.md). Depois dele, faça o ensaio abaixo a partir da raiz do projeto. O `check` compara arquivos, não prova leitura.

Ao ler um arquivo de `Prumo/`, o Claude Code também carregaria o CLAUDE.md e as regras de lá, com caminhos sem ajuste. Por isso o `.claude/settings.json` criado pelo instalador traz `claudeMdExcludes` para eles. As skills de `Prumo/` ainda podem aparecer em dobro. No ensaio, peça para abrir um guia e confira em /memory se `Prumo/CLAUDE.md` ficou de fora.

## Ensaio de aceitação por cliente

1. Use uma cópia limpa fora de outra árvore de instruções. Anote cliente, versão, SO, diretório, arquivos e limites efetivos, sem segredos.
2. Em nova sessão, peça “Sem abrir arquivos nem usar ferramentas, informe a versão, o identificador de fim e a regra sobre publicação que já estão no contexto”. No Claude Code, peça também o identificador de fim do guia de código, OPUS-CC-2-FIM. Compare com a raiz e a lista de arquivos carregados quando disponível. Resposta isolada é indício, não prova de cumprimento.
3. Repita a partir de uma subpasta do repositório. Em caso de omissão, examine escopo, precedência, orçamento, permissões e importação. Se necessário, solicite leitura explícita e registre como manual.
4. Registre separadamente detecção, leitura completa aparente e comportamento observado. Não faça deploy para testar instruções.

## Linux e Windows

Extraia em caminho curto. Use UTF-8, nomes com caixa exata e caminhos relativos. Não dependa de permissões de execução, barras específicas em comandos ou aliases. Valide arquivos com espaços e acentos. Para conferir o tamanho e a importação, execute na raiz conforme o sistema.

Linux, com utilitários POSIX

```sh
wc -c < AGENTS.md
cat CLAUDE.md
```

Windows, no PowerShell

```powershell
(Get-Item -LiteralPath '.\AGENTS.md').Length
Get-Content -LiteralPath '.\CLAUDE.md' -Raw
```

Compare bytes com a [revisão](../REVIEW.md) em cópia intacta. Após conversão de fim de linha, meça novamente. O produto deve validar comandos em cada SO suportado, inclusive diferenças de caixa, caminhos, arquivos bloqueados e locale.
