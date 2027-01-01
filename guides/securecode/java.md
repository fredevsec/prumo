# Java

Conferido em 31/12/2026, para as linhas Java 25, 21 e 17 (LTS) e Spring Boot 4.2 e 4.1.

## Faça
- Use 25.0.5.1, 21.0.13.1, 17.0.21.1 ou mais nova da mesma linha. A 26 já saiu do suporte. ([Temurin](https://adoptium.net/support), [aviso](https://openjdk.org/groups/vulnerability/advisories/2026-11-17))
- Use Spring Boot 4.2.1 ou 4.1.4, ou mais novo da linha. O suporte aberto da 3.5 acabou em 30/06/2026 e o da 4.0 acaba em 31/12/2026. ([linhas](https://api.spring.io/projects/spring-boot/generations))
- SQL: `PreparedStatement` com `?`. ([guia](https://www.oracle.com/java/technologies/javase/seccodeguide.html)) Em `@Query`, use `:nome` com `@Param`. ([JPA](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html))
- XML: o padrão do JDK lê arquivo externo. Ligue `disallow-doctype-decl` em cada fábrica DOM e SAX, e em StAX ponha `SUPPORT_DTD` como `false`. No 25, some `-Djdk.xml.dtd.support=deny`. No 17 e no 21 ela não existe e não protege. ([JAXP](https://docs.oracle.com/en/java/javase/25/security/java-api-xml-processing-jaxp-security-guide.html))
- Programa externo: `ProcessBuilder` com lista. ([doc](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ProcessBuilder.html)) Passe o dado de fora por arquivo temporário, não como argumento. ([guia](https://www.oracle.com/java/technologies/javase/seccodeguide.html))
- Arquivo: aplique `toRealPath()` na pasta e no arquivo e confira com `Path.startsWith`. Ele resolve link simbólico, mas exige que o arquivo exista. ([Path](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/Path.html))
- Token: `SecureRandom`. ([doc](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/security/SecureRandom.html)) Compare HMAC com `MessageDigest.isEqual`. ([doc](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/security/MessageDigest.html))
- Feche conexão e arquivo com try-with-resources. ([tutorial](https://docs.oracle.com/javase/tutorial/essential/exceptions/tryResourceClose.html))
- Dinheiro: `new BigDecimal("0.10")`, criado de texto. Com `double`, o valor sai inexato. ([doc](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/math/BigDecimal.html))
- `HttpClient`: defina `connectTimeout` no cliente e `timeout` em cada pedido. O `timeout` não cobre o corpo. Para prazo total, use `sendAsync`, espere com `get(prazo)` e cancele se estourar. ([doc](https://docs.oracle.com/en/java/javase/26/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html))
- Spring Security: termine as regras com `anyRequest().denyAll()`. ([doc](https://docs.spring.io/spring-security/reference/servlet/authorization/authorize-http-requests.html))
- Ligue `@EnableMethodSecurity`. O Boot não ativa sozinho, e método sem anotação fica aberto. ([doc](https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html))
- Receba dados em `record` só com os campos esperados. ([doc](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-data-binding.html))
- Maven: ligue a regra `banDynamicVersions` do Enforcer. ([doc](https://maven.apache.org/enforcer/enforcer-rules/))
- Gradle: `lockAllConfigurations()` e `--write-locks`. ([doc](https://docs.gradle.org/current/userguide/dependency_locking.html)) Rode varredura de falhas em todo build, porque conferir checksum não acha versão vulnerável. ([doc](https://docs.gradle.org/current/userguide/securing_dependencies.html))

## Não faça
- `ObjectInputStream` em dado de fora. Em legado, use `ObjectInputFilter` com lista permitida e `!*` no fim. ([guia](https://www.oracle.com/java/technologies/javase/seccodeguide.html), [filtro](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/ObjectInputFilter.html)) Nenhum filtro vem ligado. ([doc](https://docs.oracle.com/en/java/javase/25/core/java-serialization-filters.html))
- `Runtime.exec(String)`: quebra o texto nos espaços e está descontinuado. ([doc](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Runtime.html))
- `java.util.Random` para segredo. ([doc](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Random.html))
- `JpaSort.unsafe` com texto de fora. ([doc](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html))
- `csrf.disable()` em sistema que atende navegador. ([doc](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html))
- `management.endpoints.web.exposure.include=*`. Só `health` vem exposto, e um `SecurityFilterChain` seu desliga a proteção automática do Actuator. ([doc](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html))
- Entidade JPA como parâmetro do controlador: o cliente preenche campo a mais. ([doc](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-data-binding.html))

## Exemplo
```java
// errado
// st.executeQuery("SELECT id FROM conta WHERE dono = '" + dono + "'");
try (var ps = con.prepareStatement("SELECT id FROM conta WHERE dono = ?")) {
  ps.setString(1, dono);
  try (var rs = ps.executeQuery()) {
    while (rs.next()) ids.add(rs.getLong("id"));
  }
}
```

## Muda entre versões
- Java 24 desligou de vez o Security Manager. Isole com processo ou contêiner. ([JEP 486](https://openjdk.org/jeps/486), [guia](https://www.oracle.com/java/technologies/javase/seccodeguide.html))
- Boot 4.1 traz `InetAddressFilter`, a configurar, contra SSRF. ([notas](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.1-Release-Notes))

## Manual oficial
- [Secure Coding Guidelines](https://www.oracle.com/java/technologies/javase/seccodeguide.html)
- [Avisos do Spring](https://spring.io/security)
