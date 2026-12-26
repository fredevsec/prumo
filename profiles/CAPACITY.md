# Capacidade e continuidade

Defina a fronteira medida. Separe clientes cadastrados, usuários ativos, chamadas internas e requisições simultâneas. Para software local, troque requisições por arquivos, lotes ou operações e meça tempo, disco e memória.

| Cenário | Origem, janela e hipótese | Pico e mix leitura/escrita | Mídia e filas | p95, p99, erros e disponibilidade | Custo total |
|---|---|---|---|---|---|
| Atual | [medição ou desconhecido] | [taxa] | [volume] | [observado] | [moeda/mês] |
| Futuro | [horizonte e sazonalidade] | [projeção] | [crescimento] | [meta] | [estimativa] |
| Estresse | [teste sintético] | [limite] | [rajada] | [parada] | [teto] |

## Exemplo puramente hipotético

- 80 usuários simultâneos × 0,5 requisição/s por usuário = 40 requisições/s na entrada. Se o tempo médio no sistema for 0,25 s em regime estável, a média em andamento é 40 × 0,25 = 10, incluindo espera. Não use o p95 no lugar da média nessa estimativa.
- 200 uploads/dia × 5 MB × 30 dias = 30.000 MB ou 30 GB decimais em regime com expiração. Some versões, derivados, retenção adicional e cópias. Meça bytes enviados por visualização e acertos de cache por bytes, separando origem de tráfego total faturado.
- Estime o custo de CPU, RAM, disco, IOPS, conexões, tráfego, banco, backups, licenças, observabilidade e operação com cotação datada. O exemplo não dimensiona uma VPS.

## Como validar

1. Defina latência, orçamento de erros, RPO (perda máxima de dados), RTO (tempo máximo de recuperação), responsáveis e limites de interrupção do teste.
2. Em homologação autorizada, registre versão, recursos, dados, duração, carga normal, pico, estresse, duração prolongada e recuperação conforme risco. Meça saturação, throughput, p95/p99, taxa de falhas, profundidade e idade de filas. Sem ensaio, marque como projeção.
3. Para mídia, limite tamanho e quantidade, valide tipo real, mantenha acesso privado por padrão, URLs temporárias e processamento isolado. Teste arquivos grandes e remoção de derivados. Para filas, defina idempotência, contrapressão, tentativas limitadas, tratamento de falhas e reconciliação.
4. Registre gargalo e gatilho mensurável de expansão. Compare otimizar consultas, ampliar recursos, separar workers e replicar serviços. Com várias instâncias, teste balanceamento, drenagem, readiness e queda de zona quando exigido. Valide restauração antes de prometer continuidade.
