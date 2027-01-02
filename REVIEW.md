# Verificação do kit

## Edição v1.16 · 02/01/2027

- Nenhuma sessão com modelo foi feita na comparação. Ganho do kit continua sem medição.
- Avaliadores: 22 testes, no Windows com Python 3.13 e Node.js 26. Código certo passa nos 56 casos. Código ingênuo falha em todos os de segurança e qualidade. Soluções certas escritas de outro jeito também passam.
- Isolamento medido no Claude Code 2.1.325, sem resposta do modelo: sem o kit, nenhuma instrução carregada. Com o kit, só as quatro dele. Antes da correção, o CLAUDE.md pessoal entrava nas duas condições.
- Revisão por outro agente: 5 achados altos, 6 médios e 9 baixos, todos corrigidos e testados onde dava, sem segunda revisão. Os altos: SQLite gravava fora da avaliação, limite da conta virava nota zero, prazo esgotado era sorteado de novo, a regra acusava piora por acaso e soluções certas eram reprovadas.
- Não verificado: se o modelo consegue ler fora da pasta da tarefa, o formato da resposta quando o limite chega no meio e o gasto real por sessão. A primeira rodada serve para isso.
- Os testes automáticos da v1.15 passaram no GitHub em Linux com Python 3.9 e 3.15, Windows e macOS. Os da v1.16 falharam no primeiro envio, porque o executor quebrava sem o Claude Code instalado. Foi corrigido, com teste.
- Licença própria, sem revisão de advogado. Revisão por outro agente: nenhum achado alto, 3 médios e 7 baixos. Os do texto foram corrigidos. O conteúdo até a v1.15 segue disponível sob a MIT no histórico. O histórico do kit e do SecureCodeAI tem um único autor, fredevsec.

**AGENTS.md nesta edição** — 4682 bytes em UTF-8 com LF.

## Edição v1.15 · 02/01/2027

- Instalador: 33 testes, no Windows com Python 3.13. Preserva AGENTS.md, CLAUDE.md, .env, docs/, .git e settings.json que já existem, com o fim de linha original. Recusa atalho, pasta fora do projeto, marca quebrada, registro adulterado, arquivo protegido e cópia incompleta do kit. Falha na gravação desfaz tudo, ou diz o que não voltou.
- Vinte e nove defeitos postos de propósito no instalador foram pegos. Um deles só depois de um teste novo.
- Claude Code 2.1.325 em projeto fictício, com espaço e acento no caminho e o kit em Prumo/: ao abrir a sessão carregou CLAUDE.md, AGENTS.md, guia de código e regra de dados, medido pelo gancho InstructionsLoaded. Listou as três skills e o revisor. O login da linha de comando estava vencido, então não foram testados: resposta do modelo, regra por caminho de arquivo, uso das skills, recusa do .env e efeito de claudeMdExcludes ao ler um guia.
- Codex não testado: não há cliente nesta máquina. Formato e pastas seguem a documentação oficial. O TOML do agente foi lido sem erro.
- Testes automáticos do GitHub: os comandos do painel React passaram aqui, com 34 testes e nenhuma vulnerabilidade conhecida. O fluxo ainda não rodou no GitHub. Linux, macOS, Python 3.9 e 3.15 dependem dele.
- Revisão por outro agente: nenhum achado alto, 5 médios e 7 baixos, todos corrigidos. Na segunda rodada ele confirmou os 12 e achou 1 médio e 4 baixos criados pelas correções, também corrigidos e testados, sem terceira rodada. O médio: projeto e kit com o mesmo nome de pasta fariam o Claude Code ignorar também as instruções da raiz. Agora o instalador recusa.

**AGENTS.md nesta edição** — 4639 bytes em UTF-8 com LF.

## Edição v1.14.1 · 02/01/2027

- Correções de um plano de auditoria externa, item por item. Cada defeito foi reproduzido antes, menos o de Solana, conferido por leitura.
- Renovação de sessão no Node.js 26 com SQLite: falha ao gravar, processo morto antes do COMMIT e banco ocupado não gastam o token. Reuso, 8 processos ao mesmo tempo e saída simultânea encerram a sessão, e nenhum sucessor continua valendo. Só testado em SQLite, com espera de 5 segundos.
- Limite com ID repetido: executado em Python 3.13, TypeScript 7.1, Java 21, Kotlin 2.5, PHP 8.3, Ruby 4.0, .NET 10 e 11, Rust 1.101, Swift 6.4 e Dart 3.9. Em Python, Ruby, C#, Rust, Swift e Dart, o código antigo falha no caso de ID repetido. Objective-C mudou e não foi compilado nem executado. C#, Rust, Swift e Dart rodaram em serviço público, só com os exemplos dos guias.
- Verificador: 28 testes, no Windows com Python 3.13. Nove defeitos postos de propósito foram pegos. Rodada real com 61 guias na linha atual. Não testado em Linux nem macOS.
- Revisão por outro agente: nenhum achado alto, 4 médios e 5 baixos, todos corrigidos e testados onde dava, sem segunda revisão. Um médio era defeito da própria correção: em PHP, lista filtrada priorizava o carro errado.
- Solana não foi testada em rede. O painel React manteve os 34 testes.

