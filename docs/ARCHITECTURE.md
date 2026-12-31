# Arquitetura · [produto e data]

## ADR-01 · [decisão]

Estado [proposta, aceita ou substituída] · responsável [nome] · motivação [AC-01, AC-02, AC-03 e pesquisa].

| Opção viável | Evidência | Compatibilidade e suporte | Custo e risco | Reversibilidade |
|---|---|---|---|---|
| [A] | [fonte datada] | [equipe e versões] | [limites] | [saída] |
| [B] | [fonte datada] | [equipe e versões] | [limites] | [saída] |

[Escolha a alternativa mais simples que atende ao aceite. Para opção única, justifique a restrição. Registre trade-offs, incertezas, prova necessária, gatilho de revisão e ADR sucessor.]

## Fluxo e contratos

```text
[ator] → [fronteira e validação] → [regra] → [armazenamento ou resultado]
                                      ↓
                               [falha e retomada]
```

- [Componentes, ambientes e dependências externas. Indique onde a confiança muda e onde a permissão é aplicada.]
- [Para cada interface, versão, entrada, saída, erros, timeout, repetição segura, limites, compatibilidade, depreciação e teste de contrato.]
- [Dados, relações, integridade, concorrência, índices, retenção, migração, recuperação e exclusão.]
- [Capacidade atual, futura e de pico, mídia, custo total e sinal para evoluir. Separe estimativas das medições.]

## Controles mínimos

Registre só o resumo, sem detalhe explorável. O modelo completo fica onde a skill `modelar-ameacas` indica.

| Ativo e fronteira | Ameaça | Controle aplicado | Teste negativo | Risco residual e dono |
|---|---|---|---|---|
| [dado ou operação] | [evento] | [onde e como] | [AC-02] | [impacto] |

Valide entradas e saídas, limite privilégios, isole segredos e evite dados pessoais em logs. Defina comportamento seguro em caso de falha. Liste perfis escolhidos e justificativas de dispensa. Registre observabilidade e recuperação proporcionais ao risco.

## Exposição e decisão Cloudflare

Após [descoberta](DISCOVERY.md) e [pesquisa](RESEARCH.md), aplique o [checklist](../profiles/CLOUDFLARE.md). Para um projeto apenas local, basta uma linha justificando a dispensa.

| Superfície e público | Risco e escala | Alternativas e custo | Adotar, dispensar ou adiar | Prova e gatilho de revisão |
|---|---|---|---|---|
| [rota ou serviço] | [dados, pico e efeito] | [plano, limites e data] | [motivo e responsável] | [teste pendente ou resultado] |
