# Claude Opus 5.6 · escolher o contexto certo

A [orientação da Anthropic para o Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) trata de aplicações que fazem chamadas diretas à API. Claude Code prepara as próprias solicitações. No kit, o CLAUDE.md importa o AGENTS.md e o [guia de código](OPUS-CLAUDECODE.md), que reúne as práticas de programação. Este arquivo trata só de ajuste do pedido e de uso da API. Confirme o carregamento no [roteiro de clientes](CLIENTS.md).

## Para trabalhar no Claude Code

- Mantenha as instruções que já funcionam. Identifique um sintoma reproduzível antes de alterar o pedido.
- Para tarefas longas, peça uma breve indicação do plano e atualizações quando um achado afetar uma decisão. Separe operações locais reversíveis das que exigem autorização.
- Se o texto ficou curto demais, especifique o público, as questões que devem ser respondidas e as evidências desejadas. Para cálculos, peça unidades e uma conferência reproduzível.
- Para UI, indique tarefa da pessoa, dispositivos, estados, acessibilidade e como inspecionar a tela. Registre as limitações de teste.

## Apenas para uma aplicação que usa a API diretamente

O guia sugere começar com esforço médio e comparar alternativas conforme a tarefa. Limite de saída, streaming, cache e compactação pertencem à integração. Confirme a versão e o orçamento antes de mudar qualquer parâmetro. A recomendação de estreitar pesquisas em certas tarefas documentais tem ressalvas explícitas para programação. Não a transforme em limite universal de leitura do repositório.

Use os [mesmos cenários](../evaluations/SCENARIOS.md) para avaliar resultados. Nomes semelhantes de esforço em fornecedores diferentes não garantem o mesmo custo ou profundidade.