**AGENTS.md nesta edição** — 4642 bytes em UTF-8 com LF.

## Edição v1.14 · 02/01/2027

- Guias de login na prática e criptografia na web: 32 endereços citados, todos responderam 200.
- Revisão adversária por outro agente, com provas próprias: nenhum achado alto, 3 médios e 9 baixos, todos corrigidos. Os médios eram limites que o guia não contava: quem vê o cookie faz pedido próprio, a query string ficava fora da cifra e o vazamento da chave privada abre também as respostas. As correções foram testadas de novo, mas não passaram por segunda revisão.
- Exemplos executados no Node.js 26 com jose 6.3.1 e no Python 3.13 com PyJWT 2.13. Foram recusados tokens falsos, vencidos ou de outro tipo, pedidos adulterados, repetidos ou de outra pessoa e respostas trocadas.
- Renovação com 8 processos ao mesmo tempo sobre SQLite: só um renovou e a sessão foi encerrada.
- Pedido, resposta e registro cifrados testados também num navegador Chromium, em localhost.
- Guia de telas e painéis: 24 endereços citados, todos responderam 200. O painel de exemplo foi aberto no Chromium em 320, 375, 768 e 1280px, nos estados normal, carregando, vazio e erro. Sem rolagem lateral, texto cortado nem erro no console. Menor contraste de texto medido: 6,54 para 1, em claro e escuro.
- Revisão do guia e do painel por outro agente: nenhum achado alto, 6 médios e 8 baixos, todos corrigidos e testados de novo, sem segunda revisão. Os médios mostraram a falta quase invisível no celular, a tabela abrindo por quem não era problema e a ordenação ausente em tela estreita.
- Não verificado no painel: leitor de tela, Safari, Firefox, aparelho real, pessoas usando e o efeito do guia em telas geradas.
- Guias de construção: 18 guias com exemplo. Executados com teste de recusa em Node.js 26, Python 3.13 e 3.15, Go 1.26 e 1.27, Rust 1.100 e 1.101, Java 21 e 27, Kotlin 2.5, .NET 10 e 11, PHP 8.3, Ruby 3.4 e 4.0, Swift 6.4, Dart 3.9, GCC 16 e Clang 23 com sanitizadores, Lua 5.4 e 5.5, PostgreSQL 19 em PGlite e Solidity 0.8.39 e 0.9.0. Objective-C só teve sintaxe e tipos conferidos.
- Painel em React: 34 testes, análise com tipos, build e instalação do zero, sem vulnerabilidade conhecida. Sete defeitos postos de propósito foram pegos pelos testes. Aberto no Chromium a 320, 375 e 1280px, sem rolagem lateral.
- Revisão dos guias e do painel por outro agente: 1 achado alto, 10 médios e 13 baixos, todos corrigidos e testados de novo, sem segunda revisão. O alto: dois cliques seguidos no mesmo carro podiam deixar a tela diferente do servidor.
- Verificador de versões: 23 testes, incluindo desvio para outro site, resposta gigante, cortada ou gotejada, versão falsa e mapa adulterado. Vinte e um defeitos postos de propósito foram pegos. Revisão por outro agente: 3 achados altos, 8 médios e 5 baixos, todos corrigidos e testados, sem segunda revisão. Os altos: resposta malformada derrubava o relatório, resposta cortada podia virar falso em dia, e dois guias de linhas encerradas constavam como atuais. Só rodou em Python 3.13 no Windows. Na rodada de 02/01/2027 consultou todas as fontes e apontou 11 guias de segurança atrasados, atualizados no mesmo dia: Argo CD 3.6, Fluent Bit 5.2, Redis 8.12, RabbitMQ 4.4, Elasticsearch 9.6, PostgreSQL 19, Python 3.15, TypeScript 7.1, FastAPI 0.170, Prisma 8 e React Native 0.89
- Os 11 guias: rodaram os exemplos de PostgreSQL 19, TypeScript 7.1, React Native (só a função), FastAPI (na 0.168, porque a 0.170 tinha 2 dias) e Python (na 3.13). Redis, RabbitMQ e Elasticsearch passaram só na conferência de tipos. Argo CD e Fluent Bit, só no formato do YAML. O Prisma 8 não foi executado, por ter 11 dias. Revisão por outro agente: nenhum achado alto, 7 médios e 12 baixos, todos corrigidos, sem segunda revisão
- Não verificado nos guias de construção: fila do SQL entre duas conexões, PHP 8.4 a 8.6, Ruby 4.1, Dart acima da 3.9 e o efeito no código gerado.
- Não verificado: Redis, outros navegadores, servidor atrás de CDN, passkey, DPoP e SAML, que estão só em texto. Também não o efeito no código gerado.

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
