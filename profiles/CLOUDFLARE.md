# Cloudflare · decidir por superfície

Registre em [ARCHITECTURE](../docs/ARCHITECTURE.md) uma decisão por superfície. Escolha **adotar**, **dispensar** ou **adiar** com motivo, custo e gatilho de revisão. Um mesmo produto pode ter um site público, um painel restrito e um banco privado. A decisão técnica não autoriza configuração, assinatura ou publicação.

## 1. Necessidade, escala e custo

- [ ] Liste usuários, serviços, origens de tráfego, dados, canais, pico previsto, abuso provável, disponibilidade, latência e impacto de falha. Para uso exclusivamente local sem rede, registre a dispensa e encerre o checklist.
- [ ] Compare a solução já disponível, Cloudflare e uma alternativa adequada, como rede privada ou proteção nativa do provedor. Registre a opção mais simples que cobre o risco, inclusive para uma pessoa.
- [ ] Confira na data da decisão planos, assentos, limites de regras, critérios de contagem, tráfego, uploads, suporte, logs, retenção, localização dos dados e custo de operação. Some custo mensal, excedentes, migração e contingência. Se faltar cotação, deixe o custo pendente. Não presuma gratuidade.
- [ ] Documente quais rotas precisam estar públicas, restritas a pessoas, restritas a máquinas ou inacessíveis externamente. Negue o restante. Planeje revogação, indisponibilidade e reversão sem abrir a origem.

## 2. Escolher controles conforme o caso

### Site ou landing page

- [ ] Para conteúdo estático, avalie primeiro [Cloudflare Pages](https://developers.cloudflare.com/pages/). Verifique os [controles de publicação](PAGES.md) e a exposição dos [previews](https://developers.cloudflare.com/pages/configuration/preview-deployments/), públicos por padrão. Formulários e funções exigem avaliação própria.

### Aplicação ou API pública

- [ ] Para HTTP(S) compatível, avalie [proxy](https://developers.cloudflare.com/dns/proxy-status/) e CDN. Só DNS não coloca o tráfego atrás do proxy. Liste conteúdo público cacheável e exclua explicitamente sessão, dados privados e respostas personalizadas do [cache compartilhado](https://developers.cloudflare.com/cache/concepts/default-cache-behavior/). Verifique com duas identidades.
- [ ] Use TLS até a origem. Para origem HTTPS convencional atrás do proxy, valide certificado e nome com [Full (strict)](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/). No Tunnel, avalie também o trecho entre conector e serviço. Restrinja a [origem](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/) para impedir acesso direto alternativo. Mantenha banco e portas administrativas fora da Internet.
- [ ] Selecione [WAF](https://developers.cloudflare.com/waf/) e [rate limits](https://developers.cloudflare.com/waf/rate-limiting-rules/) por plano e rota. Use picos legítimos medidos para escolher janela, chave, limiar e resposta. Avalie NAT, falsos positivos e repetição de eventos. Mantenha quotas por conta, tenant ou ação no backend. A borda não garante um limite exato de negócio.

### Painel privado, inclusive de um único usuário

- [ ] Se acesso remoto for necessário, compare rede privada existente com [Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/) + [Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/). Um conector inicia conexões de saída. Não abra porta pública na origem. Para painel apenas local, avalie dispensar ambos.
- [ ] Antes de habilitar a rota, defina [política de Access](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/) negando por padrão e permitindo apenas a identidade autorizada ou grupo necessário. Para um administrador, restrinja à conta individual, prefira MFA e defina duração de sessão e revogação. Evite exceções amplas.
- [ ] Exija validação do token Access no conector ou na origem conforme documentação. Não confie em cabeçalhos de identidade sem validação. Teste conta permitida, conta recusada, sessão expirada e ausência de entrada direta.
- [ ] **Tunnel conecta, Access controla a entrada e WAF filtra requisições.** A aplicação continua responsável por autenticar o contexto e autorizar cada ação, objeto e tenant no backend. Um usuário autorizado a abrir o painel não recebe automaticamente todas as permissões.

### Integrações e webhooks

- [ ] Uma chamada outbound por si só não requer endpoint público. Em chamadas privadas entre serviços, avalie identidade de máquina compatível com o emissor. Não force login interativo em integrações automáticas.
- [ ] Quando o provedor exigir entrada pública, exponha somente host, rota e método necessários, separados do painel. Não libere o domínio inteiro. Restrinja tamanho, formato e taxa. Evite desafios de navegador em callbacks de máquina.
- [ ] No backend, autentique o emissor conforme contrato oficial. Para eventos assinados, valide a assinatura sobre os bytes exigidos pelo provedor antes de efeitos, confira janela temporal quando suportada, valide esquema, tipo de evento e vínculo com a conta. Registre identificador único, impeça repetição indevida e garanta processamento idempotente. Reconcilie timeouts. Consulte os exemplos de [assinatura](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) e [reentrega do GitHub](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks) apenas para esse provedor.
- [ ] Em homologação autorizada, prove recusa de evento adulterado, descarte seguro de duplicata, processamento do evento válido e isolamento do painel. Registre evidência sanitizada, responsável e próxima revisão.

## 3. Fechar a decisão

Registre resultados reais separados de testes planejados. Reavalie quando mudar a escala, o risco, o fornecedor, a exposição, o plano ou o custo. Para operação, conecte a decisão aos perfis de [segurança](SECURITY.md), [capacidade](CAPACITY.md), [VPS](VPS.md) e [release](RELEASE.md) conforme o caso.
