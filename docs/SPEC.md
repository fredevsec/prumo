# Especificação · [produto]

Parta da [descoberta preenchida](DISCOVERY.md). Referencie os IDs relevantes e converta as respostas em critérios sem repetir perguntas.

## Problema e resultado

- Quem enfrenta [problema], em qual contexto e como resolve hoje?
- Qual indicador mudará? [base, fonte, meta, prazo e responsável]
- Qual é o menor fluxo útil? [entrada → decisão → resultado → correção]
- Fora do MVP [exclusões e motivos]. Restrições [orçamento, data, equipe, conectividade e dependências].

## Comportamento verificável

| ID | Dado | Quando | Então | Como medir |
|---|---|---|---|---|
| AC-01 | [estado permitido] | [ação principal] | [efeito observável] | [teste positivo] |
| AC-02 | [falha ou acesso indevido] | [ação] | [erro e dados preservados] | [teste negativo] |
| AC-03 | [operação já iniciada] | [interrupção ou repetição] | [recuperação esperada] | [teste de retomada] |

## Restrições que mudam o projeto

| Dimensão | Perguntas a responder ou justificar dispensa |
|---|---|
| Plataforma | Quais SO, navegadores, aparelhos, canais, idiomas e recursos offline são alvo? |
| UX | Como testar foco, teclado, contraste, rótulos, leitor de tela, carregamento, estado vazio, erro, retomada e confirmação? Que pergunta cada tela responde e que ação vem depois? Veja [telas e painéis](../guides/UX-UI.md). |
| Dados | De onde vêm, com que finalidade, quem acessa, por quanto tempo, como excluir e quais regras setoriais validar? |
| Operação | Que volume, pico, tamanho de arquivos, tempo de resposta, disponibilidade, perda de dados e custo são aceitáveis? |
| Segurança física e negócio | O que não pode acontecer e qual é o estado seguro em caso de falha? Quem pode autorizar ações críticas? |

Hipóteses reversíveis [premissa, impacto e teste]. Dúvidas bloqueantes [decisor e prazo]. Registre mudanças de aceite com motivo, data e aprovação.
