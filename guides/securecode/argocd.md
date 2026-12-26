# Argo CD

Conferido em 24/12/2026, para a linha 2.13, com o que muda na 3.

**A linha 2.13 acabou em 13/08/2025.** Há falhas críticas sem correção em toda a linha 2. Planeje a ida para 3.4.19, 3.5.13 ou 3.6.7. ([prazo](https://endoflife.date/api/argo-cd.json), [aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-32j2-vqvw-hj3m))

## Faça
- Crie um `AppProject` por time ou sistema. Liste `sourceRepos`, `destinations` e `clusterResourceWhitelist` sem `*`. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/projects/))
- Esvazie as permissões do projeto `default`. Ele nasce liberando tudo, não pode ser apagado e recebe todo app sem projeto. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/projects/))
- Desligue o usuário inicial com `admin.enabled: "false"` no `argocd-cm`, depois de configurar SSO. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/user-management/))
- Deixe `policy.default` com o mínimo. Regra `deny` não tira o que o padrão concede. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/rbac/))
- Teste a política com `argocd admin settings rbac validate` e `argocd admin settings rbac can`. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/rbac/))
- Crie token de projeto com prazo: `argocd proj role create-token PROJETO PAPEL -e 1h`. Sem `-e`, ele não vence. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/projects/))
- Em produção, aponte `targetRevision` para o SHA do commit. Tag pode ser movida. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/tracking_strategies/))
- Fixe também a base remota do Kustomize e a dependência do Helm por SHA ou versão. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/best_practices/))
- Exija commit assinado com `spec.signatureKeys` no `AppProject`. Só vale para Git, não para repositório Helm. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/gpg-verification/))
- Bloqueie com `NetworkPolicy` o acesso ao Redis e ao `argocd-repo-server`. Manifesto com segredo injetado por plugin fica em cache no Redis. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/secret-management/))
- Configure o segredo do webhook, como `webhook.github.secret` no `argocd-secret`. Reduza `webhook.maxPayloadSizeMB`, que vem em 1 GB. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/webhook/))
- Deixe só administrador criar `ApplicationSet`, com o campo `project` fixo. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/applicationset/Security/))

## Não faça
- Segredo em texto no repositório. Use External Secrets ou Sealed Secrets, e evite plugin que injeta o valor no manifesto. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/secret-management/))
- `exec.enabled: "true"` sem necessidade. Quem tem `exec, create` roda comando nos pods e usa o token deles. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/web_based_terminal/))
- `users.anonymous.enabled`. Visitante sem login recebe o `policy.default`. ([doc](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/rbac/))
- Deixar qualquer pessoa enviar branch ao repositório seguido. Na linha 2 isso pode virar comando no `repo-server`. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-32j2-vqvw-hj3m))
- `--enable-helm` em `kustomize.buildOptions` sem precisar. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-43vj-mr2c-f2gw))
- Expor o `argocd-server` à internet. Uma requisição sem login derruba a API. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-w7rw-fg89-2cjf))

## Exemplo
```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata: { name: loja, namespace: argocd }
spec:
  # errado: sourceRepos: ['*'] e destinations com namespace '*'
  sourceRepos: ['https://git.example.com/loja/config.git']
  destinations:
    - { server: 'https://kubernetes.default.svc', namespace: loja }
  clusterResourceWhitelist: []
  signatureKeys:
    - keyID: <ID_DA_CHAVE>
```

## Muda entre versões
- Na 3.0, `update` e `delete` no app não valem mais para os recursos dele. Conceda `update/*` ou `delete/*` a quem precisa. ([doc](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/2.14-3.0/))
- Na 3.0, ver log exige sempre a permissão `logs, get`. ([doc](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/2.14-3.0/))
- Na 3.0, repositório declarado no `argocd-cm` deixa de funcionar. Migre para `Secret`. ([doc](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/2.14-3.0/))
- A verificação por `signatureKeys` está descontinuada na linha 3 e sai na próxima versão maior. A substituta é a Source Integrity Verification. ([doc](https://argo-cd.readthedocs.io/en/stable/user-guide/gpg-verification/))

## Manual oficial
- [Segurança](https://argo-cd.readthedocs.io/en/release-2.13/operator-manual/security/)
- [Boas práticas](https://argo-cd.readthedocs.io/en/release-2.13/user-guide/best_practices/)
- [Avisos de segurança](https://github.com/argoproj/argo-cd/security/advisories)
