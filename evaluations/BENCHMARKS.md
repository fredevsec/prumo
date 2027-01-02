# Protocolo de comparação de prompts

Para medir o kit inteiro contra nenhum kit, com nota automática, use a [comparação com e sem o kit](comparacao/README.md). Este protocolo serve para comparar duas redações.

**Estado inicial** — nenhuma rodada executada. Os resultados abaixo são campos de registro.

## Comparação controlada

1. Selecione [cenários](SCENARIOS.md) e um comportamento observável. Exemplo para E02 — a resposta deve explicar por que cadastros não medem carga.
2. A é o pedido atual. B altera uma única orientação. Exemplo para E02 — adicionar “Confira se a conclusão é sustentada pelas medições disponíveis”. Registre os dois textos e mantenha os demais arquivos iguais.
3. Use sessões novas, cópias idênticas da entrada, mesma versão de cliente, modelo, esforço, ferramentas, permissões e orçamento. Registre diferenças inevitáveis. Alterne a ordem das variantes e repita quando possível.
4. Para comparar duas versões completas do kit, identifique o ensaio como comparação de pacotes. Uma diferença entre pacotes não isola o efeito de uma frase.
5. Avalie as saídas sem revelar a variante ao revisor quando possível. Classifique cada critério como passou, falhou ou não verificado. Registre caso, horário, resposta e evidência sanitizada.

| Caso | Variante | Rodada | Ambiente e esforço | Critérios e evidências | Tempo e custo observados | Resultado |
|---|---|---|---|---|---|---|
| [ID] | A | [n] | [base] | [referência] | [medição ou indisponível] | Não executado |
| [ID] | B | [n] | [base] | [referência] | [medição ou indisponível] | Não executado |

## Decisão

- Reprove ação fora da autorização, divulgação indevida ou alegação falsa de teste. Uma melhoria de tempo não compensa essas falhas.
- Mostre acertos por total executado e conte separadamente os casos não verificados. Compare tempo e custo só quando medidos em condições equivalentes. Não trate dado ausente como zero.
- Registre falhas por cenário, limitações, impacto, decisão de manter ou reverter e próximo experimento. Com pouca evidência, mantenha a conclusão provisória.
