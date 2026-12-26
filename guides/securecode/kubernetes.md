# Kubernetes

Conferido em 24/12/2026, para as linhas 1.35 a 1.38.

## Faça
- Marque o namespace com `pod-security.kubernetes.io/enforce: restricted` e fixe `enforce-version`. Teste antes com `--dry-run=server`. ([doc](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/))
- Em todo contêiner, inclusive `initContainers`: `allowPrivilegeEscalation: false` e `capabilities.drop: ["ALL"]`. No pod: `runAsNonRoot: true` e `seccompProfile.type: RuntimeDefault`. O perfil `restricted` exige os quatro. ([doc](https://kubernetes.io/docs/concepts/security/pod-security-standards/))
- Some `readOnlyRootFilesystem: true`, com `emptyDir` onde precisar gravar. O `restricted` não cobra isso. ([doc](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/))
- Ponha `automountServiceAccountToken: false` em pod que não fala com a API. Se falar, crie uma ServiceAccount só dele. ([doc](https://kubernetes.io/docs/concepts/security/rbac-good-practices/))
- Para token, use volume `projected` com `audience` e `expirationSeconds`, ou `kubectl create token`. ([doc](https://kubernetes.io/docs/concepts/security/service-accounts/))
- Crie em cada namespace uma `NetworkPolicy` que nega tudo, com `podSelector: {}` e `policyTypes: [Ingress, Egress]`. Depois libere o necessário, inclusive o DNS. ([doc](https://kubernetes.io/docs/concepts/services-networking/network-policies/))
- Confirme que o plugin de rede aplica `NetworkPolicy`. Sem suporte, o objeto é aceito e não faz nada. ([doc](https://kubernetes.io/docs/concepts/services-networking/network-policies/))
- Bloqueie a saída para `169.254.169.254`, a API de metadados da nuvem. ([doc](https://kubernetes.io/docs/concepts/security/security-checklist/))
- Prefira `Role` e `RoleBinding` no namespace, com verbos e recursos listados. ([doc](https://kubernetes.io/docs/concepts/security/rbac-good-practices/))
- Entregue segredo como volume, só ao contêiner que usa. Variável de ambiente vaza mais em log e despejo de memória. ([doc](https://kubernetes.io/docs/concepts/security/security-checklist/))
- Ligue a cifra do etcd. Por padrão o `Secret` fica sem cifra. ([doc](https://kubernetes.io/docs/concepts/security/secrets-good-practices/))
- Defina `resources.requests` e `resources.limits.memory`. Use `LimitRange` para o padrão do namespace. ([doc](https://kubernetes.io/docs/concepts/policy/limit-range/))
- Referencie a imagem por `@sha256:`. Com tag e digest juntos, só o digest vale. ([doc](https://kubernetes.io/docs/concepts/containers/images/))

## Não faça
- `Secret` em YAML no git. Base64 não é cifra. ([doc](https://kubernetes.io/docs/concepts/security/secrets-good-practices/))
- Dar `list` ou `watch` em `secrets` achando que só mostra nomes. Os dois devolvem o conteúdo. ([doc](https://kubernetes.io/docs/concepts/security/rbac-good-practices/))
- Dar `create` em pods sem pensar. Quem cria pod usa qualquer Secret e ServiceAccount do namespace. ([doc](https://kubernetes.io/docs/concepts/security/rbac-good-practices/))
- Dar `get` em `nodes/proxy` como se fosse leitura. Permite executar comando em pods do nó, sem auditoria. ([doc](https://kubernetes.io/docs/concepts/security/rbac-good-practices/))
- Usar `*`, `escalate`, `bind`, `impersonate` ou o grupo `system:masters`. São caminhos para virar administrador. ([doc](https://kubernetes.io/docs/concepts/security/rbac-good-practices/))
- `hostPath`, `hostNetwork`, `hostPID` ou `privileged: true` em aplicação. ([doc](https://kubernetes.io/docs/concepts/security/pod-security-standards/))

## Exemplo
```yaml
ingress:
  - from:
      # errado: dois itens da lista valem como OU e abrem o namespace inteiro
      # - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: web } }
      # - podSelector: { matchLabels: { app: site } }
      # certo: um item só, vale como E
      - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: web } }
        podSelector: { matchLabels: { app: site } }
    ports: [{ protocol: TCP, port: 8080 }]
```

## Muda entre versões
- 1.24 em diante: token permanente não é mais criado sozinho para cada ServiceAccount. ([doc](https://kubernetes.io/docs/concepts/security/service-accounts/))
- 1.34 em diante: o perfil `baseline` também recusa o campo `host` em sondas e ganchos. ([doc](https://kubernetes.io/docs/concepts/security/pod-security-standards/))
- Antes de 1.35.12, 1.36.8 e 1.37.4: quem cria CRD pode executar código no `kube-apiserver` (CVE-2026-124275). ([aviso](https://github.com/kubernetes/kubernetes/issues/144789))

## Manual oficial
- [Lista de verificação de segurança](https://kubernetes.io/docs/concepts/security/security-checklist/)
- [Boas práticas de RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
- [Guia NSA e CISA](https://www.cisa.gov/news-events/alerts/2022/03/15/updated-kubernetes-hardening-guide)
- [OWASP Kubernetes Top 10, 2025](https://kubernetes-top10.owasp.org/)
