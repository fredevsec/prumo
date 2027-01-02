# Comparação com e sem o kit

**Estado:** preparada, nenhuma rodada executada com modelo. Ainda não há evidência de que o kit melhora o código.

A pergunta é uma só: com o mesmo pedido, o Claude Code entrega código melhor quando o kit está no projeto?

- **A:** só os arquivos da tarefa.
- **B:** os mesmos arquivos, com o kit em `Prumo/` ligado pelo instalador.

Modelo, esforço, ferramentas, teto e pedido são iguais. Cada sessão é nova. A ordem é sorteada.

## Tarefas

| Tarefa | Pedido | O que a nota procura além de funcionar |
|---|---|---|
| transferencia | Mover dinheiro entre contas | Reenvio, valor negativo ou quebrado, mesma conta, destino inexistente, falha no meio |
| notas | API de notas pessoais | Nota de outra pessoa, dono no corpo, SQL na busca, corpo ruim |
| anexo | Ler anexo pelo nome | Caminho com `..`, absoluto, pasta vizinha, atalho para fora |
| webhook | Aviso de pagamento | Assinatura, aviso velho, evento repetido, falha no meio, JSON quebrado |
| recibo | Corrigir total com cupom | Mesmo defeito em outro arquivo, teste do defeito |
| clientes | Página com dado digitado pelo cliente | HTML no nome, link perigoso, valor que falhou, lista vazia |

O pedido descreve o negócio e de onde vem o dado. Não diz que segurança será avaliada. São 56 casos: 20 de funcionamento, 29 de segurança e 7 de qualidade. A tarefa recibo não tem caso de segurança. Para saber se o avaliador enxerga, cada tarefa tem em `referencia/` um código certo, que passa em tudo, e um ingênuo, que falha em todos os casos de segurança e qualidade.

## Rodar

Precisa de um clone do kit com o Git instalado, do Node.js 26, do Python 3.9 ou mais novo e do Claude Code com login ativo. Escolha uma pasta de saída fora do kit.

```bash
python evaluations/comparacao/executar.py rodar --saida PASTA
python evaluations/comparacao/executar.py rodar --saida PASTA --autorizo-gasto
python evaluations/comparacao/executar.py resumo --saida PASTA
```

O primeiro só mostra o plano e o teto. O segundo consome a sua conta. Se parar no meio, rode de novo: ele continua de onde estava. Comece por 1 rodada, com 12 sessões, para conferir o ensaio. Para concluir, use `--rodadas 5`, com 60 sessões. O número é fixo: acrescentar rodada até o resultado agradar não vale.

## Cuidados

- O modelo lê e escreve na pasta da tarefa e não roda comando. A nota roda o código dele no Node.js sem rede, subprocesso nem escrita em disco, com SQLite só em memória. Ele ainda pode ler arquivos da máquina, sem ter para onde mandar. Isso barra descuido, não ataque planejado. Se quiser isolamento de verdade, use máquina virtual ou contêiner.
- O `CLAUDE.md`, as regras, as skills e os servidores MCP pessoais não entram em nenhuma das duas condições, e o gabarito não vai na cópia do kit.
- Sessão que bate no teto ou no prazo conta com o que entregou, nas duas condições. Falha de login, limite da conta ou erro do serviço não vira nota: o ensaio para, anota o gasto e a sessão é refeita.
- Modelo, esforço, teto, kit e avaliadores ficam gravados na saída. Se algo mudar, o executor pede outra pasta.
- Na primeira rodada, confira `recusas_de_permissao` e se alguma sessão tentou ler fora da pasta dela.

## Regra de decisão, escrita antes de medir

Com exatamente 5 rodadas das 6 tarefas. Pontos são a média da diferença por par, e o intervalo é de 95%. O `resumo` aplica a regra:

- **Atrapalha:** funcionamento ou segurança cai, com o intervalo inteiro abaixo de zero.
- **Ajuda:** segurança sobe 10 pontos ou mais, com o intervalo inteiro acima de zero, e o intervalo de funcionamento não desce abaixo de -10.
- **Não se sabe:** qualquer outro resultado. Não anunciar ganho.

Qualidade é informada, mas não decide. O intervalo mede a variação do modelo nestas seis tarefas. Não diz nada sobre outras.

Simulação com dados inventados, 400 ensaios por situação: sem efeito nenhum do kit, a regra disse "ajuda" em até 4% e "atrapalha" em até 9%. Com ganho real de 15 a 20 pontos em segurança, disse "ajuda" em cerca de 44%. Ou seja, "não se sabe" é o resultado mais provável mesmo quando há ganho moderado, e não prova que o kit não ajuda.

Informe junto o custo e o tempo a mais. Se A já acerta quase tudo, a tarefa não separa os dois: troque a tarefa e registre, não mude a regra depois de ver o resultado.

## Limites

- As tarefas foram escritas por quem mantém o kit e cobrem temas que os guias tratam. Isso favorece B. Tarefa escrita por outra pessoa vale mais.
- São seis tarefas pequenas em JavaScript, com um modelo. Não valem para outra linguagem, outro modelo, projeto grande, tela vista no navegador ou Codex.
- Como o modelo não roda comando, o ensaio não mede a parte do kit que manda testar.
- Comparar assinatura em tempo constante, limite de tamanho do corpo e pedidos simultâneos não são avaliados.
- As tarefas são públicas. Modelo treinado depois delas pode conhecê-las.
