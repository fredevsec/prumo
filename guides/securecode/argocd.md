# Argo CD

Conferido em 02/01/2027, para a linha 3.6, com o que muda desde a 2.13.

**Use 3.6.7, 3.5.13 ou 3.4.19, ou correção mais nova.** Antes delas, quem grava no repositório seguido pode rodar comando no `repo-server`. Só essas três linhas têm suporte. A linha 2 inteira ficou sem correção. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-32j2-vqvw-hj3m), [prazo](https://endoflife.date/api/argo-cd.json))

## Faça
- Crie um `AppProject` por time ou sistema. Liste `sourceRepos`, `destinations` e `clusterResourceWhitelist` sem `*`. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/projects/))
- Esvazie as permissões do projeto `default`. Ele nasce liberando tudo, não pode ser apagado e recebe todo app sem projeto. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/projects/))
- Desligue o usuário inicial com `admin.enabled: "false"` no `argocd-cm`, depois de configurar SSO. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/user-management/))
- Deixe `policy.default` com o mínimo. Regra `deny` não tira o que o padrão concede. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/rbac/))
- Teste a política com `argocd admin settings rbac validate` e `argocd admin settings rbac can`. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/rbac/))
- Crie token de projeto com prazo: `argocd proj role create-token PROJETO PAPEL -e 1h`. Sem `-e`, ele não vence. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/projects/))
- Em produção, aponte `targetRevision` para o SHA do commit. Tag pode ser movida. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/tracking_strategies/))
- Fixe também a base remota do Kustomize e a dependência do Helm por SHA ou versão. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/best_practices/))
- Exija commit assinado com `spec.sourceIntegrity` no `AppProject`. O modo `head` confere só o commit alvo, e o `strict` confere também o histórico. Repositório que não casa com nenhuma política não é conferido. Só vale para Git, e não funciona em `ApplicationSet` com gerador Git e `project` variável. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/source-integrity-git-gpg/))
- Bloqueie com `NetworkPolicy` o acesso ao Redis e ao `argocd-repo-server`. Manifesto com segredo injetado por plugin fica em cache no Redis. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/secret-management/))
- Configure o segredo do webhook, como `webhook.github.secret` no `argocd-secret`. A rota não tem limite de chamadas, então reduza `webhook.maxPayloadSizeMB`, que vem em 50 MB. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/webhook/))
- Ligue mTLS com o `repo-server` criando o segredo `argocd-repo-server-mtls`. Vem desligado. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/upgrading/3.4-3.5/))
- Deixe só administrador criar `ApplicationSet`, com o campo `project` fixo. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/applicationset/Security/))

## Não faça
- Segredo em texto no repositório. Use External Secrets ou Sealed Secrets, e evite plugin que injeta o valor no manifesto. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/secret-management/))
- `exec.enabled: "true"` sem necessidade. Quem tem `exec, create` roda comando nos pods e usa o token deles. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/web_based_terminal/))
- `users.anonymous.enabled`. Visitante sem login recebe o `policy.default`. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/rbac/))
- Deixar qualquer pessoa enviar branch ao repositório seguido. Já houve mais de uma falha que transformava isso em comando no `repo-server`. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-32j2-vqvw-hj3m))
- Confiar só no `AppProject` contra hooks em versão antiga. Antes da 3.3.15, 3.4.10 e 3.5.4, hook de exclusão furava as restrições do projeto. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-fmxq-cgp8-87wp))
- `--enable-helm` em `kustomize.buildOptions` sem precisar. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-43vj-mr2c-f2gw))
- Expor o `argocd-server` à internet. Antes da 3.4.15, 3.5.9 e 3.6.3, uma requisição sem login derrubava a API. ([aviso](https://github.com/argoproj/argo-cd/security/advisories/GHSA-w7rw-fg89-2cjf))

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
  sourceIntegrity:
    git:
      policies:
        - repos: [{ url: '*' }] # todo repositório do projeto
          gpg: { mode: head, keys: ['<ID_DA_CHAVE>'] }
```

## Muda entre versões
- 3.0: `update` e `delete` no app não valem mais para os recursos dele. Conceda `update/*` ou `delete/*` a quem precisa. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/upgrading/2.14-3.0/))
- 3.0: ver log exige a permissão `logs, get`, e repositório declarado no `argocd-cm` deixa de funcionar. Migre para `Secret`. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/upgrading/2.14-3.0/))
- 3.5: `signatureKeys` dá lugar a `sourceIntegrity` e vai sair. Os dois não funcionam juntos. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/source-integrity-git-gpg/))
- 3.5: com impersonação ligada, a conta de serviço do projeto vale também para log, exclusão e ação pela tela. Confira as permissões dela. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/upgrading/3.4-3.5/))
- 3.5: o Helm passa a ser o 4. Compare o resultado dos charts antes de subir. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/upgrading/3.4-3.5/))
- 3.6.6: chart com `$ref` externo no esquema JSON falha. Corrija o chart. `skipSchemaValidation: true` é só contorno temporário. ([doc](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/upgrading/3.5-3.6/))

## Manual oficial
- [Segurança](https://argo-cd.readthedocs.io/en/release-3.6/operator-manual/security/)
- [Boas práticas](https://argo-cd.readthedocs.io/en/release-3.6/user-guide/best_practices/)
- [Avisos de segurança](https://github.com/argoproj/argo-cd/security/advisories)
