---
paths:
  - "**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs,vue,svelte,astro,py,rs,go,java,kt,kts,swift,dart,cs,php,rb,c,h,cc,cpp,cxx,hh,hpp,hxx,m,mm,lua,sol}"
---
# Código correto

Conferido em 26/12/2026. Base: medidas de qualidade CISQ (CWE-1128) e documentação do ESLint, do typescript-eslint e do Ruff. Código confuso esconde falha, e erro engolido vira brecha.

Código novo ou refatoração: leia antes `guides/codigo/README.md` e o guia da linguagem.

## Erro e recurso
- Todo erro tem destino: trate, repasse ou registre. `catch` vazio e `except: pass` escondem a falha ([CWE-1069](https://cwe.mitre.org/data/definitions/1069.html)). Capture o tipo que você sabe tratar, não tudo. Em permissão, validação e dinheiro, registrar não basta: recuse.
- Nada de `return`, `break`, `continue` ou `throw` dentro de `finally`: apaga o erro e o retorno original ([ESLint](https://eslint.org/docs/latest/rules/no-unsafe-finally)).
- Arquivo, conexão, trava e transação fecham também no caminho de erro: `with`, `using`, `defer` ou `finally`. Transação com erro é desfeita (`rollback`), não só fechada.
- Confira o retorno que avisa falha: linhas alteradas, `ok`, código de saída ([CWE-252](https://cwe.mitre.org/data/definitions/252.html)).
- Chamada para fora tem tempo máximo. Repetição tem limite e só em operação que pode repetir.

## Assíncrono e concorrência
- Toda promessa é esperada, devolvida ou tem o erro tratado. `void promessa` só cala o aviso, não trata o erro ([typescript-eslint](https://typescript-eslint.io/rules/no-floating-promises/)).
- Não passe função `async` onde ninguém espera por ela, como em `forEach`. Promessa dentro de `if` é sempre verdadeira: `if (podeVer(id))` sem `await` libera todo mundo ([typescript-eslint](https://typescript-eslint.io/rules/no-misused-promises/)).
- Ler, decidir e gravar em passos separados permite corrida. Use transação, trava ou condição na própria gravação.

## Lógica
- Condição sempre verdadeira ou falsa, dois ramos iguais e comparação de um valor com ele mesmo são sinal de erro de cópia. Descubra a intenção antes de apagar.
- `switch` trata todos os casos, e o caso desconhecido é recusado. Passar de um `case` a outro só com o comentário `// falls through`, que o ESLint reconhece ([ESLint](https://eslint.org/docs/latest/rules/no-fallthrough)).
- Não compare decimal de ponto flutuante com igualdade ([CWE-1077](https://cwe.mitre.org/data/definitions/1077.html)). `NaN` nunca é igual a nada: use `Number.isNaN`.
- `sort()` do JavaScript ordena como texto: `[10, 9].sort()` não muda. Passe a função de comparação.
- Python: valor padrão nunca é lista ou dicionário, porque é o mesmo em toda chamada. Data sempre com fuso, `datetime.now(timezone.utc)` ([Ruff](https://docs.astral.sh/ruff/rules/)).
- `assert` do Python não protege nada: some com `python -O`. Permissão e validação usam `if` e exceção.
- Teste os limites: vazio, nulo, zero, negativo, um a mais, um a menos, repetido.

## Clareza
- Uma função faz uma coisa. Muitos desvios aninhados pedem retorno cedo ou divisão. Referência: complexidade ciclomática até 20, padrão do [ESLint](https://eslint.org/docs/latest/rules/complexity). Em login, permissão e dinheiro, bem menos.
- Regra de segurança fica em um lugar só. Cópia faz a correção chegar a uma e esquecer a outra ([CWE-1041](https://cwe.mitre.org/data/definitions/1041.html)).
- Apague código morto, comentado e import sem uso. O histórico guarda.
- Nome diz o que é e a unidade: `valorCentavos`, `esperaMs`. Não reaproveite o nome de uma variável de fora.
- Não divida, renomeie nem limpe código fora do pedido. Aponte e deixe a pessoa decidir.

## Teste
- Teste sem conferência não prova nada. Veja o teste falhar sem a correção antes de confiar nele.
- Não pule nem apague teste para passar. Cobertura mostra o que não rodou, não que está certo.

## Ferramentas
- Use o analisador que o projeto já tem, com as regras que ele define. Projeto sem nenhum: proponha ESLint com typescript-eslint (regras com tipo), Ruff ou Clippy, em versão fixa. Dependência nova segue `entrega.md`.
- Aviso é pista: leia o código e corrija a causa. Não desligue a regra nem use `eslint-disable` ou `noqa` sem motivo escrito e autorização da pessoa.
- **SonarQube:** se o projeto usa, respeite o portão de qualidade. Não mude a configuração nem marque achado como falso positivo para passar.
- Resultado do SonarQube: só leia com a pessoa autorizando, e pelo servidor MCP oficial, que a Sonar declara [permitido](https://docs.sonarsource.com/sonarqube-mcp-server/about-the-mcp-server). A [licença](https://www.sonarsource.com/license/ssal/) dos analisadores restringe IA de fora do produto, então API, tela ou arquivo exportado só depois de a pessoa confirmar que pode.
