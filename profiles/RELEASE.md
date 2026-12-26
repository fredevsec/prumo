# Registro de versão · [produto, revisão e ambiente]

Estado inicial do modelo — sem autorização de publicação. Preencha uma cópia por versão. Link para evidência restrita [local autorizado].

## Antes de promover

- [ ] Artefato [digest, origem, SHA, responsável] e revisão independente [autor, achados, correções e novos testes].
- [ ] Aceite [IDs, ambiente, resultados, exceções e riscos residuais]. Homologação com dados sintéticos e restauração comprovada quando aplicável.
- [ ] Plano de mudança [janela, aprovador, escopo, custo, responsável e comunicação autorizada]. Para dados, prefira alterações compatíveis em etapas antes de remover campos.
- [ ] Reversão [versão anterior disponível, compatibilidade, backup e teste, RPO/RTO, responsável, limites de parada]. Reverter o aplicativo não desfaz migrações.
- [ ] Autorização verificável [referência, data e ambiente]. Não trate caixas marcadas como permissão.

## Verificação e resposta

| Sinal | Meta e janela | Evidência real | Ação em falha |
|---|---|---|---|
| Destino, versão e prontidão | [valor esperado] | Pendente | Suspender a promoção |
| Jornada crítica e integridade | [smoke e invariantes] | Pendente | Isolar impacto e acionar responsável |
| Erros, latência, saturação e custo | [limites e duração] | Pendente | Aplicar política de reversão |

Em incidente, interrompa mudanças conflitantes, contenha o impacto, preserve evidências sanitizadas e acione o responsável. Revogue credenciais expostas conforme procedimento autorizado. Reverter automaticamente só componentes reversíveis sob política testada. Para dados, avaliar perda, reconciliação e recuperação separadamente. Revalidar versão, saúde e integridade.

## Depois

[Horários, versão observada, decisão, resultado, alertas, suporte e próxima revisão]. Agende no plano de manutenção a revisão de dependências, avisos de segurança, regressões, testes de recuperação, custos e acessos. Registre ações abertas com dono e prazo.
