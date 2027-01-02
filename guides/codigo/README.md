# Como construir bem · índice

Abra este índice e o guia da linguagem antes de escrever código novo. Segurança fica em [programação segura](../securecode/README.md) e vale junto. Em conflito, vale o `AGENTS.md`, depois o texto mais restritivo. O padrão que o projeto já usa vence a preferência destes guias.

| Linguagem | Guia |
|---|---|
| Tela web | [React](react.md), com [painel de exemplo](../../examples/painel-react/README.md), e [telas e painéis](../UX-UI.md) |
| JavaScript | [TypeScript](typescript.md), [Node.js](nodejs.md) |
| Serviço e automação | [Python](python.md), [Go](go.md), [Rust](rust.md), [Java](java.md), [Kotlin](kotlin.md), [C#](csharp.md), [PHP](php.md), [Ruby](ruby.md) |
| Aplicativo | [Swift](swift.md), [Dart e Flutter](dart.md), [Objective-C](objective-c.md), Kotlin |
| Sistema e embutido | [C e C++](c-cpp.md), [Lua](lua.md) |
| Dado e contrato | [SQL](sql.md), [Solidity](solidity.md) |

Versão mais nova que a do guia? Rode `python scripts/conferir_guias.py` e siga a [atualização](../../.claude/skills/atualizar-guias/SKILL.md).

## Antes de escrever

1. Diga em uma frase o que muda para quem usa e como vai provar.
2. Leia o código vizinho. Siga nome, pasta, erro e teste que já existem.
3. Procure o que já resolve: no projeto, na linguagem, na biblioteca padrão. Dependência nova é a última opção.
4. Faça o menor caminho completo primeiro, da entrada ao resultado, com teste. Depois amplie.

## Três camadas, em qualquer linguagem

- **Borda:** recebe texto, arquivo, rede ou banco. Confere formato, limite e ID repetido uma vez e entrega um tipo confiável.
- **Regra:** decide e calcula com esse tipo. Não conhece rede, banco, relógio nem tela. Recebe o que precisa como argumento.
- **Montagem:** liga as duas, abre e fecha recurso, lê configuração.

Não crie camada vazia. Programa de cem linhas cabe num arquivo, desde que a regra seja função separada.

## Qualidade que se vê na leitura

- **Nome** diz o papel no negócio. `carrosLivres` explica, `data2` não.
- **Função** faz uma coisa num só nível de detalhe. Saia cedo no caso de recusa e deixe o caminho principal sem recuo.
- **Estado impossível não compila.** Prefira um tipo com casos a vários booleanos.
- **Dado não muda por baixo.** Devolva valor novo. Se precisar alterar, faça isso num lugar só.
- **Comentário** conta o motivo. O quê já está no código.
- **Repetição** só vira função quando as cópias mudam pelo mesmo motivo. Abstração errada custa mais que três linhas iguais.
- **Configuração e ponto de extensão** só quando existir o segundo uso.

## Erro

- Separe **recusa esperada** (não achou, limite, formato) de **defeito** (código errado, serviço fora). A primeira faz parte do contrato e quem chama trata. A segunda sobe até a borda, vai para o registro e vira aviso neutro.
- Não engula erro. Ao repassar, some o contexto e guarde a causa.
- Mensagem para pessoa diz o que houve e o que fazer. Detalhe interno fica no registro.

## Concorrência e recurso

- Toda espera externa tem prazo e pode ser cancelada.
- Trabalho paralelo tem limite. Quem inicia também espera terminar.
- Repetir só o que é seguro repetir, com intervalo crescente e número máximo.
- Abriu, fecha no mesmo lugar, inclusive no caminho de erro.

## Teste

- Regra: caso normal, limite, recusa. Borda: entrada hostil. Montagem: poucos testes de ponta a ponta.
- Teste o comportamento, não a implementação. O nome do teste diz a regra.
- Relógio, sorteio e rede entram por argumento, para o teste controlar.
- Corrigiu defeito: primeiro o teste que falha, depois a correção.

## O exercício comum

Os guias de linguagem resolvem o mesmo caso com os recursos de cada uma: ler um carro vindo de fora, priorizar o conserto com limite de equipes e recusar com motivo próprio. A lista recebida não muda, menos em C, SQL e Solidity, que guardam o estado. Node.js trata de paralelismo com limite. Os exemplos foram executados, menos o de Objective-C. O registro está na [revisão](../../REVIEW.md).

## Sinais de código feito no automático

- Comentário que repete a linha, ou nome genérico como `handleData`, `utils`, `Manager`.
- `try` em volta de tudo, que registra e segue como se nada fosse.
- Valor padrão que esconde falha, como lista vazia quando o banco caiu.
- Interface com uma implementação só, fábrica para um objeto, opção que ninguém usa.
- Função inventada de biblioteca. Confira na versão instalada.
- Teste que só confirma que a simulação foi chamada.
- Mistura de estilos no mesmo arquivo.

## Antes de entregar

- [ ] Formatador, análise estática, testes e build sem aviso
- [ ] Recusas e falhas testadas, não só o caminho feliz
- [ ] Nada sobrando: código morto, opção sem uso, dependência sem uso
- [ ] Diff relido como se fosse de outra pessoa
- [ ] Dito o que não foi testado
