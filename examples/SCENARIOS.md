# Como adaptar o processo

Exemplos fictícios para orientar a descoberta. Nenhuma linha representa requisito confirmado de cliente ou integração ativa.

| Situação | Pergunta que altera a arquitetura | Prova de aceite sugerida | Perfis a avaliar |
|---|---|---|---|
| Landing page | Existe formulário ou só conteúdo? | Navegar por teclado, confirmar rotas e impedir publicação de rascunho privado | Pages e entrega se houver publicação |
| Fotavelis, hipótese de galeria privada | Quem vê originais, miniaturas e links compartilhados? | Revogar acesso e conferir derivados e cache com duas contas fictícias | Segurança e capacidade |
| E-commerce | Como reconciliar pagamento com resposta perdida? | Duas notificações do mesmo evento resultam em um único pedido pago em sandbox | Segurança, entrega e release |
| Oficina automotiva | O técnico precisa trabalhar sem rede? | Duas edições simultâneas em uma ordem preservam histórico e exigem resolução do conflito | Segurança, sincronização e backup |
| Sistema veicular com efeito físico | O software apenas informa ou atua no veículo? | Definir estado seguro e revisão especializada antes de qualquer ensaio físico. Usar apenas simulação autorizada na descoberta | Risco físico e avaliação setorial |
| PWA ou app móvel | Qual recurso depende de SO, tela bloqueada ou permissão? | Em aparelhos alvo, testar instalação, atualização, perda de rede, retomada e permissão negada | Distribuição por canal e privacidade |
| Desktop ou automação local | Como reagir a arquivo bloqueado ou caminho com acento? | Preservar originais e retomar sem duplicar após interrupção | [Exemplo local](LOCAL.md), sem servidor |
| API fiscal | Qual jurisdição, versão oficial, esquema e certificado de teste? | Validar contrato, timeout, consulta e reconciliação sem emissão real | Segurança, homologação e release |
| Assistente interno | Busca simples atende? | Sem fonte autorizada, não expor trecho nem executar ação | IA apenas se justificada |

Para cada caso, registre a plataforma realmente ensaiada e os limites. Simulação não comprova funcionamento em dispositivo, loja ou produção.
