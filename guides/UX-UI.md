# Telas e painéis profissionais

Conferido em 01/01/2027, para web com WCAG 2.2 e navegadores atuais. O processo vale também para aplicativo.

Leia antes de criar ou refazer uma tela. Se o produto já tem marca, sistema de design ou telas prontas, eles mandam. Este guia cobre o que faltar. Em ajuste pequeno, preserve o visual que existe.

Exemplo: [painel de garagem](../examples/painel/index.html), com [estilo](../examples/painel/painel.css) e [código](../examples/painel/painel.js). As decisões estão no começo do HTML. O que foi e o que não foi testado está na [revisão](../REVIEW.md). Estude o raciocínio. **Não copie o visual dele para outro produto.**

## 1. Decida antes de codar

Escreva de cinco a oito linhas e só depois abra o editor:

1. **Quem e onde.** Exemplo: encarregada da noite, no celular, em pé, com luz fraca.
2. **Pergunta que a tela responde**, em uma frase, e **o que a pessoa faz depois** de ler a resposta.
3. **Conteúdo real.** Liste campos, nomes longos, zero, valor negativo, lista vazia e lista com mil linhas. Sem dado real, use fictício plausível e marque isso na tela.
4. **Referência positiva.** Use a marca, uma tela que o usuário goste ou um objeto do próprio assunto, como placa, ficha, planta, etiqueta ou diário. Uma lista de proibições sozinha só troca um clichê por outro.
5. **Três escolhas com motivo:** letra, cor e a peça principal da tela. Se o motivo serviria para qualquer produto, escolha de novo.
6. **Densidade.** Ferramenta de uso diário pede mais dado por tela. Página pública pede mais respiro.

Teste da troca: mude o nome do produto e do setor. Se a tela continuar servindo sem ajuste, ela ainda é genérica.

## 2. Sinais de cara de IA

