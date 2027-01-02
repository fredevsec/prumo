# C#

Conferido em 01/01/2027, para as linhas .NET 11 e 10 com ASP.NET Core e EF Core.

## Faça
- Use .NET 10.0.16 (LTS) ou 11.0.1, ou mais novo da linha. As duas corrigem falhas de segurança e têm suporte até 14/11/2028. A 8 e a 9 saíram do suporte em 10/11/2026. Atualize também o SDK, para 10.0.116, 10.0.405 ou 11.0.101: no .NET 10, o SDK antigo tem falha de execução remota no NuGet. ([linhas](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core), [avisos](https://github.com/dotnet/core/blob/main/release-notes/11.0/11.0.1/11.0.1.md), [SDK](https://github.com/dotnet/core/blob/main/release-notes/10.0/10.0.16/10.0.16.md))
- SQL: parâmetro em `DbCommand`. No EF Core, `FromSql($"...")` e `ExecuteSql($"...")` viram parâmetro. Nome de coluna não vira: use lista fixa. ([doc](https://learn.microsoft.com/en-us/ef/core/querying/sql-queries))
- Login exigido por padrão: `SetFallbackPolicy` com usuário autenticado. Arquivo estático servido antes da autorização fica de fora. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/authorization/policies))
- Dono do registro: `[Authorize]` roda antes de o dado ser carregado e não confere o dono. Filtre pelo dono na consulta ou use `IAuthorizationService`. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/authorization/resource-based))
- JWT: valide assinatura, emissor e público. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/configure-jwt-bearer-authentication))
- Entrada: `record` só com os campos esperados. Em API mínima, chame `AddValidation()`, ou os atributos não valem. Tipo que o gerador não achar passa sem validação: teste um caso inválido por rota. Campo a mais no JSON é ignorado: para recusar, `UnmappedMemberHandling = Disallow`. ([doc](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/validation))
- JSON repetido: `AllowDuplicateProperties = false`, desde o .NET 10. ([doc](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-10/libraries)) Ligue as opções de JSON em `ConfigureHttpJsonOptions` na API mínima e em `AddJsonOptions` no controller. Objeto de opções solto não muda a entrada. ([mínima](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/responses), [controller](https://learn.microsoft.com/en-us/aspnet/core/web-api/advanced/formatting))
- CSRF em controller com cookie: `AddControllersWithViews` com filtro global `AutoValidateAntiforgeryToken`. Só `AddControllers` não liga a proteção. Com JSON, mande o token no cabeçalho. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/anti-request-forgery))
- CSRF em API mínima com JSON e cookie: `[RequireAntiforgeryToken]` só marca a rota e não recusa. Chame `IAntiforgery.ValidateRequestAsync` num filtro, inclusive em DELETE, e responda 400 se falhar. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/anti-request-forgery), [método](https://learn.microsoft.com/en-us/dotnet/api/microsoft.aspnetcore.antiforgery.iantiforgery.validaterequestasync))
- Senha com Identity: o padrão é PBKDF2-SHA512 com 100.000 passadas. A regra de login pede Argon2id. Se precisar ficar no PBKDF2, registre a exceção e suba `IterationCount` para 220.000 ou mais. ([padrão](https://learn.microsoft.com/en-us/dotnet/api/microsoft.aspnetcore.identity.passwordhasheroptions.iterationcount), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)) Ligue `lockoutOnFailure: true`. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/identity-configuration))
- Sorteio de segredo: `RandomNumberGenerator`. ([doc](https://learn.microsoft.com/en-us/dotnet/api/system.security.cryptography.randomnumbergenerator)) Compare HMAC com `CryptographicOperations.FixedTimeEquals`. ([doc](https://learn.microsoft.com/en-us/dotnet/api/system.security.cryptography.cryptographicoperations.fixedtimeequals))
- Arquivo: `Path.GetFullPath(nome, raiz)` e confira se começa pela raiz com a barra no fim. Não resolve link simbólico: use pasta em que só a aplicação grava. No Windows, recuse `:` no nome, que abre fluxo oculto do NTFS. ([doc](https://learn.microsoft.com/en-us/dotnet/api/system.io.path.getfullpath), [NTFS](https://learn.microsoft.com/en-us/windows/win32/fileio/file-streams)) No upload, gere o nome e limite o tamanho. ([doc](https://learn.microsoft.com/en-us/aspnet/core/mvc/models/file-uploads))
- ZIP de fora: limite entradas e tamanho total e valide cada caminho. `ExtractToDirectory` não limita. ([doc](https://learn.microsoft.com/en-us/dotnet/standard/io/zip-tar-best-practices))
- Programa externo: `ArgumentList`, um item por argumento. ([doc](https://learn.microsoft.com/en-us/dotnet/api/system.diagnostics.processstartinfo.argumentlist))
- `HttpClient`: reaproveite a instância com `PooledConnectionLifetime`. ([doc](https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines)) Baixe o `Timeout`, que vem em 100 s, e o `MaxResponseContentBufferSize`, que vem em 2 GB. ([prazo](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpclient.timeout), [tamanho](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpclient.maxresponsecontentbuffersize)) Com `ResponseHeadersRead`, nenhum dos dois cobre o corpo: use `LoadIntoBufferAsync(limite, ct)` com prazo no `ct`. ([doc](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpcompletionoption))
- Repetição: `AddStandardResilienceHandler` repete até POST. Desligue nos métodos que gravam. ([doc](https://learn.microsoft.com/en-us/dotnet/core/resilience/http-resilience))
- Dinheiro: `decimal`. ([doc](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/floating-point-numeric-types)) Conta com inteiro de fora: `checked`, porque o padrão estoura calado. ([doc](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/checked-and-unchecked))
- Regex em texto de fora: `RegexOptions.NonBacktracking` ou `matchTimeout`. ([doc](https://learn.microsoft.com/en-us/dotnet/standard/base-types/best-practices-regex))
- Projeto: `<Nullable>enable</Nullable>`, `<TreatWarningsAsErrors>` e `<AnalysisMode>Recommended</AnalysisMode>`. O `?` só gera aviso. Valide o nulo que vem de fora. ([nulo](https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references), [análise](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview))
- Pacotes: `RestorePackagesWithLockFile` e `dotnet restore --locked-mode` no CI. ([doc](https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files)) Trate `NU1903` e `NU1904` como erro. ([doc](https://learn.microsoft.com/en-us/nuget/concepts/auditing-packages))

## Não faça
- `FromSqlRaw($"...{valor}")`: o texto entra direto no SQL. ([doc](https://learn.microsoft.com/en-us/ef/core/querying/sql-queries))
- `BinaryFormatter`: nunca é seguro e lança erro desde o .NET 9. ([doc](https://learn.microsoft.com/en-us/dotnet/standard/serialization/binaryformatter-security-guide)) `TypeNameHandling` diferente de `None` no Newtonsoft.Json. ([doc](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca2326))
- `DtdProcessing.Parse` em XML de fora. ([doc](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca3075))
- `Path.Combine` com nome de fora: caminho absoluto apaga a raiz. ([doc](https://learn.microsoft.com/en-us/dotnet/api/system.io.path.combine))
- `async void` fora de evento de tela: o erro não chega a quem chamou e pode derrubar o programa. ([doc](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/async-return-types))
- `Redirect(url)` com endereço de fora. Use `LocalRedirect`. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/preventing-open-redirects))
- Aceitar qualquer certificado no retorno de validação. ([doc](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca5359))
- Página de erro de desenvolvedor em produção. ([doc](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/error-handling))
- Segredo em `appsettings.json`. O Secret Manager é só para desenvolvimento. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/app-secrets))

## Exemplo
```csharp
using System.Data.Common;

public static class Notas
{
    // errado: cmd.CommandText = $"SELECT texto FROM nota WHERE id = {id}";
    public static async Task<string?> LerAsync(
        DbConnection con, long id, long donoId, CancellationToken ct)
    {
        await using var cmd = con.CreateCommand();
        cmd.CommandText = "SELECT texto FROM nota WHERE id = @id AND dono_id = @dono";
        Parametro(cmd, "@id", id);
        Parametro(cmd, "@dono", donoId); // vem da sessão
        return await cmd.ExecuteScalarAsync(ct) as string;
    }

    // errado: Path.Combine(pasta, nome)
    public static string? Caminho(string pasta, string nome)
    {
        if (OperatingSystem.IsWindows() && nome.Contains(':')) return null;
        var raiz = Path.TrimEndingDirectorySeparator(Path.GetFullPath(pasta))
            + Path.DirectorySeparatorChar;
        var alvo = Path.GetFullPath(nome, raiz);
        return alvo.Length > raiz.Length && alvo.StartsWith(raiz, StringComparison.Ordinal)
            ? alvo : null;
    }

    private static void Parametro(DbCommand cmd, string nome, object valor)
    {
        var p = cmd.CreateParameter();
        p.ParameterName = nome;
        p.Value = valor;
        cmd.Parameters.Add(p);
    }
}
```

## Muda entre versões
- ASP.NET Core 11 confere sozinho `Sec-Fetch-Site` e `Origin` nas rotas que exigem antifalsificação, mas não recusa JSON em API mínima e aceita pedido sem os dois cabeçalhos. Para cumprir a regra web do kit, mantenha o token. ([doc](https://learn.microsoft.com/en-us/aspnet/core/security/anti-request-forgery))
- Projeto `net10.0` ou mais novo audita também pacote indireto. Antes, só o direto. ([doc](https://learn.microsoft.com/en-us/nuget/concepts/auditing-packages))

## Manual oficial
- [Segurança no ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/security/)
