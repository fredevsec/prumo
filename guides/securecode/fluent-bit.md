# Fluent Bit

Conferido em 02/01/2027, para a linha 5.2, com o que muda desde a 3.2.

**Só a 5.1 e a 5.2 recebem correção.** A 5.0 acabou em 30/11/2026. A 4.2 acabou em 30/07/2026, e as anteriores antes disso. Fixe a imagem pela etiqueta com data ou pelo digest, porque a etiqueta da versão é regravada. ([suporte](https://github.com/fluent/fluent-bit/blob/master/SECURITY.md))

## Faça
- Se ligar o servidor HTTP, defina `http_listen: 127.0.0.1`. O padrão é `0.0.0.0`, porta 2020. ([doc](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/yaml/service-section))
- Se a sonda ou o Prometheus precisar da porta 2020, libere só a origem deles com `NetworkPolicy`. A documentação não traz autenticação para esse servidor. ([doc](https://docs.fluentbit.io/manual/administration/monitoring))
- Em entrada `forward` e `http`, defina `listen` no endereço certo. As duas abrem em `0.0.0.0` por padrão. ([forward](https://docs.fluentbit.io/manual/data-pipeline/inputs/forward), [http](https://docs.fluentbit.io/manual/data-pipeline/inputs/http))
- Em entrada de rede, ligue `tls: on` com `tls.crt_file` e `tls.key_file`. TLS vem desligado. Para exigir certificado do cliente, some `tls.verify_client_cert: on` e `tls.ca_file`. ([doc](https://docs.fluentbit.io/manual/administration/transport-security))
- Em toda saída, use `tls: on`, `tls.verify: on` e `tls.verify_hostname: on`. A conferência do nome vem desligada, então um certificado válido de outro host passaria. ([doc](https://docs.fluentbit.io/manual/administration/transport-security))
- Em entrada HTTP, valide token com `oauth2.validate: true`, `oauth2.issuer`, `oauth2.jwks_url` e `oauth2.allowed_audience`. Vem desligado. ([doc](https://docs.fluentbit.io/manual/data-pipeline/inputs/http))
- Remova dado pessoal e segredo antes da saída, com o filtro `modify` e `remove`, `remove_wildcard` ou `remove_regex`. O nome da chave diferencia maiúsculas. ([doc](https://docs.fluentbit.io/manual/data-pipeline/filters/modify))
- Para mascarar parte de um texto, use o filtro `lua`. Devolva código `2` para trocar só o registro, ou `-1` para descartar. ([doc](https://docs.fluentbit.io/manual/data-pipeline/filters/lua))
- Na saída `file`, defina sempre `path` e `file`. Sem `file`, o nome do arquivo vem da tag, que pode vir de fora. ([doc](https://docs.fluentbit.io/manual/data-pipeline/outputs/file), [CVE-2025-12972](https://kb.cert.org/vuls/id/761751))
- No filtro `kubernetes`, use `annotations: off` se não precisar delas. Rótulos e anotações entram no log por padrão. ([doc](https://docs.fluentbit.io/manual/data-pipeline/filters/kubernetes))
- Leia a senha do ambiente, como `http_api_key: ${ES_CHAVE}`. Se `http_user` existir, a chave é ignorada. ([doc](https://docs.fluentbit.io/manual/administration/configuring-fluent-bit/yaml/environment-variables-section), [chave](https://docs.fluentbit.io/manual/data-pipeline/outputs/elasticsearch))

## Não faça
- `tls.verify: off` fora de demonstração. Aceita qualquer servidor. ([doc](https://docs.fluentbit.io/manual/administration/transport-security))
- `hot_reload: on` com a porta HTTP exposta. Um `POST /api/v2/reload` recarrega o agente. ([doc](https://docs.fluentbit.io/manual/administration/hot-reload))
- `tag_key` em entrada `http`, `splunk` ou `elasticsearch` com cliente não confiável. O valor vira tag e muda a rota do log. ([CVE-2025-12977](https://kb.cert.org/vuls/id/761751))
- Confiar só em `security.users` na entrada `forward`. Em versão antiga, a autenticação podia ser pulada. Some `shared_key`, TLS e regra de rede. ([CVE-2025-12969](https://kb.cert.org/vuls/id/761751))
- `shared_key` na saída `forward` para destino sem TLS conferido. Uma falha crítica de 2026 deixava servidor falso executar código no agente. O aviso não diz a versão corrigida. No código, a correção aparece na 5.0.8 e está na 5.1 e na 5.2. ([aviso](https://github.com/fluent/fluent-bit/security/advisories/GHSA-jrp8-r9hx-gf73))
- `add_remote_addr` como prova de origem. O valor vem do cabeçalho `X-Forwarded-For`, que o cliente pode forjar se não houver proxy seu na frente. ([doc](https://docs.fluentbit.io/manual/data-pipeline/inputs/http))
- `trace_output: on` em produção. Escreve o conteúdo enviado na saída padrão. ([doc](https://docs.fluentbit.io/manual/data-pipeline/outputs/elasticsearch))

## Exemplo
```yaml
pipeline:
  filters:
    - name: modify
      match: '*'
      remove_regex: (?i)^(senha|password|token|authorization|cpf)$
  outputs:
    - name: es
      match: app.*
      host: logs.example.com
      http_api_key: ${ES_CHAVE}
      suppress_type_name: on
      tls: on
      # errado: tls.verify: off
      tls.verify: on
      tls.verify_hostname: on
```
O `modify` acima só vê chave do primeiro nível. Teste com um registro que tenha o dado aninhado e a chave em maiúscula.

## Muda entre versões
- 5.0: entrada com TLS ganha `tls.verify_client_cert`, e entrada HTTP ganha `oauth2.validate`. ([notas](https://docs.fluentbit.io/manual/installation/upgrade-notes))
- 5.0.4: a saída `forward` manda metadado por padrão, e o Fluentd recusa. Use `retain_metadata_in_forward_mode: false` para ele. ([notas](https://docs.fluentbit.io/manual/installation/upgrade-notes))
- 5.1.3: antes, `tls.verify_client_cert` não valia com `tls.verify` desligado, e qualquer cliente entrava. ([notas](https://docs.fluentbit.io/manual/installation/upgrade-notes))
- 5.2: `tls.verify_hostname` vale também para conexões extras, como a busca de token. ([doc](https://docs.fluentbit.io/manual/administration/transport-security))
- 5.2: entrada `forward` e `syslog` não sobe se o socket for link simbólico, como `/dev/log`. ([notas](https://docs.fluentbit.io/manual/installation/upgrade-notes))
- 5.2.2: cada porta aceita 64 conexões por worker e fecha o resto, quase sempre sem avisar no log. Ajuste `net.max_connections` antes de subir, ou perde log. ([notas](https://docs.fluentbit.io/manual/installation/upgrade-notes))
- 5.2.2: `oauth2.validate` exige `oauth2.allowed_audience`, senão o agente não sobe. ([notas](https://docs.fluentbit.io/manual/installation/upgrade-notes))

## Manual oficial
- [Segurança do transporte](https://docs.fluentbit.io/manual/administration/transport-security)
- [Versões com suporte](https://github.com/fluent/fluent-bit/blob/master/SECURITY.md)
- [Avisos de segurança](https://github.com/fluent/fluent-bit/security/advisories)
