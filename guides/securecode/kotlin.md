# Kotlin

Conferido em 01/01/2027, para as linhas Kotlin 2.5 e 2.4 e Ktor 3.6. Leia também [java.md](java.md) e `.claude/rules/securecode/mobile.md`.

## Faça
- Use Kotlin 2.5.0 ou 2.4.21, ou mais novo da linha. Na JVM, a biblioteca padrão tem suporte até 02/06/2028 (2.5) e 03/12/2027 (2.4). ([versões](https://kotlinlang.org/docs/releases.html)) No Ktor, 3.6.3. ([versões](https://ktor.io/docs/releases.html))
- Valor do Java: declare `String?` e trate o nulo. ([doc](https://kotlinlang.org/docs/java-interop.html))
- Corrotina: `viewModelScope`, `lifecycleScope` ou escopo recebido, nunca `GlobalScope`. ([doc](https://developer.android.com/kotlin/coroutines/coroutines-best-practices))
- Relance `CancellationException` antes de tratar `Exception`. ([doc](https://kotlinlang.org/docs/coroutines-cancellation.html))
- Prazo: `withTimeoutOrNull`, recusando nulo. O estouro de `withTimeout` não chega à corrotina mãe como erro. Código bloqueante só para dentro de `runInterruptible`. ([doc](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/with-timeout.html))
- `await()` em todo `async`: na raiz, o erro só aparece ali. ([doc](https://kotlinlang.org/docs/exception-handling.html))
- JSON polimórfico: `sealed` com `@Serializable`, que fecha a lista de tipos. ([doc](https://kotlinlang.org/docs/serialization-polymorphism.html))
- Room: `@Query`, conferida na compilação. Em `@RawQuery`, `?` e `onBindStatement`. ([doc](https://developer.android.com/reference/androidx/room/RawQuery))
- Android Keystore: chave não exportável. ([doc](https://developer.android.com/privacy-and-security/keystore)) Biometria: `setUserAuthenticationRequired(true)` na chave e `CryptoObject` no `BiometricPrompt`. ([doc](https://developer.android.com/identity/sign-in/biometric-auth))
- Declare `android:exported` em todo componente, com `false` por padrão. `true` só no que precisa abrir de fora. ([doc](https://developer.android.com/privacy-and-security/risks/android-exported)) `Intent` dentro de outra passa por `IntentSanitizer`. ([doc](https://developer.android.com/privacy-and-security/risks/intent-redirection))
- WebView: confira `https` e host inteiro. ([doc](https://developer.android.com/privacy-and-security/risks/unsafe-uri-loading)) `setAllowFileAccess(false)`: vem ligado até a API 29. ([doc](https://developer.android.com/privacy-and-security/risks/webview-unsafe-file-inclusion))
- Network Security Config: HTTP bloqueado e CA de teste só em `debug-overrides`. A transparência de certificado vem ligada a partir do Android 17. ([doc](https://developer.android.com/privacy-and-security/security-config))
- Ligue o R8 na versão de loja. ([doc](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization))
- Ktor: rota fora de `authenticate` é pública. ([doc](https://ktor.io/docs/server-auth.html)) No JWT, fixe algoritmo, emissor e público. ([doc](https://ktor.io/docs/server-jwt.html))
- Sessão: dado no servidor, cookie assinado, `secure` e `SameSite`. Chave fora do código. `SessionStorageMemory` só em teste. ([doc](https://ktor.io/docs/server-sessions.html))
- `RequestValidation`: registre cada tipo lido com `receive`. ([doc](https://ktor.io/docs/server-request-validation.html))
- Cliente: `requestTimeoutMillis` do `HttpTimeout`, que vale para a chamada inteira. ([doc](https://ktor.io/docs/client-timeout.html))
- Gradle: trava com `LockMode.STRICT`. ([doc](https://docs.gradle.org/current/userguide/dependency_locking.html)) Gere hashes com `--write-verification-metadata sha256` e revise o arquivo. ([doc](https://docs.gradle.org/9.8.1/userguide/dependency_verification.html))

## Não faça
- `!!` em dado de fora: lança se for nulo. ([doc](https://kotlinlang.org/docs/null-safety.html)) `as` lança se o tipo for outro. Use `as?`. ([doc](https://kotlinlang.org/docs/typecasts.html))
- `runBlocking` em função `suspend`: prende a thread. ([doc](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/run-blocking.html))
- Segredo em `data class` sem trocar o `toString()`: ele imprime até campo privado. ([doc](https://kotlinlang.org/docs/data-classes.html))
- `ignoreUnknownKeys = true` na entrada da API. O padrão recusa campo a mais. ([doc](https://kotlinlang.org/docs/serialization-json-configuration.html))
- `androidx.security:security-crypto`: descontinuada. ([notas](https://developer.android.com/jetpack/androidx/releases/security))
- `anyHost()` no CORS: libera qualquer site. ([doc](https://ktor.io/docs/server-cors.html))
- Devolver `$cause` no `StatusPages`: vaza detalhe. ([doc](https://ktor.io/docs/server-status-pages.html))

## Exemplo
```kotlin
// errado: "SELECT texto FROM notas WHERE id = ${call.parameters["id"]}"
data class Sessao(val usuarioId: Long)

fun Route.notas(ds: DataSource) = authenticate("sessao") {
  get("/notas/{id}") {
    val dono = call.principal<Sessao>()?.usuarioId
      ?: return@get call.respond(HttpStatusCode.Unauthorized)
    val id = call.parameters["id"]?.toLongOrNull()
      ?: return@get call.respond(HttpStatusCode.BadRequest)
    val sql = "SELECT texto FROM notas WHERE id = ? AND dono_id = ?"
    val texto = withContext(Dispatchers.IO) {
      ds.connection.use { con -> con.prepareStatement(sql).use { ps ->
        ps.setLong(1, id)
        ps.setLong(2, dono)
        ps.executeQuery().use { if (it.next()) it.getString(1) else null }
      } }
    }
    if (texto == null) call.respond(HttpStatusCode.NotFound) else call.respondText(texto)
  }
}
```

## Muda entre versões
- Kotlin 2.5 liga por padrão o aviso de retorno não usado. ([notas](https://kotlinlang.org/docs/whatsnew25.html))

## Manual oficial
- https://kotlinlang.org/docs/security.html
