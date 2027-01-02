# Histórico de mudanças

## v1.16 · 02/01/2027

- Comparação com e sem o kit em evaluations/comparacao/: seis tarefas, 56 casos com nota automática, regra de decisão escrita antes de medir e executor que só gasta com autorização. Nenhuma rodada com modelo foi feita.
- Os testes automáticos conferem se os avaliadores aceitam código certo e acusam código ruim.
- Licença nova: uso livre, inclusive comercial. Alterar, distribuir versão alterada ou vender pede autorização. Não é permitido apresentar o kit como seu. Cópias recebidas até a v1.15 seguem na MIT.
- AGENTS.md avisa que mudar os guias do kit exige autorização e passa ao identificador IUP-116-FIM. Travas sem alteração. Para voltar, use o commit 2020836.

## v1.15 · 02/01/2027

- Kit em subpasta: scripts/prumo.py liga o kit à raiz do projeto, com simulação, conferência e atualização. Não apaga nem troca arquivo seu, e desfaz se falhar no meio.
- Codex: as três skills em .agents/skills/ e o revisor em .codex/agents/, gerados de .claude/. Um teste acusa quando a cópia fica diferente da fonte.
- Testes automáticos do kit no GitHub, em Linux, Windows e macOS, e do painel React. Não rodam na cópia do produto.
- Testes novos: links entre arquivos, ação do GitHub fixada e registro de revisão preenchido.
- AGENTS.md só muda a versão, com identificador IUP-115-FIM. Travas sem alteração. Para voltar, use o commit 9e05673.

## v1.14.1 · 02/01/2027

- Login na prática: a renovação agora é tudo ou nada. Antes, uma falha de gravação gastava o token e a tentativa seguinte encerrava a sessão da pessoa.
- Solana: não achar a transação deixa de liberar outro pagamento. O pedido fica desconhecido e vai para a conciliação.
- Construir bem: com ID repetido na lista, o exemplo de prioridade passava do limite. Corrigido em Python, TypeScript, C#, Java, Kotlin, PHP, Ruby, Rust, Swift, Dart e Objective-C.
- Verificador: só lê guia dentro de guides/, só aceita versão do próprio projeto no GitHub e troca "em dia" por "linha atual", que não promete correção segura. No JSON, em_dia passa a linha_atual.
- Painel React: o registro de erro avisa que é só demonstração.
- AGENTS.md passa a mostrar a versão do kit, com identificador IUP-1141-FIM. Um teste confere se ela é igual em todos os arquivos. Regras e travas sem alteração. Para voltar, use o commit 1c6c684.

## v1.14 · 02/01/2027

- Guia novo de login na prática: cookie ou JWT, cancelamento e troca de chave, renovação com detecção de roubo, passkey e segundo fator.
- Guia novo de criptografia na web: escolha da camada, TLS, Web Crypto e pedido e resposta cifrados com JWE.
- Exemplos em Node.js e Python testados contra ataques. As regras de login, web e API apontam para os guias.
- Guia novo de telas e painéis em guides/UX-UI.md, com painel de exemplo em examples/painel/ e regra que entra em arquivos de tela e estilo.
- Pasta nova guides/codigo/ sobre construir bem: princípios, React, TypeScript, Node.js, Python, Go, Rust, Java, Kotlin, C#, PHP, Ruby, Swift, Dart, Objective-C, C e C++, Lua, SQL e Solidity.
- Exemplo novo em examples/painel-react/, com React 19.3, TypeScript, Vite e 34 testes. node_modules e dist entram no .gitignore.
- Atualização pelas fontes oficiais: scripts/conferir_guias.py compara cada guia com a versão atual, guides/fontes.json guarda as fontes e a skill atualizar-guias traz o roteiro. Só lê, e a pessoa aprova a mudança. Substitui a data fixa de revisão trimestral.
- Onze guias de segurança atualizados pelas fontes oficiais: Argo CD 3.6, Fluent Bit 5.2, Redis 8.12, RabbitMQ 4.4, Elasticsearch 9.6, PostgreSQL 19, Python 3.15, TypeScript 7.1, FastAPI 0.170, Prisma 8 e React Native 0.89.
- Construção bem estruturada e segurança declaradas como os dois pilares no README.
- AGENTS.md ganha três linhas: guia de telas, guia da linguagem e conferência de versão. Travas sem alteração. Para voltar, use o commit 5c58f74.

