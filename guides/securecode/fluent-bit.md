# Fluent Bit

Conferido em 24/12/2026, para a linha 3.2, com o que muda na 5.

**A linha 3.2 não recebe mais correção.** Planeje a ida para a 5.2. ([suporte](https://github.com/fluent/fluent-bit/blob/master/SECURITY.md))

## Faça
- Se ligar o servidor HTTP, defina `HTTP_Listen 127.0.0.1`. O padrão é `0.0.0.0`, porta 2020. ([doc](https://docs.fluentbit.io/manual/3.2/administration/configuring-fluent-bit/classic-mode/configuration-file))
- Se a sonda ou o Prometheus precisar da porta 2020, libere só a origem deles com `NetworkPolicy`. A documentação não traz autenticação para esse servidor. ([doc](https://docs.fluentbit.io/manual/3.2/administration/monitoring))
- Em entrada `forward` e `http`, defina `Listen` no endereço certo. As duas abrem em `0.0.0.0` por padrão. ([forward](https://docs.fluentbit.io/manual/3.2/pipeline/inputs/forward), [http](https://docs.fluentbit.io/manual/3.2/pipeline/inputs/http))
- Em entrada de rede, ligue `tls On` com `tls.crt_file` e `tls.key_file`. TLS vem desligado. ([doc](https://docs.fluentbit.io/manual/3.2/administration/transport-security))
- Em toda saída, use `tls On`, `tls.verify On` e `tls.verify_hostname On`. A conferência do nome vem desligada, então um certificado válido de outro host passaria. ([doc](https://docs.fluentbit.io/manual/3.2/administration/transport-security))
- Remova dado pessoal e segredo antes da saída, com o filtro `modify` e `Remove`, `Remove_wildcard` ou `Remove_regex`. O nome da chave diferencia maiúsculas. ([doc](https://docs.fluentbit.io/manual/3.2/pipeline/filters/modify))
- Para mascarar parte de um texto, use o filtro `lua`. Devolva código `2` para trocar só o registro, ou `-1` para descartar. ([doc](https://docs.fluentbit.io/manual/3.2/pipeline/filters/lua))
- Na saída `file`, defina sempre `Path` e `File`. Sem `File`, o nome do arquivo vem da tag, que pode vir de fora. ([doc](https://docs.fluentbit.io/manual/3.2/pipeline/outputs/file), [CVE-2025-12972](https://kb.cert.org/vuls/id/761751))
- No filtro `kubernetes`, use `Annotations Off` se não precisar delas. Rótulos e anotações entram no log por padrão. ([doc](https://docs.fluentbit.io/manual/3.2/pipeline/filters/kubernetes))
- Leia a senha do ambiente, como `HTTP_Passwd ${ES_SENHA}`. ([doc](https://docs.fluentbit.io/manual/3.2/administration/configuring-fluent-bit/classic-mode/variables))

## Não faça
- `tls.verify Off` fora de demonstração. Aceita qualquer servidor. ([doc](https://docs.fluentbit.io/manual/administration/transport-security))
- `Hot_Reload On` com a porta HTTP exposta. Um `POST /api/v2/reload` recarrega o agente. ([doc](https://docs.fluentbit.io/manual/3.2/administration/hot-reload))
- `tag_key` em entrada `http`, `splunk` ou `elasticsearch` com cliente não confiável. O valor vira tag e muda a rota do log. ([CVE-2025-12977](https://kb.cert.org/vuls/id/761751))
- Confiar só em `Security.Users` na entrada `forward`. A autenticação podia ser pulada em certas configurações. Some `Shared_Key`, TLS e regra de rede. ([CVE-2025-12969](https://kb.cert.org/vuls/id/761751))
- `Shared_Key` na saída `forward` para destino sem TLS conferido. Um servidor falso pode executar código no agente. ([aviso](https://github.com/fluent/fluent-bit/security/advisories/GHSA-jrp8-r9hx-gf73))
- `Trace_Output On` em produção. Escreve o conteúdo enviado na saída padrão. ([doc](https://docs.fluentbit.io/manual/pipeline/outputs/elasticsearch))

## Exemplo
```ini
[FILTER]
    Name          modify
    Match         *
    Remove_regex  (?i)^(senha|password|token|authorization|cpf)$

[OUTPUT]
    Name                 es
    Match                app.*
    Host                 logs.example.com
    HTTP_User            coletor
    HTTP_Passwd          ${ES_SENHA}
    Suppress_Type_Name   On
    tls                  On
    # errado: tls.verify Off
    tls.verify           On
    tls.verify_hostname  On
```
O `modify` acima só vê chave do primeiro nível. Teste com um registro que tenha o dado aninhado e a chave em maiúscula.

## Muda entre versões
- `tls.verify_client_cert` e `tls.min_version` não aparecem no manual da 3.2. Estão no manual atual. ([atual](https://docs.fluentbit.io/manual/administration/transport-security))
- `http_api_key` na saída Elasticsearch não aparece no manual da 3.2. Lá, use `HTTP_User` e `HTTP_Passwd`. ([3.2](https://docs.fluentbit.io/manual/3.2/pipeline/outputs/elasticsearch))
- A entrada `http` do manual atual valida token com `oauth2.validate`. O manual da 3.2 não traz autenticação. ([atual](https://docs.fluentbit.io/manual/pipeline/inputs/http))
- Na 5.2, `tls.verify_hostname` vale também para conexões extras, como a busca de token OAuth. ([atual](https://docs.fluentbit.io/manual/administration/transport-security))

## Manual oficial
- [Segurança do transporte](https://docs.fluentbit.io/manual/3.2/administration/transport-security)
- [Versões com suporte](https://github.com/fluent/fluent-bit/blob/master/SECURITY.md)
- [Avisos de segurança](https://github.com/fluent/fluent-bit/security/advisories)
