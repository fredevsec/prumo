# Da revisão à entrega

Comece com publicação desligada. Preencha destino, responsáveis, branch protegida, revisão esperada, orçamento, política de autorização, nomes dos segredos e mecanismo de reversão. Confirme recursos disponíveis no plano e na visibilidade do repositório. Sem proteção equivalente, mantenha produção bloqueada.

## Critérios de passagem

| Etapa | O que exigir | O que deve bloquear |
|---|---|---|
| PR | CI isolada na revisão corrente, instalação reproduzível, testes, análise, build e verificações de dependências, licença e segredos | Teste obrigatório ausente, ignorado, falho, cancelado ou executado em outra revisão |
| Preview opcional | Escopo autorizado, dados sintéticos, acesso avaliado, expiração e revisão funcional | Credenciais de produção, exposição não autorizada ou integração real |
| Merge | Branch protegida, revisão independente válida para o código final, checks do emissor esperado e base atualizada ou fila validada | Aprovação obsoleta, push direto, alteração sem revisão de workflow ou desvio das regras |
| Após merge | Verificar SHA efetivo, repetir testes, produzir artefato imutável com digest e origem verificada | Artefato do PR não confiável, revisão diferente ou prova ausente |
| Homologação | Mesma versão, smoke, contratos, migrações compatíveis e recuperação | Falha essencial, destino errado, falta de evidência |
| Produção | Política explícita, permissões mínimas, execução serializada e versão ainda elegível | Aprovação ausente, execução antiga, conflito ou reversão indisponível |

## Implementação depois de escolher a tecnologia

- No GitHub Actions, prepare CI para pull_request e verificação do push na branch protegida. Se houver fila, cubra merge_group. Use nomes de jobs únicos. Defina um check final obrigatório que execute mesmo após falhas e valide resultados explícitos de todos os jobs exigidos. GitHub pode aceitar estados neutros ou ignorados. Evite filtros que omitam o workflow obrigatório.
- Proteja as definições do pipeline. Restrinja GITHUB_TOKEN por job. Fixe Actions externas por SHA completo revisado. Não execute conteúdo não confiável com permissões elevadas em pull_request_target ou workflow_run. Isole runners, caches e artefatos. Não disponibilize segredos a PRs externos.
- Separe CI de publicação. Restrinja ambiente e branches, evite autoaprovação, prefira credenciais curtas e OIDC com escopo de repositório e ambiente quando suportado. Use conta dedicada e registre proveniência e inventário de componentes conforme risco.
- O merge pode disparar automaticamente uma publicação de rotina apenas sob política já aprovada que cubra ambiente, custos, verificações após merge e reversão. Migração destrutiva e ampliação de privilégio exigem autorização própria. Não cancele uma migração em andamento só porque chegou nova versão.
- Para Railway ou Vercel, confira se automações nativas competem com a promoção controlada. Para mobile e desktop, valide assinatura, atualização e distribuição por canal. Kubernetes e Argo CD só com necessidade comprovada, configuração versionada, digests e reconciliação verificada. Evite credenciais administrativas do cluster na CI.

## Prova antes de ativar

Em ambiente isolado simule check ignorado, nova revisão após aprovação, PR externo, falha de saúde e duas promoções concorrentes. Registre bloqueios observados e confirme que a revisão antiga não substitui a atual. Use o [registro de release](RELEASE.md). Este perfil não instala workflows.
