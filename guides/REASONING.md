# Calibrar o esforço sem impor um nível

1. Registre cliente, versão, modelo, nível visível e restrições. Preserve uma preferência explícita do usuário. Se uma informação não estiver disponível, marque como desconhecida.
2. Comece pela configuração atual do cliente. Compare primeiro a instrução original e a proposta com configuração idêntica. Consulte as [boas práticas do Codex](https://learn.chatgpt.com/guides/best-practices).
3. Se o resultado for insuficiente, isole a causa. Contexto ausente, ferramentas indisponíveis e aceite ambíguo precisam de correção própria. Aumentar esforço não concede acesso nem fornece dados que faltam.
4. Para uma tarefa complexa com dependências, compare um nível maior se disponível e autorizado. Para uma edição simples, avalie um nível menor se custo ou latência forem relevantes. Mude uma variável de cada vez.
5. Compare acertos, regressões, tempo e custo observado por tarefa concluída. Registre indisponibilidade de métricas. Empates favorecem a configuração mais simples que passou nos critérios obrigatórios.

**Exemplo** — em uma conciliação, verifique a sequência “receber, repetir, reconciliar”. Só considere a alternativa mais rápida se um evento repetido continuar produzindo um único efeito. Não execute cobranças reais para comparar modelos.

Use o [registro de avaliação](../evaluations/BENCHMARKS.md). Este arquivo não seleciona um modelo nem altera configurações globais.
