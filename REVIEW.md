# Verificação do kit

## Edição v1.13 · 01/01/2027

- Guia de C#: 45 endereços citados, todos responderam 200. Versões e avisos comparados com os dados de lançamento da Microsoft.
- Revisão técnica por outro agente: 1 achado alto, 3 médios e 6 baixos, todos corrigidos e conferidos pelo mesmo agente numa segunda rodada. Ela trouxe 1 ponto baixo, também corrigido. O alto era uma proteção de CSRF que só marca a rota e não recusa JSON em API mínima.
- Exemplo de C# executado no .NET 11 e no .NET 10, com banco simulado. Dono errado, caminho com .., caminho absoluto, pasta vizinha e nome vazio foram recusados. Executado só em Linux: a recusa de : no Windows não foi testada.
- Exemplo de Objective-C da v1.12 compilado no Clang 23 com ARC, com substitutos no lugar do Foundation. Não compilado no Xcode nem executado.
- Caminhos das regras: 29 casos simulados sem falha e nenhuma regressão contra a v1.12. Em sessão real do Claude Code, com regras de corpo reduzido, entraram as esperadas em .c, .hpp, .lua, .sol, .m, .cs, .cshtml, .razor, .csproj e packages.lock.json, e nenhuma em .txt.
- Não verificado: o comportamento de CSRF foi confirmado por documentação, não por execução. Também não o efeito no código gerado.

## Edição v1.12 · 01/01/2027

- Guias de Go, Kotlin, Swift, Objective-C, Ruby, C e C++, Lua e Solidity: 231 endereços citados, todos responderam 200.
- Revisão técnica por outros dois agentes: 1 achado alto, 8 médios e 6 baixos, todos corrigidos. As correções não passaram por segunda revisão. O alto era o limite de instruções em Lua, que não vale para código compilado pelo JIT do LuaJIT.
- Exemplos executados: C (GCC 16.2, também com AddressSanitizer e UBSan), Swift 6.4.4, Lua 5.1 e 5.5. Entradas inválidas foram recusadas. Go compilado, com os casos de recusa executados e sem banco. Ruby 4.0 só carregado, sem Rails.
- Kotlin 2.5.0 e Solidity 0.8.30 só compilados, com substitutos no lugar do Ktor e da OpenZeppelin. Objective-C não compilado, por depender do macOS.
- Caminhos das regras: 22 casos sem falha e nenhuma regressão contra a v1.11, por simulação dos padrões. Não testado em sessão real do Claude Code.
- Não verificado: efeito no código gerado.

## Edição v1.11 · 31/12/2026

- Guias de PHP, Java, SQL e Dart: os 124 endereços citados responderam 200. As versões do PHP e do Spring Boot, as linhas do MySQL e do SQLite e três avisos de segurança foram comparados com a fonte uma segunda vez.
- Revisão técnica por outro agente: 1 achado alto, 4 médios e 2 baixos, todos corrigidos. As correções não passaram por segunda revisão. O alto era uma proteção de XML que não existe no Java 17 e no 21. Um ensaio no JDK 21 confirmou a falha e que disallow-doctype-decl recusa o arquivo.
- Exemplo de Java compilado no JDK 21. No SQLite, testados chave estrangeira desligada, CHECK com NULL e NOT IN com NULL.
- Exemplos de PHP, T-SQL e Dart não executados, por falta das ferramentas na máquina.
- Teste em sessão nova do Claude Code, com a v1.10.1 ligada a um projeto real: instruções, regra de dados, skills e agente presentes, regras com paths carregadas ao abrir arquivos e leitura de um .env fictício recusada. Não testados git push, chaves, secrets/ e Codex.
- Não verificado: efeito no código gerado.

## Edição v1.10.1 · 31/12/2026

