# Elasticsearch

Conferido em 24/12/2026, para a linha 8.

**Na linha 8, só a 8.19 recebe correção.** Use 8.19.27 ou mais nova. ([suporte](https://www.elastic.co/support/eol), [versões](https://endoflife.date/api/elasticsearch.json))

## Faça
- Mantenha `xpack.security.enabled: true`. Desde a 8.0 a segurança liga sozinha na primeira partida. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-minimal-setup.html))
- Ligue TLS nas duas camadas: `xpack.security.transport.ssl.enabled` entre nós e `xpack.security.http.ssl.enabled` para clientes. ([nós](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-basic-setup.html), [HTTP](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-basic-setup-https.html))
- Ponha uma API sua na frente, que monta a consulta. O cluster não fica na internet nem recebe o corpo de busca do cliente. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/es-security-principles.html))
- Feche as portas de transporte e de cluster remoto. Antes da 8.19.24, quem alcança a porta lê dado de outra requisição sem login (CVE-2026-82303). ([aviso](https://discuss.elastic.co/t/391840))
- Crie uma chave por serviço em `POST /_security/api_key`, com `role_descriptors` e `expiration`. Sem prazo, ela nunca vence. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-api-create-api-key.html))
- Para quem só grava log, dê `create_doc`, que não altera nem apaga documento. Some `auto_configure` só se o índice for criado sozinho. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-privileges.html))
- Busca com texto do usuário: `match` ou `multi_match`, com campos fixos no servidor. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/query-dsl-match-query.html))
- Se precisar de operadores, use `simple_query_string` com `fields` e `flags` restritos, como `"AND|OR|PHRASE"`. O padrão é `ALL`. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/query-dsl-simple-query-string-query.html))
- Em Painless, passe valor por `params`. Texto junto ao código vira injeção e estoura o limite de compilação. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/modules-scripting-using.html))
- Restrinja script com `script.allowed_types` e `script.allowed_contexts`. Tudo vem liberado. O Kibana precisa de `inline`. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/modules-scripting-security.html))
- Limite `size` no servidor. Para página funda, use `search_after` com ponto no tempo (PIT). ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/paginate-search-results.html))
- Use `"dynamic": "strict"` no mapeamento quando o documento vem de fora. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/dynamic.html))

## Não faça
- `query_string` com texto do usuário. Aceita curinga e regex, busca em todos os campos e dá erro com sintaxe inválida. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/query-dsl-query-string-query.html))
- Criar chave sem `role_descriptors`. Ela copia todas as permissões de quem criou. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-api-create-api-key.html))
- Tratar alias com filtro como controle de acesso. Use segurança por documento. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-limitations.html))
- Somar papéis achando que restringe. Os filtros se juntam com OU, e um papel sem filtro libera tudo. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/field-and-document-access-control.html))
- Confiar em segurança por documento para escrita. Ela só vale para leitura, e agregação ainda pode revelar termos. ([doc](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/security-limitations.html))
- Subir modelo de aprendizado de máquina de terceiro. Pode executar código. Sem uso, defina `xpack.ml.enabled: false`. ([aviso](https://discuss.elastic.co/t/elasticsearch-8-19-20-9-4-5-9-5-1-security-update-esa-2026-114/390087))

## Exemplo
```ts
const texto = z.string().trim().min(1).max(100).parse(req.query.q);
await es.search({
  index: "produtos",
  size: 20,
  query: {
    bool: {
      // errado: must: { query_string: { query: req.query.q } }
      must: { multi_match: { query: texto, fields: ["nome", "descricao"] } },
      // dono ou tenant vem da sessão, nunca do cliente
      filter: [{ term: { tenant_id: sessao.tenantId } }],
    },
  },
});
```

## Muda entre versões
- Antes da 8.15 há falhas já corrigidas, como CVE-2024-52981 (8.15.1). ([aviso](https://discuss.elastic.co/t/elasticsearch-7-17-24-and-8-15-1-security-update-esa-2024-37/376924))
- Da 8.0 à 8.18, seguem abertas as falhas corrigidas só na 8.19, como CVE-2026-72649 (8.19.20). ([aviso](https://discuss.elastic.co/t/elasticsearch-8-19-20-9-4-5-9-5-1-security-update-esa-2026-114/390087))

## Manual oficial
- [Princípios de segurança](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/es-security-principles.html)
- [Segurança de scripts](https://www.elastic.co/guide/en/elasticsearch/reference/8.15/modules-scripting-security.html)
- [Avisos de segurança](https://discuss.elastic.co/c/announcements/security-announcements/31)