Modelos tendem ao visual médio do que viram. A [Anthropic reconhece isso](https://platform.claude.com/cookbook/coding-prompting-for-frontend-aesthetics) e recomenda orientar letra, cor, movimento e fundo um a um. A lista abaixo é julgamento de projeto, não norma. Cada item pode aparecer se houver motivo ligado ao conteúdo.

| Sinal | Por que denuncia | No lugar |
|---|---|---|
| Degradê roxo ou azul, brilho e vidro fosco | Padrão de modelo, sem ligação com o assunto | Cor tirada da marca ou do assunto, em área chapada |
| Creme com serifa e terracota, ou preto com neon | É o segundo clichê, de quem só proibiu o roxo | Escolha com motivo do item 5 |
| Tudo em cartão arredondado com borda e sombra | Dá o mesmo peso a tudo | Alinhamento, espaço e linha fina. Cartão só para item que se move, abre ou compara |
| Quatro indicadores iguais no topo, cada um com ícone e percentual | Ocupa o melhor lugar sem responder nada | A resposta em uma frase, com o número dentro |
| Três colunas de ícone, título e texto | Preenche espaço | O produto funcionando ou o dado |
| Emoji ou ícone em todo título | Enfeite repetido | Ícone só em ação conhecida, com nome |
| Etiqueta em maiúsculas espaçadas, numeração 01, 02, 03 | Imita revista | Título que diz o que há ali |
| Ponto verde pulsando, "ao vivo", "sistema online" | Estado que ninguém mediu | Hora real da última leitura |
| "Eleve", "potencialize", "sem esforço", "bem-vindo de volta" | Texto que serve a qualquer empresa | Verbo e objeto do trabalho da pessoa |
| Números redondos, depoimento e logotipo inventados | Engana | Dado real, ou fictício declarado |
| Tudo surgindo ao rolar | Atrasa a leitura | Conteúdo pronto. Movimento só para mostrar mudança |
| Explicação do pedido dentro da tela, como "painel moderno e responsivo" | Instrução vazou para o produto | Apague |

## 3. Base visual

- **Hierarquia:** uma coisa domina a primeira tela. Se tudo é destaque, nada é. Confira de longe ou com a imagem borrada.
- **Letra:** uma ou duas famílias. Texto corrido em 16px ou mais, linhas de até 70 caracteres, poucos tamanhos e bem diferentes. Fonte externa custa carregamento e pede licença: hospede junto do produto e defina alternativa.
- **Número:** em coluna, alinhe à direita com [`tabular-nums`](https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric). Use formato brasileiro com `Intl` e unidade visível.
- **Cor:** uma cor de ação, neutros e cores de estado. Dê nome pela função, como `--acao` e `--falta`, não pela aparência. Cor de erro não enfeita.
- **Espaço:** escala curta, como 4, 8, 12, 16, 24, 40. O que é do mesmo grupo fica perto. O que não é fica longe.
- **Canto, borda e sombra:** um raio só ou dois. Sombra apenas no que flutua.
- **Modo escuro:** escolha as cores de novo, com contraste conferido. Não inverta. Só ofereça se for testar os dois.

## 4. Painéis

Um [painel](https://www.nngroup.com/articles/dashboards-preattentive/) existe para entender de relance e agir. Defina o tipo antes, porque o [operacional e o analítico](https://www.nngroup.com/articles/dashboards-preattentive/) pedem telas diferentes:

- **Operacional:** o que está errado agora e o que fazer. Exceção primeiro, ação ao lado, hora da leitura visível.
- **Analítico:** o que mudou e por quê. Período, comparação e filtro em destaque.

Ordem de leitura: resposta, prova, ação, detalhe. O mais importante [fica no alto e ganha mais contraste e área](https://carbondesignsystem.com/data-visualization/dashboards/).

**Todo número** precisa de unidade, período e comparação, seja meta, limite ou período anterior. Sem comparação, não diz se está bom. Percentual mostra a base quando ela é pequena. Diferença entre percentuais é em pontos percentuais. Subir nem sempre é bom: cor indica bom ou ruim, não direção.

**Forma antes da cor:**

| Pergunta | Use |
|---|---|
| Quanto é | O número, com comparação |
| Qual é maior | Barras ordenadas, com base no zero |
| Como mudou no tempo | Linha |
| Sobra ou falta | Barras para os dois lados do zero |
| Quais itens exigem ação | Tabela |
| Parte do todo | Uma barra dividida, poucas partes |

- O olho compara melhor [comprimento e posição](https://www.nngroup.com/articles/dashboards-preattentive/) do que ângulo e área. Evite medidor, 3D e pizza com fatias parecidas.
- Nunca dois eixos verticais com escalas diferentes. Faça dois gráficos.
- O [título diz a conclusão e o subtítulo diz medida, lugar e período](https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/).
- Identifique a série ao lado dela. A mesma série mantém a mesma cor em toda a tela, inclusive depois do filtro.
- Até umas oito cores de categoria. Passou disso, agrupe em "Outros" ou use tabela.
- Detalhe ao passar o mouse é extra. O valor também precisa existir em rótulo ou tabela, alcançável por teclado e toque.
- Escala esticada por um valor extremo esconde o que importa. Recorte o período ou separe o extremo, e diga isso.
- Escala que muda a cada clique faz o mesmo valor mudar de tamanho. Fixe.
- Dado faltando é buraco, não zero.

**Tabela** serve para [achar, comparar, editar e agir](https://www.nngroup.com/articles/data-tables/). A primeira coluna identifica o item em linguagem de gente. Texto à esquerda, número à direita. Ordem inicial útil, filtro ativo visível e total de resultados. Título fixo se rolar. Centenas de linhas pedem paginação ou carregamento por partes, com ordenação no servidor. Em tela estreita, vire lista com rótulos e um campo de ordem, ou deixe rolar só a tabela. Busca ignora acento e maiúscula.

## 5. Estados e formulários

Desenhe todos antes de dizer que acabou:

| Estado | O que mostrar |
|---|---|
| Carregando | Forma do conteúdo, sem pular depois. Em atualização, mantenha o dado antigo visível |
| Vazio de primeiro uso | [Por que está vazio e a próxima ação](https://carbondesignsystem.com/patterns/empty-states-pattern/) |
| Filtro sem resultado | O filtro em uso e um botão para limpar |
| Erro | O que houve, o que foi preservado e o que fazer. Nunca um zero no lugar do dado que não chegou |
| Dado velho ou parcial | Hora da última leitura boa e o que falta |
| Sem permissão | O que a pessoa pode fazer. A recusa de verdade é no servidor |
| Sucesso | O resultado, não só "salvo". Com desfazer quando der |

- Rótulo sempre visível acima do campo. Texto dentro do campo não é rótulo.
- [Erro ao lado do campo e no resumo do alto](https://design-system.service.gov.uk/components/error-message/), dizendo como corrigir, sem apagar o que foi digitado.
- Botão diz a ação: "Cancelar assinatura", não "OK". O mesmo nome segue no aviso e no histórico.
- Prefira desfazer a confirmar. Confirme só o que não tem volta, dizendo o que será perdido.
- Nada de [padrão enganoso](https://www.deceptive.design/types): recusar é tão fácil quanto aceitar, e o preço total aparece antes.

## 6. Acessibilidade

No Brasil, o [artigo 63 da Lei 13.146](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/lei/l13146.htm) exige site acessível de empresa com sede ou representação no país e de órgão de governo. Use a [WCAG 2.2](https://www.w3.org/TR/WCAG22/) nível AA como aceite. A [ABNT NBR 17225](https://www2.camara.leg.br/a-camara/estruturaadm/gestao-na-camara-dos-deputados/responsabilidade-social-e-ambiental/acessibilidade/pdfs/ABNTNBR17225AcessibilidadeDigitalparaWeb.pdf), de março de 2025, parte dela e separa requisito de recomendação:

- Contraste de [4,5 para 1 em texto](https://www.w3.org/TR/WCAG22/#contrast-minimum), 3 para 1 em texto grande e em [borda de campo, ícone e gráfico](https://www.w3.org/TR/WCAG22/#non-text-contrast). Calcule, não estime.
- [Cor nunca é o único sinal](https://www.w3.org/TR/WCAG22/#use-of-color). Junte texto, sinal ou forma.
- Conteúdo cabe em [320px sem rolagem lateral](https://www.w3.org/TR/WCAG22/#reflow), exceto tabela e mapa que precisem. Teste com zoom de 400%.
- Alvo de [24px no mínimo](https://www.w3.org/TR/WCAG22/#target-size-minimum). Para toque, mire em 44px.
- Tudo por teclado, com foco visível e [não coberto](https://www.w3.org/TR/WCAG22/#focus-not-obscured-minimum) por barra fixa. [Arrastar](https://www.w3.org/TR/WCAG22/#dragging-movements) tem alternativa.
- Desfazer fica onde a ação foi feita. Se o item focado some, mande o foco para um lugar útil.
- Resultado que muda sem recarregar é [anunciado](https://www.w3.org/TR/WCAG22/#status-messages) com `role="status"`.
- HTML certo antes de ARIA: `button`, `a`, `label`, `table`, títulos em ordem. Tabela ordenável segue o [padrão da W3C](https://www.w3.org/WAI/ARIA/apg/patterns/table/examples/sortable-table/), com botão no título e `aria-sort`.
- Respeite [`prefers-reduced-motion`](https://web.dev/articles/prefers-reduced-motion).

## 7. Recursos atuais da web

Menos biblioteca, mais plataforma. Datas em que passou a funcionar nos principais navegadores, segundo a MDN:

| Recurso | Desde | Para quê |
|---|---|---|
| [`dialog`](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog) | 03/2022 | Janela com foco tratado pelo navegador |
| [`@container`](https://developer.mozilla.org/en-US/docs/Web/CSS/@container) | 02/2023 | Componente que se adapta ao próprio espaço |
| [`oklch()`](https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch) | 05/2023 | Tons com clareza previsível |
| [`:has()`](https://developer.mozilla.org/en-US/docs/Web/CSS/:has) | 12/2023 | Estilo conforme o conteúdo |
| [`text-wrap`](https://developer.mozilla.org/en-US/docs/Web/CSS/text-wrap) | 03/2024 | Título com linhas equilibradas |
| [`light-dark()`](https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark) | 05/2024 | Cor clara e escura juntas |
| [`popover`](https://developer.mozilla.org/en-US/docs/Web/API/Popover_API) | 01/2025 | Menu e dica sem biblioteca |
| [Transição de tela](https://developer.mozilla.org/en-US/docs/Web/API/Document/startViewTransition) | 10/2025 | Mostrar de onde o item veio |
| [`anchor()`](https://developer.mozilla.org/en-US/docs/Web/CSS/anchor) | 01/2026 | Prender a dica ao botão |

Os três últimos ainda faltam em aparelho antigo. Use só se a tela continuar servindo sem eles. Atual é a tela funcionar bem, não seguir a moda do ano.

**Desempenho:** no percentil 75 das visitas, [maior elemento em até 2,5s, resposta ao toque em até 200ms e deslocamento de até 0,1](https://web.dev/articles/vitals). Reserve o espaço de imagem e gráfico.

**Segurança:** texto de fora entra com `textContent`. CSP sem `unsafe-inline`. Esconder botão não é controle de acesso. Não traga ao navegador dado que a pessoa não pode ver. Veja a [regra web](../.claude/rules/securecode/web.md).

## 8. Confira em duas passadas

Quem cria tende a aprovar. Faça a segunda passada como outra pessoa ou em conversa nova, com a tela aberta.

**Primeira, funciona?** Abra de verdade. Leitura de código não conta.

- [ ] 320, 375, 768 e 1280px, sem rolagem lateral nem texto cortado
- [ ] Claro e escuro, se houver os dois
- [ ] Só teclado, do começo ao fim da tarefa principal
- [ ] Carregando, vazio, filtro sem resultado, erro e sucesso
- [ ] Nome longo, zero, negativo e muitos itens
- [ ] Contraste calculado e console sem erro
- [ ] As contas da tela batem entre si em todos os estados

**Segunda, é profissional?** Só retire:

- [ ] Em cinco segundos dá para dizer o que a tela responde
- [ ] Cada elemento tem função. O que não tem, saiu
- [ ] Nenhum sinal da seção 2 sem motivo
- [ ] Passa no teste da troca
- [ ] Nada inventado parece verdadeiro

Informe o que foi aberto e o que não foi. Esta conferência não substitui teste com quem vai usar nem com leitor de tela.

## Pedido pronto

> Crie a tela de [tarefa] para [quem, onde, aparelho]. Ela responde a [pergunta] e leva a [ação]. Siga guides/UX-UI.md. Antes do código, mostre as decisões da seção 1 em até oito linhas. Use dados fictícios marcados. Depois abra a tela, faça as duas conferências da seção 8 e diga o que ficou sem teste.
