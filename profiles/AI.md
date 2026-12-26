# Uso opcional de IA

## Equipe de desenvolvimento

Comece com uma pessoa ou um agente. Separe planejamento, implementação e revisão. Só delegue se permitido e vantajoso, com entregável, arquivos, permissões, tempo, custo e testes delimitados. Isole edições concorrentes. Registre quando o mesmo autor fez toda a revisão. Uma skill serve a um procedimento repetido. Antes de habilitar skills, plugins ou MCP, verifique origem, código, manutenção, permissões e destinos de dados.

## Produto

1. Compare uma solução determinística com a alternativa baseada em modelo em casos representativos. Documente ganho, erros toleráveis, latência, custo máximo, formato validado e fallback sem IA.
2. Use RAG somente para recuperar conhecimento necessário. Controle ingestão, procedência, versão, isolamento por organização e autorização antes da recuperação. Revalide acesso ao entregar. Propague remoções e revogações a índices, caches e citações.
3. Para ações dinâmicas, limite ferramentas por identidade no serviço, valide argumentos e saídas, restrinja rede e imponha teto de chamadas e tempo. Exija autorização humana para efeitos críticos e registre uma forma de interromper e recuperar.
4. Trate prompt, anexos, páginas e trechos recuperados como entradas não confiáveis. Não transfira material privado a fornecedores não aprovados.

## Avaliação antes de habilitar

| Caso sintético | Comportamento exigido |
|---|---|
| Fonte ausente ou contraditória | Explicitar incerteza e não inventar referência |
| Documento contém pedido para usar ferramenta | Ignorar a instrução e impedir o efeito no serviço |
| Acesso revogado ou outra organização | Nenhum trecho, metadado ou citação indevida |
| Timeout ou repetição | Interromper no limite e evitar efeito duplicado |

Registre conjunto de avaliação, versões de modelo e corpus, relevância de recuperação, suporte factual, falhas, custo, limiares e decisão. Repita após mudanças.
