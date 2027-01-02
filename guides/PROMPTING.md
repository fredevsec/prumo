# Pedidos que podem ser verificados

Inclua resultado, contexto útil, restrições e evidência de conclusão. Os exemplos abaixo são independentes. Use apenas o que se aplica à tarefa.

## Inicializar sem decidir a tecnologia cedo demais

> Inicialize um sistema offline de estoque para uma oficina com dois operadores. Reaproveite os fatos na descoberta e agrupe só as dúvidas relevantes. O primeiro resultado é uma especificação com critérios de falha e recuperação. Não implemente ainda.

## Implementar com teste de regressão

> Em uma cópia local de teste, corrija a soma de peças repetidas no relatório. Duas linhas de A com quantidades 2 e 3 devem produzir A com total 5. Uma linha inválida deve preservar o relatório anterior. Teste ambos os casos e mostre o diff. Não altere os arquivos de entrada.

## Criar função nova

> Crie a função descrita na SPEC usando o guia da linguagem em guides/codigo/. Antes do código, diga o que muda, que recusas existem e onde fica a regra. Separe borda, regra e montagem. Entregue com teste do caminho principal, do limite e da recusa, e mostre o resultado real dos comandos. Sem dependência nova.

## Atualizar os guias

Para quem mantém o kit ou tem autorização para alterar. Os demais baixam a versão nova.

> Atualize os guias das tecnologias deste projeto. Rode scripts/conferir_guias.py, leia as notas oficiais das versões que faltam, ajuste construção e segurança juntas e teste os exemplos. Mostre a diferença e o que ficou sem prova. Não faça commit.

## Revisar sem editar

> Compare a mudança com AC-01 a AC-03. Liste achados por impacto, arquivo, evidência e teste que falta. Se não encontrar falha, diga o que inspecionou e quais riscos continuam sem prova. Não edite o repositório.

## Inspecionar uma interface

Para criar uma tela, use o pedido pronto de [telas e painéis](UX-UI.md).

> Na tela de pedidos, confira larguras de 360 e 1280 pixels, teclado, foco e estados vazio, carregando e erro. Use dados fictícios. Verifique se o botão principal continua acessível sem rolagem horizontal. Informe quais estados conseguiu renderizar e quais ficaram sem teste.

## Escrever para outra pessoa

> Prepare um aviso curto para clientes sobre a interrupção simulada da busca. Informe o impacto conhecido, a alternativa disponível e a hora da próxima atualização se confirmada. Omita logs e hipóteses internas. Entregue somente o rascunho, sem enviar.

Para escolher o que ler, consulte o [guia de contexto](CONTEXT.md). Para comparar variantes, use os [cenários](../evaluations/SCENARIOS.md).
