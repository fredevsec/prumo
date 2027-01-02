# C# bem construído

Conferido em 01/01/2027, para .NET 10 e 11. [Segurança](../securecode/csharp.md) · [Princípios](README.md)

## Comece certo
- .NET 10 tem [suporte longo](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core). Em `Directory.Build.props`: `Nullable`, `TreatWarningsAsErrors` e [`AnalysisLevel`](https://learn.microsoft.com/en-us/dotnet/core/project-sdk/msbuild-props#analysislevel) em `latest-recommended`.
- Estilo em `.editorconfig` e `dotnet format --verify-no-changes` no CI.
- Pasta por funcionalidade. Um projeto só até existir motivo para dividir.

## Faça
- Dado em [`record`](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/record) com `init`. Classe `sealed` por padrão.
- Recusa de negócio como valor. Exceção para o que não devia acontecer.
- [`switch` de expressão](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/switch-expression) para decidir.
- Receba `IReadOnlyList<T>`. Devolva lista vazia, nunca nulo.
- `async` até o fim e [`CancellationToken`](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads) como último argumento, repassado sempre.
- `TimeProvider` no lugar de `DateTime.Now`, para o teste controlar. `decimal` para dinheiro.
- `HttpClient` pelo [`IHttpClientFactory`](https://learn.microsoft.com/en-us/dotnet/core/extensions/httpclient-factory), com prazo.

## Não faça
- `.Result` ou `.Wait()`. Podem [travar](https://learn.microsoft.com/en-us/archive/msdn-magazine/2013/march/async-await-best-practices-in-asynchronous-programming) e prendem threads. `async void` só em evento de tela.
- `!` para calar o aviso de nulo.
- Repositório genérico por cima do Entity Framework sem necessidade.
- Percorrer o mesmo `IEnumerable` duas vezes quando ele consulta o banco.
- Guardar serviço de pedido dentro de um `singleton`.

## Exemplo
```csharp
using System;
using System.Collections.Generic;
using System.Linq;

public sealed record Carro
{
    public string Id { get; }
    public int Servico { get; }
    public bool Prior { get; init; }

    public Carro(string? id, int servico)
    {
        if (id is not { Length: 4 } || !id.All(char.IsAsciiDigit)) throw new ArgumentException("fora do formato", nameof(id));
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(servico);
        (Id, Servico) = (id, servico);
    }
}

public abstract record Resultado
{
    private Resultado() { }
    public sealed record Feito(IReadOnlyList<Carro> Carros) : Resultado;
    public sealed record NaoEncontrado(string Id) : Resultado;
    public sealed record SemEquipe(int Limite) : Resultado;
}

public static class Oficina
{
    public static Resultado Priorizar(IReadOnlyList<Carro> carros, string id, int limite)
    {
        Carro[] novos = [.. carros];
        var i = Array.FindIndex(novos, c => c.Id == id);
        if (i < 0) return new Resultado.NaoEncontrado(id);
        if (!novos[i].Prior && novos.Count(c => c.Prior) >= limite) return new Resultado.SemEquipe(limite);
        novos[i] = novos[i] with { Prior = true };
        return new Resultado.Feito(novos);
    }

    public static string Explicar(Resultado resultado) => resultado switch
    {
        Resultado.Feito => "Carro priorizado.",
        Resultado.NaoEncontrado n => $"O carro {n.Id} não está na oficina.",
        Resultado.SemEquipe s => $"As {s.Limite} equipes já têm carro.",
        _ => throw new InvalidOperationException($"Caso novo sem texto: {resultado.GetType().Name}"),
    };
}
```

```csharp teste
public static class Programa
{
    static void Confere(bool certo, string regra)
    {
        if (!certo) throw new InvalidOperationException(regra);
        Console.WriteLine("ok " + regra);
    }

    public static void Main()
    {
        Carro[] fila = [new("2768", 30), new("3390", 45)];
        var uma = (Resultado.Feito)Oficina.Priorizar(fila, "2768", 1);
        Confere(uma.Carros[0].Prior && !fila[0].Prior, "prioriza sem alterar a lista recebida");
        Confere(Oficina.Priorizar(uma.Carros, "2768", 1) is Resultado.Feito, "repetir não ocupa outra equipe");
        Confere(Oficina.Explicar(Oficina.Priorizar(uma.Carros, "3390", 1)) == "As 1 equipes já têm carro.", "recusa sem equipe");
        Confere(Oficina.Priorizar(fila, "9999", 1) is Resultado.NaoEncontrado, "recusa carro desconhecido");
        var repetida = (Resultado.Feito)Oficina.Priorizar([fila[0], fila[0]], "2768", 1);
        Confere(repetida.Carros.Count(c => c.Prior) == 1, "id repetido não passa do limite");
        foreach (var ruim in new[] { null, "", "27", "27a8", "٢٧٦٨" })
        {
            var recusou = false;
            try { _ = new Carro(ruim, 1); } catch (ArgumentException) { recusou = true; }
            Confere(recusou, "recusa id hostil");
        }
    }
}
```

`record` com lista compara a referência da lista, não os itens. Por isso o teste olha o tipo.

## Com ASP.NET Core
- Rota fina: confere, chama a regra e traduz o resultado com [`TypedResults`](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/responses). Erro em [`ProblemDetails`](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/error-handling-api).
- Configuração com [`ValidateOnStart`](https://learn.microsoft.com/en-us/dotnet/core/extensions/options#options-validation), para falhar ao iniciar.
- Leitura no Entity Framework com `AsNoTracking` e `Select` só do que usa.
- Teste de ponta a ponta com [`WebApplicationFactory`](https://learn.microsoft.com/en-us/aspnet/core/test/integration-tests).
