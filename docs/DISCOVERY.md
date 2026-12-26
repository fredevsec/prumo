# Descoberta · [projeto e data]

## Como conduzir a primeira conversa

1. Leia o pedido, as respostas anteriores e os documentos autorizados. Preencha a lista abaixo antes de perguntar. Marque cada resposta como **informado**, **hipótese**, **não sei** ou **não se aplica**. Não invente números nem peça nomes reais, credenciais ou arquivos privados.
2. Mostre ao usuário uma lista numerada por tema, com respostas resumidas. Agrupe itens dispensados por número e motivo. Exiba as respostas conhecidas como afirmações. Os textos abaixo orientam a coleta, não são uma bateria de perguntas para colar no chat.
3. Se necessário, faça **um único bloco** de perguntas curtas ao final, por número, só para lacunas que mudam escopo, risco, custo ou aceite. Quando não houver lacunas relevantes, não pergunte. Aceite respostas parciais, estimativas, “não sei” e “não se aplica”.
4. Antes da arquitetura, atualize as respostas, deixe explícitas as dúvidas críticas e indique a decisão afetada. Quando houver dependência crítica, aguarde a informação apenas para essa decisão. Avance nas demais com hipóteses reversíveis, registrando impacto e como validá-las. Silêncio não autoriza gasto, exposição ou tratamento de dados reais.

## Lista para preencher

### Resultado e pessoas

1. **Objetivo e tipo** — [problema, resultado mensurável, projeto novo ou evolução, sistema interno, site, app, automação ou outro].
2. **Negócio** — [produto, serviço, vendas ou uso interno, forma de receita e jornada principal].
3. **Público e personas** — [quem usa, quem compra, quem opera, tarefas, contexto, acessibilidade e localização].
4. **MVP e aceite** — [menor entrega útil, exclusões, cenário de sucesso, falha que precisa ser evitada e como verificar].

### Escala e experiência

5. **Porte** — [pequeno, médio ou grande e motivo]. Usuários totais [hoje e no horizonte escolhido], simultâneos no pico [hoje e projeção], estimativa ou medição [fonte e período]. Evite dimensionar pelo rótulo de porte.
6. **Canais** — [web, mobile, PWA, API, desktop, CLI ou outro, sistemas e dispositivos, conectividade e uso offline].
7. **Volume e SLO** — [operações por dia e por segundo, lotes, sazonalidade, duração do pico, tempo de resposta, disponibilidade e recuperação desejados]. Se a meta for desconhecida, registre como medi-la.

### Identidades, dados e conexões

8. **Acesso** — [público, interno ou misto, autenticação, número de organizações ou tenants, isolamento, papéis ou roles e permissões por ação].
9. **Dados e mídia** — [categorias e sensibilidade, arquivos, formatos, tamanhos, uploads e downloads, crescimento, retenção, exclusão e backup].
10. **Integrações** — [APIs recebidas ou inbound, chamadas enviadas ou outbound, webhooks recebidos e enviados, provedor, versão, direção, autenticação, limites, repetição e homologação]. Diferencie envio de dados de necessidade de entrada pública.
11. **Pagamentos e fiscal**, se aplicável — [país e jurisdição, cobrança, assinatura, estorno, conciliação, nota fiscal, provedor e ambiente de teste].
12. **IA e automação**, se aplicável — [qual tarefa ganha com IA, fontes e acesso para RAG, ferramentas e ações dos agentes, skills recorrentes, controles humanos, alternativa sem IA e critério de qualidade].

### Limites e operação

13. **Orçamento e prazo** — [moeda, limite inicial e mensal, data ou janela, restrições da equipe e prioridades negociáveis].
14. **Ambiente** — [local, rede privada, nuvem, domínio, região, SO, serviços existentes, homologação, produção e quem mantém]. Identifique o que precisa ser público, restrito ou somente local.
15. **Conformidade e riscos** — [privacidade, obrigações setoriais, acesso indevido, perdas financeiras, impacto físico, indisponibilidade e responsável por decisões críticas].

## Saída da descoberta

- Confirmado [IDs e origem]. Hipóteses [IDs, impacto e teste]. Não se aplica [IDs e motivo].
- Pendente [ID, decisão afetada, risco, responsável e condição para resolver]. Se uma resposta conflitar com outra, exponha a divergência sem presumir solução.
- Converta o item 4 em critérios na [especificação](SPEC.md). Pesquise [alternativas](RESEARCH.md) com termos públicos. Use 5–10 e 13–15 para a [decisão de exposição](../profiles/CLOUDFLARE.md) na [arquitetura](ARCHITECTURE.md). Ao retomar, atualize apenas mudanças e lacunas.
