# Exemplo preenchido · relatório de estoque local

Cenário didático com dados inventados. Nenhum teste deste produto foi executado.

## Descoberta resumida

A oficina precisa de uma automação local para uso offline. Volume, prazo e separador do CSV ainda são desconhecidos. Hipótese reversível para o ensaio inicial — um operador com arquivos sintéticos. Pagamentos e recursos de IA não se aplicam ao cálculo. Dispensar Cloudflare enquanto não houver conexão ou serviço remoto.

## SPEC

Uma oficina quer transformar CSVs de peças em um resumo diário offline no Linux e Windows. Fora do escopo ficam alteração de estoque, sincronização e dados de clientes.

| Critério | Dado e ação | Resultado esperado |
|---|---|---|
| AC-01 | Ler duas linhas da peça A com quantidades 2 e 3 | Uma linha A com total 5, entrada intacta |
| AC-02 | Ler quantidade inválida na linha 3 | Informar linha 3 sem revelar conteúdo e preservar o último resumo válido |
| AC-03 | Interromper antes da substituição e repetir o lote | Manter saída anterior até concluir e gerar total 5 apenas uma vez |

## RESEARCH e ADR-01

Pesquisa pendente. Procurar leitores CSV mantidos no ecossistema já suportado pela oficina e comparar licença, dialeto, tratamento de aspas e testes. Comparar biblioteca padrão com dependência especializada. Escolher somente após confirmar requisitos, fonte e compatibilidade.

Proposta de fluxo — arquivo UTF-8 → validação de cabeçalho e inteiros → agregação por peça → saída temporária no mesmo volume → troca segura. Verificar no SO alvo arquivos bloqueados, fórmulas perigosas ao abrir em planilha, nomes com acentos e espaço insuficiente. Sem rede, IA ou VPS. Reavaliar se o lote não couber em memória.

## PLAN e STATUS

M1 cobre AC-01, AC-02 e AC-03 com arquivos sintéticos. M2 exige revisão do diff e repetição em cada SO. Base sem commit, entrega não iniciada, testes pendentes. Próximo passo — confirmar separador, tamanho máximo, limite de tempo e forma de consumo do relatório. Nenhuma autorização externa.
