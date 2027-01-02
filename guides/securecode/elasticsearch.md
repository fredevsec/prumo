# Elasticsearch

Conferido em 02/01/2027, para a linha 9.6, com o que muda desde a 8.

**Use 9.6.0 ou 9.5.9, ou correção mais nova.** A 9.4 acabou em 07/12/2026. A manutenção da linha 8 acaba em 15/01/2027: até migrar, use 8.19.27 ou mais nova. ([suporte](https://www.elastic.co/support/eol), [versões](https://endoflife.date/api/elasticsearch.json))

## Faça
- Mantenha `xpack.security.enabled: true`. Desde a 8.0 a segurança liga sozinha na primeira partida. ([doc](https://www.elastic.co/docs/deploy-manage/security/self-setup))
- Ligue TLS nas duas camadas: `xpack.security.transport.ssl.enabled` entre nós e `xpack.security.http.ssl.enabled` para clientes. ([nós](https://www.elastic.co/docs/deploy-manage/security/set-up-basic-security), [HTTP](https://www.elastic.co/docs/deploy-manage/security/set-up-basic-security-plus-https))
- Ponha uma API sua na frente, que monta a consulta. O cluster não fica na internet nem recebe o corpo de busca do cliente. ([doc](https://www.elastic.co/docs/deploy-manage/security))
- Feche as portas de transporte e de cluster remoto. Antes da 9.5.6, e da 8.19.24 na linha 8, quem alcança a porta lê dado de outra requisição sem login (CVE-2026-82303). ([aviso](https://discuss.elastic.co/t/391840))
- Crie uma chave por serviço em `POST /_security/api_key`, com `role_descriptors` e `expiration`. Sem prazo, ela nunca vence. ([doc](https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-security-create-api-key))
- Para quem só grava log, dê `create_doc`, que não altera nem apaga documento. Some `auto_configure` só se o índice for criado sozinho. ([doc](https://www.elastic.co/docs/deploy-manage/users-roles/cluster-or-deployment-auth/elasticsearch-privileges))
- Busca com texto do usuário: `match` ou `multi_match`, com campos fixos no servidor. ([doc](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-match-query))
- Se precisar de operadores, use `simple_query_string` com `fields` e `flags` restritos, como `"AND|OR|PHRASE"`. O padrão é `ALL`. ([doc](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-simple-query-string-query))
- Em Painless, passe valor por `params`. Texto junto ao código vira injeção e estoura o limite de compilação. ([doc](https://www.elastic.co/docs/explore-analyze/scripting/modules-scripting-using))
- Restrinja script com `script.allowed_types` e `script.allowed_contexts`. Tudo vem liberado. Teste o Kibana depois de restringir. ([doc](https://www.elastic.co/docs/explore-analyze/scripting/modules-scripting-security))
- Em ES|QL, mande o valor em `params` e use `?nome` na consulta. Nome de campo vai com `??nome`, e só depois de conferido numa lista fixa. ([doc](https://www.elastic.co/docs/reference/query-languages/esql/esql-rest))
- Limite `size` no servidor. Para página funda, use `search_after` com ponto no tempo (PIT). ([doc](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/paginate-search-results))
- Use `"dynamic": "strict"` no mapeamento quando o documento vem de fora. ([doc](https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/dynamic))

## Não faça
- `query_string` com texto do usuário. Aceita curinga e regex, busca em todos os campos e dá erro com sintaxe inválida. ([doc](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-query-string-query))
- Criar chave sem `role_descriptors`. Ela copia todas as permissões de quem criou. ([doc](https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-security-create-api-key))
- Tratar alias com filtro como controle de acesso. Use segurança por documento. ([doc](https://www.elastic.co/docs/deploy-manage/security/limitations))
- Liberar SQL ou ES|QL livre a usuário comum. Antes da 9.5.3, e da 8.19.22 na linha 8, uma consulta SQL montada para isso derrubava o nó. A busca comum tinha falha parecida até a 9.5.4. ([SQL](https://discuss.elastic.co/t/392159), [busca](https://discuss.elastic.co/t/392158))
- Somar papéis achando que restringe. Os filtros se juntam com OU, e um papel sem filtro libera tudo. ([doc](https://www.elastic.co/docs/deploy-manage/users-roles/cluster-or-deployment-auth/controlling-access-at-document-field-level))
- Confiar em segurança por documento para escrita. Ela só vale para leitura, e agregação ainda pode revelar termos. ([doc](https://www.elastic.co/docs/deploy-manage/security/limitations))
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
- 8.19 e 9.1: consulta ES|QL com erro devolve resultado parcial em vez de falhar. Confira `is_partial`, ou mande `allow_partial_results=false`, antes de decidir com o resultado ([notas](https://www.elastic.co/docs/release-notes/elasticsearch/breaking-changes)).
- 9.0: TLS 1.1 sai do padrão. Cliente antigo para de conectar ([notas](https://www.elastic.co/docs/release-notes/elasticsearch/breaking-changes)).
- 9.0: realm LDAP ou Active Directory com usuário de consulta e sem senha impede o nó de iniciar ([notas](https://www.elastic.co/docs/release-notes/elasticsearch/breaking-changes)).
- 9.5: em série temporal, documento com data mais de 9 minutos à frente é recusado. Relógio errado faz perder dado ([notas](https://www.elastic.co/docs/release-notes/elasticsearch/breaking-changes)).
- Para ir da 8 à 9, suba antes para a última 8.19 ([notas](https://www.elastic.co/docs/release-notes/elasticsearch/breaking-changes)).

## Manual oficial
- [Princípios de segurança](https://www.elastic.co/docs/deploy-manage/security)
- [Segurança de scripts](https://www.elastic.co/docs/explore-analyze/scripting/modules-scripting-security)
- [Avisos de segurança](https://discuss.elastic.co/c/announcements/security-announcements/31)
