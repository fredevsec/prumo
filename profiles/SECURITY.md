# Segurança e privacidade por risco

Documente o resumo público sem detalhes exploráveis. Reserve SECURITY.md na raiz para política de suporte e canal privado autorizado de reporte. Mantenha inventário sensível e evidência restrita fora do repositório público.

## Inventário mínimo

[Ativo, titular, finalidade, origem, fundamento a validar, minimização, localização, subprocessadores, retenção, exclusão inclusive de cópias, exportação e responsável]. Avalie LGPD e requisitos setoriais com o responsável competente. Não infira conformidade a partir de um checklist.

| Evento | Controle esperado | Como verificar em ambiente sintético |
|---|---|---|
| Conta B pede dado de A | Autorização no serviço por identidade, ação, objeto e organização | Negar acesso direto e por listagem, exportação, cache e mídia |
| Operação financeira repetida | Vincular autorização à operação, deduplicar, conciliar e auditar | Repetir evento e simular timeout sem duplicar o efeito |
| Campo sensível em falha | Minimizar coleta, mascarar logs e proteger artefatos | Verificar resposta, logs, traces e anexos de teste |
| Revogação de acesso | Invalidar permissões e sessões conforme prazo definido | Confirmar bloqueio em consultas posteriores e restaurações |

Registre impacto, probabilidade, risco residual, dono e prazo por caso. Aplique limites de abuso, validação de entrada e saída, MFA quando pertinente, proteção em trânsito e repouso e rotação de credenciais. Proíba segredos em arquivos, prompts e previews. A lista de exclusão do Git é apenas auxiliar.

Revise permissões, dependências e alterações de fluxo de negócio. Execute análise estática, composição de dependências, verificação de segredos e testes autorizados proporcionais ao risco. Registre ferramenta, versão, escopo, achados, triagem e novo teste. Não confunda ausência de alertas com prova de segurança.