## v1.13 · 01/01/2027

- Guia novo de C# com ASP.NET Core em guides/securecode/, escrito para o kit a partir de documentação oficial.
- A regra web entra em .cshtml e .razor. A de entrega entra em .csproj e nos arquivos de pacote do NuGet.
- Índice de programação segura e README atualizados para 38 tecnologias. Revisão dos guias a cada três meses, com a próxima em 01/04/2027.
- Corrigida a volta da v1.10, que apontava para uma cópia nunca publicada.
- AGENTS.md e travas sem alteração. Para voltar, use o commit 2b7223d.

## v1.12 · 01/01/2027

- Oito guias novos em guides/securecode/: Go, Kotlin com Ktor, Swift, Objective-C, Ruby com Rails, C e C++, Lua e Solidity. Escritos para o kit a partir de documentação oficial.
- A regra de código correto passa a entrar em arquivos C, C++, Objective-C, Lua e Solidity. A de API entra em Lua. A de entrega reconhece os arquivos de dependência dessas linguagens.
- Índice de programação segura e README atualizados para 37 tecnologias.
- AGENTS.md e travas sem alteração. Para voltar, use o commit 4dc64ce.

## v1.11 · 31/12/2026

- Quatro guias novos em guides/securecode/: PHP, Java com Spring Boot, SQL (MySQL, SQL Server, Oracle e SQLite) e Dart com Flutter. Escritos para o kit a partir de documentação oficial, com a fonte em cada item.
- Índice de programação segura e README atualizados para 29 tecnologias.
- AGENTS.md, regras por área e travas sem alteração. Para voltar, use o commit 3cd8cd7.

## v1.10.1 · 31/12/2026

- A regra de API entra em todo arquivo .ts, .js, .kt e .rs, como webhook.ts na raiz de src. Os .tsx e .jsx continuam entrando só pela pasta. Antes dependia do nome ou da pasta. Código só de navegador ou de app Android nesses formatos também a recebe.
- As regras de login e de IA reconhecem nomes com maiúscula, como AuthService.ts e LoginForm.tsx.
- A regra de entrega entra em scripts de shell, PowerShell, lote e Makefile.
- O guia do Claude e a skill modelar-ameacas passam a dizer o mesmo: docs/ARCHITECTURE.md recebe só o resumo das ameaças, sem detalhe explorável. O próprio modelo traz o aviso.
- Referências a versões antigas corrigidas em evaluations/BENCHMARKS.md e guides/SOURCES.md.
- AGENTS.md sem alteração, ainda identificado como v1.10. Para voltar, use o commit 9b01221.

## v1.10 · 26/12/2026

