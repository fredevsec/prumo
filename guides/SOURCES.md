# Fontes e decisões de revisão

A base foi consultada em 24/12/2026 UTC, na v1.7, e continua em uso. As consultas seguintes estão nas seções de atualização. Antes de implementar, confira a versão instalada, o plano e o ambiente reais. A seleção não certifica um fornecedor ou um produto.

## Instruções e sistemas

- [OpenAI · descoberta e precedência](https://learn.chatgpt.com/docs/agent-configuration/agents-md) e [Anthropic · memória, importação e configuração](https://code.claude.com/docs/en/memory) fundamentam o [ensaio dos clientes](CLIENTS.md).
- [Microsoft · nomes de arquivos](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file) orienta a checagem estática de caminhos. Ainda é preciso ensaio nativo.

## Pesquisa comparativa do próprio kit

| Referência pública observada | Utilidade | Limite e decisão |
|---|---|---|
| [GitHub Spec Kit v1.5.1](https://github.com/github/spec-kit/releases/tag/v1.5.1), commit abreviado 76b80b5, [MIT](https://github.com/github/spec-kit/blob/v1.5.1/LICENSE) | Referência para organizar trabalho guiado por especificações | Ferramentas de linha de comando acrescentariam dependências ao pacote. Estudar o processo, sem instalar |
| [MADR 4.0.0](https://github.com/adr/madr/releases/tag/4.0.0), commit abreviado 2475fe1, [MIT OR CC0-1.0](https://github.com/adr/madr/blob/4.0.0/LICENSE) | Comparação de registros de decisão em Markdown | Cobre a decisão arquitetural, não a entrega inteira. Manter um ADR resumido de autoria própria |
| Markdown próprio | Leitura offline, edição direta e ausência de runtime obrigatório | Exige disciplina para atualizar vínculos e evidências. Escolhido para esta revisão |

A comparação é de formatos. Até a v1.9.1, não houve incorporação de código ou templates de terceiros. Os identificadores curtos servem para leitura, não para fixar instalações. Atividade completa, último commit significativo, dependências transitivas, proveniência e vulnerabilidades dos projetos externos não foram auditados. Uma adoção futura requer a [ficha de pesquisa](../docs/RESEARCH.md). Consulte o [guia de licenças do GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) e registre avisos e obrigações antes de reutilizar conteúdo.

## Controles e operação

- GitHub · [proteção de branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), [fila de merge](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue), [uso seguro de Actions](https://docs.github.com/en/actions/reference/security/secure-use) e [proteções de ambiente](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments).
- Cloudflare Pages · [produção por branch](https://developers.cloudflare.com/pages/configuration/branch-build-controls/), [acesso aos previews](https://developers.cloudflare.com/pages/configuration/preview-deployments/) e [alvos de reversão](https://developers.cloudflare.com/pages/configuration/rollbacks/).
- VPS · [suporte do Ubuntu](https://ubuntu.com/about/release-cycle), [rede do Docker e firewall](https://docs.docker.com/engine/network/packet-filtering-firewalls/), [Contabo](https://contabo.com/en/vps/) e [Hostinger](https://www.hostinger.com/vps-hosting). Preços, regiões e contratabilidade devem ser comparados no momento da decisão.
- Risco · [OWASP ASVS](https://asvs.owasp.org/), [OWASP para aplicações com modelos de linguagem](https://owasp.org/www-project-top-10-for-large-language-model-applications/) e [texto oficial da LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm). Verifique a aplicabilidade e obrigações com o responsável de cada projeto.

## Atualização v1.8 · 24/12/2026 UTC

O [checklist de Cloudflare](../profiles/CLOUDFLARE.md) vincula cada controle às páginas oficiais consultadas de Pages, DNS, cache, TLS, WAF, limites de taxa, proteção da origem, Tunnel e Access. Os dois guias do GitHub sobre webhooks servem de exemplo específico. Antes de adotar um provedor diferente, consulte o contrato e as exigências de validação dele.

## Atualização v1.10 · 26/12/2026

O [SecureCodeAI](https://github.com/fredevsec/SecureCodeAI), commit `992e52add69cb5480d83d2660622be765a1d1e14`, licença MIT na origem, é o primeiro conteúdo de outro repositório incorporado ao kit. Ele pertence à mesma conta que mantém este kit. Entraram só textos: regras, guias, modelo de ameaças, duas skills e um agente, hoje sob a [licença do kit](https://github.com/fredevsec/prumo/blob/main/LICENSE). Projeto criado no mesmo dia da consulta, sem histórico de uso público. Por isso os textos foram lidos por inteiro e as fontes citadas foram conferidas, com o resultado na [revisão](../REVIEW.md). Para atualizar, compare o commit novo com este antes de copiar.
