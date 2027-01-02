# Kotlin bem construído

Conferido em 01/01/2027, para Kotlin 2.5. [Segurança](../securecode/kotlin.md) · [Princípios](README.md)

## Comece certo
- Siga a [convenção oficial](https://kotlinlang.org/docs/coding-conventions.html) com formatador automático. `allWarningsAsErrors` no build.
- Em biblioteca, ligue o [modo de API explícita](https://kotlinlang.org/docs/api-guidelines-simplicity.html#use-explicit-api-mode).
- `internal` ou `private` até outro módulo precisar.

## Faça
- `data class` com `val`. Identificador em [`@JvmInline value class`](https://kotlinlang.org/docs/inline-classes.html), para não trocar um texto por outro.
- Situações em [`sealed interface`](https://kotlinlang.org/docs/sealed-classes.html) com `when` sem `else`.
- Recusa de negócio como valor. Exceção para defeito. `require` confere argumento, `check` confere estado.
- Receba `List`, que é só leitura. Exponha `StateFlow`, guarde `MutableStateFlow`.
- Corrotina sempre dentro de um [escopo com dono](https://kotlinlang.org/docs/coroutines-basics.html). `coroutineScope` espera todas e repassa a falha.
- Receba o `CoroutineDispatcher` por argumento, para o teste controlar. Use [`runTest`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/).

## Não faça
- `!!`. Use `?:` com saída cedo ou `requireNotNull` com motivo.
- `GlobalScope`, ou `runBlocking` fora de `main` e teste.
- `catch (e: Exception)` ou `runCatching` em volta de suspensão sem relançar [`CancellationException`](https://kotlinlang.org/docs/cancellation-and-timeouts.html). O cancelamento some.
- Encadear `let`, `also`, `run` e `apply` até ninguém entender.
- Confiar em tipo que veio do Java sem anotação de nulo.

## Exemplo
```kotlin
@JvmInline
value class IdCarro private constructor(val texto: String) {
    companion object {
        private val formato = Regex("[0-9]{4}")
        fun ler(texto: String?): IdCarro? = texto?.takeIf(formato::matches)?.let(::IdCarro)
    }
}

data class Carro(val id: IdCarro, val servico: Int, val prior: Boolean = false) {
    init {
        require(servico > 0) { "servico precisa ser positivo" }
    }
}

sealed interface Resultado {
    data class Feito(val carros: List<Carro>) : Resultado
    data class SemEquipe(val limite: Int) : Resultado
    data object NaoEncontrado : Resultado
}

fun priorizar(carros: List<Carro>, id: IdCarro, limite: Int): Resultado {
    val i = carros.indexOfFirst { it.id == id }
    if (i < 0) return Resultado.NaoEncontrado
    if (!carros[i].prior && carros.count { it.prior } >= limite) return Resultado.SemEquipe(limite)
    return Resultado.Feito(carros.toMutableList().also { it[i] = it[i].copy(prior = true) })
}

fun explicar(resultado: Resultado): String = when (resultado) {
    is Resultado.Feito -> "Carro priorizado."
    is Resultado.SemEquipe -> "As ${resultado.limite} equipes já têm carro."
    Resultado.NaoEncontrado -> "Este carro não está na oficina."
}
```

```kotlin teste
fun confere(certo: Boolean, regra: String) {
    if (!certo) throw AssertionError(regra)
    println("ok $regra")
}

fun main() {
    val (a, b, outro) = listOf("2768", "3390", "9999").map { IdCarro.ler(it)!! }
    val fila = listOf(Carro(a, 30), Carro(b, 45))
    val uma = priorizar(fila, a, 1) as Resultado.Feito
    confere(uma.carros[0].prior && !fila[0].prior, "prioriza sem alterar a lista recebida")
    confere(priorizar(uma.carros, a, 1) == uma, "repetir não ocupa outra equipe")
    confere(explicar(priorizar(uma.carros, b, 1)) == "As 1 equipes já têm carro.", "recusa sem equipe")
    confere(priorizar(fila, outro, 1) == Resultado.NaoEncontrado, "recusa carro desconhecido")
    val repetida = priorizar(listOf(fila[0], fila[0]), a, 1) as Resultado.Feito
    confere(repetida.carros.count { it.prior } == 1, "id repetido não passa do limite")
    for (ruim in listOf(null, "", "27", "27a8", "2768\n")) confere(IdCarro.ler(ruim) == null, "recusa id hostil")
    confere(runCatching { Carro(a, 0) }.exceptionOrNull() is IllegalArgumentException, "recusa serviço zero")
}
```

No projeto, use [`kotlin.test`](https://kotlinlang.org/api/core/kotlin-test/).

## No Android
- Tela em [Compose](https://developer.android.com/develop/ui/compose/state) recebe estado e devolve evento. O estado mora no `ViewModel`.
- Colete com [`collectAsStateWithLifecycle`](https://developer.android.com/develop/ui/compose/state#use-other-types-of-state-in-jetpack-compose), para parar quando a tela some.
- Siga o [guia de arquitetura](https://developer.android.com/topic/architecture). Camada de domínio só quando a regra se repete.