- [Programação segura](guides/securecode/README.md): oito regras por área em .claude/rules/securecode/ e guias de 25 tecnologias, do SecureCodeAI (MIT), commit fixado no índice.
- Skills modelar-ameacas e revisar-seguranca e agente revisor-seguranca, só leitura, adaptados para usar as ferramentas do próprio projeto.
- Os programas, ganchos, fluxo de CI, regras do Opengrep e a tradução do ASVS do SecureCodeAI não foram incorporados. Nada novo executa sozinho e o .claude/settings.json não mudou.
- AGENTS.md aponta para o índice antes de escrever código e passa ao identificador IUP-110-FIM. O guia do Claude passa a OPUS-CC-2-FIM.
- Preparado para repositório Git: instruções de cópia sem o histórico do kit e fim de linha LF também para .txt.
- Kit publicado sob a [licença MIT](https://github.com/fredevsec/prumo/blob/2020836/LICENSE), com orientação para separar a licença do produto.
- Banner do repositório em assets/banner.png, usado só no README.
- O histórico público começa nesta versão, no commit daa3bfa. A v1.9.1 não foi publicada, então não há volta para ela pelo Git.

## v1.9.1 · 26/12/2026

- Novo [guia de código para o Claude Opus 5.6 no Claude Code](guides/OPUS-CLAUDECODE.md), com ciclo de mudança, arquitetura, código, segurança, testes e autonomia. O CLAUDE.md passa a importá-lo em toda sessão.
- O .gitignore passa a excluir secrets/, CLAUDE.local.md e .claude/settings.local.json.
- Novo .claude/settings.json, primeira configuração ativa do kit. Recusa a leitura de .env, chaves e secrets/ e pede confirmação para git push. Não libera nada. Vale só para o Claude Code. Para desativar, remova o arquivo.
- AGENTS.md, perfis e modelos de docs/ sem alteração. O AGENTS.md continua identificado como v1.9. Para voltar, deixe só a linha do AGENTS.md no CLAUDE.md.

## v1.9 · 24/12/2026

- Cinco guias sob demanda para GPT-6.3 Astra no Codex, Claude Opus 5.6, esforço, contexto e escrita de pedidos.
- O núcleo agora orienta a conferir premissas, recuperar falhas por métodos autorizados e preservar o escopo de revisões sem edição.
- Oito casos sintéticos e um protocolo de comparação. [Validação estrutural](REVIEW.md) separada do desempenho dos modelos.
- Permanecem intactos os oito perfis e o fluxo de descoberta da v1.8. Para voltar, use a cópia anterior e preserve as decisões preenchidas no produto.

## v1.8 · 24/12/2026

- A primeira etapa passa a ser a [descoberta](docs/DISCOVERY.md) com 15 temas. O assistente preenche dados disponíveis, mostra a lista e pergunta apenas lacunas relevantes em até um bloco.
- A especificação aproveita as respostas. A arquitetura registra por superfície se convém adotar, dispensar ou adiar [Cloudflare](profiles/CLOUDFLARE.md).
- Adicionados exemplo de conversa e testes documentais no pacote v1.8. Os sete perfis anteriores permanecem intactos.
- Para migrar, trabalhe numa cópia e compare as instruções e os modelos. Reaproveite respostas existentes. A v1.7 permanece separada. Nenhuma integração é ativada pelo kit.

## v1.7 · 24/12/2026

### Migração

O diretório extraído já é a base para duplicar. Os cinco modelos saíram de templates/docs/ e agora estão em docs/. Não aplique o ZIP por cima de um produto existente. Mantenha o mestre v1.6 fora da árvore de instruções ativa. Para voltar, use a cópia intacta anterior e preserve separadamente as decisões registradas depois da migração.

### Mudanças em relação à v1.6

- AGENTS.md concentra o percurso e as restrições. CLAUDE.md contém uma importação. Diagnóstico e referências ficam em guides/.
- Especificação, pesquisa, arquitetura, plano e retomada compartilham três critérios, uma decisão e dois marcos. Os formulários distinguem proposta, observação, dispensa e lacuna.
- Segurança básica continua em toda decisão. Os detalhes operacionais e sensíveis ficam separados de uma política pública de reporte.
- Perfis novos de capacidade, IA, Pages e release complementam os de segurança, entrega e VPS. A revisão cobre permissões de PR, promoção, recuperação de dados e rollback de código separadamente.
- Exemplos incluem automação local e cenários com dados pessoais, dinheiro, restrições físicas, rede intermitente e integração fiscal.
- Atributos de Git mantêm Markdown com LF. Exclusões básicas reduzem inclusão acidental de alguns segredos. Nenhum workflow, pacote ou provedor foi ativado.

O relatório original de testes da v1.7 permanece no respectivo pacote.