- Caminhos das regras conferidos por simulação própria dos padrões, com casos que devem entrar e casos que não devem. Não foi o Claude Code em execução.
- A documentação consultada não diz se paths diferencia maiúsculas. Por isso os nomes mais comuns das regras de login e de IA foram escritos nas duas formas. Outras grafias podem escapar.
- Pela documentação, Read(.env) vale em qualquer subpasta e a exceção com ! é aceita. O bloqueio real ainda não foi testado.
- Revisão em contexto novo por outro agente: nenhum achado crítico ou alto, 2 médios e 2 baixos, todos corrigidos. As correções não passaram por segunda revisão. Não equivale a aprovação humana.
- Não verificado: carregamento em sessão nova e efeito no código gerado.

## Edição v1.10 · 26/12/2026

- SecureCodeAI: regras, guias, skills e agente lidos por inteiro, sem instrução hostil encontrada. Busca por caracteres invisíveis nos textos sem ocorrência.
- Dos 385 endereços citados nas regras e nos guias, 379 responderam 200. Seis páginas do RabbitMQ recusaram a consulta automática (403).
- Oito afirmações críticas comparadas com a página oficial (Node.js, Next.js, React, Python, Medusa, Kubernetes, senha da OWASP e suporte do Node.js), todas confirmadas. As demais não foram conferidas uma a uma.
- O instalador, os programas e os testes do SecureCodeAI não foram executados.
- Revisão em contexto novo por outro agente: nenhum achado crítico ou alto, 4 médios e 7 baixos, todos corrigidos. As correções não passaram por segunda revisão. Não equivale a aprovação humana.
- A regra de dados, sem paths, entrou sozinha ao trabalhar com arquivos do kit.
- Não verificado: carregamento das regras com paths e das skills em sessão nova e efeito no código gerado.

**AGENTS.md nesta edição** — 4111 bytes em UTF-8 com LF.

## Edição v1.9.1 · 26/12/2026

- Conferido em Windows 11: UTF-8, LF, tabelas, blocos de código, links relativos, sintaxe do .claude/settings.json e ausência de segredo ou dado pessoal aparente.
- Conferido o .gitignore com casos que devem ser ignorados e casos que devem seguir versionados.
- Carregamento observado no Claude Code: ao ler um arquivo do kit, a sessão recebeu CLAUDE.md, AGENTS.md e o guia de código completos. A partir da pasta acima, eles não entraram no início da sessão. Depois disso o guia recebeu ajustes de texto e o identificador de fim.
- Revisão em contexto novo por outro agente, com correções aplicadas. Não equivale a aprovação humana.
- Não verificado: sessão nova aberta na raiz do kit, bloqueio efetivo das regras do .claude/settings.json e ganho de qualidade no código. O login da linha de comando estava expirado. O link da LGPD não respondeu a duas consultas automáticas.

O CLAUDE.md mudou nesta edição e o guia de código do Claude agora carrega sempre. O AGENTS.md mantinha então o tamanho da v1.9.

## Edição v1.9 · histórico

Esta edição reúne orientações e roteiros para avaliação. A validação local cobre a estrutura do kit. O desempenho dos assistentes continua sem medição.

## O que foi conferido

- Base v1.8 verificada por SHA-256 e comparação com os 26 arquivos originais.
- Oito perfis, seis documentos de projeto, exemplos e importador CLAUDE.md preservados byte a byte.
- Os cinco novos guias e os dois documentos de avaliação são acessíveis por links relativos. O guia de cada cliente é consultado sob demanda.
- Verificação de UTF-8, LF, tabelas, caminhos relativos, ausência de colisões de caixa, referências internas e marcador final do AGENTS.md. Tamanho exato registrado abaixo.
- Casos inválidos introduzidos em memória para conferir detecção de link quebrado, importação errada, alteração do questionário, cenário ausente, duplicação por diferença de caixa e perda da instrução de autonomia.
- ZIP validado por CRC e extração em diretório temporário com espaço e acento. A versão anterior permanece separada.

## Limitações

Autorrevisão em Linux. Não houve ensaio de novas sessões do Codex ou Claude Code, execução em Windows nativo, comparação de custo ou qualidade entre modelos, publicação, migração de API ou alteração do esforço da sessão. Os oito casos em [cenários](evaluations/SCENARIOS.md) são entradas para uma avaliação futura.

**AGENTS.md na v1.9** — 3.940 bytes em UTF-8 com LF.
