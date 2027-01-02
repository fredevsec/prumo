# Java bem construído

Conferido em 01/01/2027, para Java 21 a 27, com a 25 de suporte longo. [Segurança](../securecode/java.md) · [Princípios](README.md)

## Comece certo
- Use versão de suporte longo, hoje a [25](https://openjdk.org/projects/jdk/25/), e fixe com a ferramenta de build. Maven ou Gradle sempre pelo `wrapper` do projeto.
- Pacote por assunto do negócio, não `controller`, `service`, `repository`. Classe sem `public` até outro pacote precisar.
- Ligue `-Xlint:all -Werror` e um formatador automático.

## Faça
- Dado em [`record`](https://docs.oracle.com/en/java/javase/21/language/records.html), com a conferência no construtor compacto.
- Situações em [`sealed interface`](https://docs.oracle.com/en/java/javase/21/language/sealed-classes-and-interfaces.html) e [`switch` com padrão](https://docs.oracle.com/en/java/javase/21/language/pattern-matching-switch.html), sem `default`. Caso novo quebra o build.
- `List.copyOf` ao receber e guardar. `Optional` só como retorno.
- Dependência pelo construtor, em campo `final`.
- `try (...)` para tudo que fecha.
- Espera de rede ou banco em [thread virtual](https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html). Não faça reserva delas. Limite o recurso com `Semaphore`.
- `Instant` para momento, `BigDecimal` ou centavos para dinheiro, `Duration` para prazo.

## Não faça
- Capturar `Exception` no meio do caminho, ou `InterruptedException` sem [devolver o sinal](https://docs.oracle.com/javase/tutorial/essential/concurrency/interrupt.html).
- Interface com uma implementação só, `Impl` no nome, herança para reaproveitar código.
- Lombok onde `record` resolve. Devolver `null` no lugar de lista vazia.
- `stream` com efeito colateral. Laço simples é melhor.

## Exemplo
```java
import java.util.ArrayList;
import java.util.List;
import java.util.stream.IntStream;

record Carro(String id, int servico, boolean prior) {
    Carro {
        if (id == null || !id.matches("[0-9]{4}")) throw new IllegalArgumentException("id fora do formato");
        if (servico <= 0) throw new IllegalArgumentException("servico precisa ser positivo");
    }

    Carro priorizado() {
        return new Carro(id, servico, true);
    }
}

sealed interface Resultado {
    record Feito(List<Carro> carros) implements Resultado {}
    record NaoEncontrado(String id) implements Resultado {}
    record SemEquipe(int limite) implements Resultado {}
}

final class Oficina {
    private Oficina() {}

    static Resultado priorizar(List<Carro> carros, String id, int limite) {
        var achado = IntStream.range(0, carros.size()).filter(i -> carros.get(i).id().equals(id)).findFirst();
        if (achado.isEmpty()) return new Resultado.NaoEncontrado(id);

        int i = achado.getAsInt();
        long ocupadas = carros.stream().filter(Carro::prior).count();
        if (!carros.get(i).prior() && ocupadas >= limite) return new Resultado.SemEquipe(limite);

        var novos = new ArrayList<>(carros);
        novos.set(i, carros.get(i).priorizado());
        return new Resultado.Feito(List.copyOf(novos));
    }

    static String explicar(Resultado resultado) {
        return switch (resultado) {
            case Resultado.Feito f -> "Carro priorizado.";
            case Resultado.NaoEncontrado n -> "O carro " + n.id() + " não está na oficina.";
            case Resultado.SemEquipe s -> "As " + s.limite() + " equipes já têm carro.";
        };
    }
}
```

```java teste
class Main {
    static void confere(boolean certo, String regra) {
        if (!certo) throw new AssertionError(regra);
        System.out.println("ok " + regra);
    }

    public static void main(String[] args) {
        var fila = List.of(new Carro("2768", 30, false), new Carro("3390", 45, false));
        var uma = (Resultado.Feito) Oficina.priorizar(fila, "2768", 1);
        confere(uma.carros().getFirst().prior() && !fila.getFirst().prior(), "prioriza sem alterar a lista recebida");
        confere(Oficina.priorizar(uma.carros(), "2768", 1).equals(uma), "repetir não ocupa outra equipe");
        confere(Oficina.explicar(Oficina.priorizar(uma.carros(), "3390", 1)).equals("As 1 equipes já têm carro."), "recusa sem equipe");
        confere(Oficina.priorizar(fila, "9999", 1) instanceof Resultado.NaoEncontrado, "recusa carro desconhecido");
        var repetida = (Resultado.Feito) Oficina.priorizar(List.of(fila.getFirst(), fila.getFirst()), "2768", 1);
        confere(repetida.carros().stream().filter(Carro::prior).count() == 1, "id repetido não passa do limite");
        for (var ruim : new String[] {null, "", "27", "27a8", "2768\n"}) {
            boolean recusou = false;
            try { new Carro(ruim, 1, false); } catch (IllegalArgumentException e) { recusou = true; }
            confere(recusou, "recusa id hostil");
        }
    }
}
```

O `main` acima só torna o exemplo executável sem instalar nada. No projeto, use [JUnit](https://docs.junit.org/current/user-guide/).

## Com Spring Boot
- Regra sem anotação do Spring. Controlador fino: confere, chama e traduz o resultado em código HTTP.
- Configuração em `record` com [`@ConfigurationProperties`](https://docs.spring.io/spring-boot/reference/features/external-config.html) e validação, para falhar ao iniciar.
- Teste de fatia (`@WebMvcTest`, `@DataJpaTest`) antes de `@SpringBootTest`. Banco real de teste com [Testcontainers](https://docs.spring.io/spring-boot/reference/testing/testcontainers.html).
