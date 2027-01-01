# Go

Conferido em 01/01/2027, para as linhas 1.27 e 1.26.

## Faça
- Use 1.27.5, 1.26.12 ou correção mais nova da mesma linha. As duas saíram em 08/12/2026 com correção de segurança. A 1.25 já perdeu o suporte. ([versões](https://go.dev/doc/devel/release))
- SQL: passe o valor como argumento, nunca com `fmt.Sprintf`. ([guia](https://go.dev/doc/database/sql-injection))
- Use `QueryContext` e `ExecContext` com prazo e `defer cancel()`. ([guia](https://go.dev/doc/database/cancel-operations))
- Trate todo erro, sem `_`. ([revisão](https://go.dev/wiki/CodeReviewComments)) Em consulta, `defer rows.Close()` e confira `rows.Err()` no fim do laço. ([guia](https://go.dev/doc/database/querying))
- HTML: `html/template`, que escapa conforme o lugar. `text/template` não escapa. ([doc](https://pkg.go.dev/html/template))
- Servidor: crie `http.Server` com `ReadHeaderTimeout`, `ReadTimeout` (cobre o corpo), `WriteTimeout` e `IdleTimeout`. Em zero, não há limite. ([doc](https://pkg.go.dev/net/http#Server))
- Cliente: `http.Client{Timeout: ...}`, que cobre também a leitura do corpo. Feche `resp.Body`. ([doc](https://pkg.go.dev/net/http#Client)) Limite o tamanho lido com `io.LimitReader`. ([doc](https://pkg.go.dev/io#LimitReader))
- Corpo recebido: `http.MaxBytesReader`, que dá erro acima do limite. ([doc](https://pkg.go.dev/net/http#MaxBytesReader))
- JSON: ligue `DisallowUnknownFields`. `Decode` lê só o primeiro valor, então confira que não sobrou nada. ([doc](https://pkg.go.dev/encoding/json#Decoder))
- CSRF: envolva as rotas com `http.NewCrossOriginProtection().Handler(mux)`. GET sempre passa, então não mude dado nele. Pedido sem `Sec-Fetch-Site` e sem `Origin` também passa: em rota com cookie, recuse antes. ([doc](https://pkg.go.dev/net/http#CrossOriginProtection))
- Arquivo com nome de fora: `os.OpenRoot` e os métodos de `Root`, que recusam `..` e link simbólico para fora. ([doc](https://pkg.go.dev/os#Root))
- Programa externo: `exec.CommandContext` com nome fixo, argumentos separados e `--` antes do valor de fora. Não há shell no meio. No Windows, não passe dado de fora a `.bat`, `.cmd` ou `cmd.exe`, que leem as aspas de outro jeito. ([doc](https://pkg.go.dev/os/exec))
- Token: `rand.Text()` de `crypto/rand`, com 128 bits ou mais. ([doc](https://pkg.go.dev/crypto/rand#Text)) Compare com `subtle.ConstantTimeCompare`. ([doc](https://pkg.go.dev/crypto/subtle#ConstantTimeCompare))
- Senha: `argon2.IDKey`, com 3 passadas, 64 MiB e 4 linhas, e sal aleatório por usuário. ([doc](https://pkg.go.dev/golang.org/x/crypto/argon2))
- Número de fora: `strconv.ParseInt` com o tamanho do tipo de destino, que recusa o que não cabe. ([doc](https://pkg.go.dev/strconv#ParseInt))
- Rode `go test -race ./...`. Só acha corrida no código executado. ([guia](https://go.dev/doc/articles/race_detector))
- Toda goroutine precisa de um fim, como `ctx.Done()`. O coletor não encerra goroutine presa em canal. ([revisão](https://go.dev/wiki/CodeReviewComments))
- Rode `govulncheck ./...` no CI. Mostra só a falha que seu código alcança. ([guia](https://go.dev/doc/security/vuln/))
- Versione `go.mod` e `go.sum`. O hash do `go.sum` barra módulo trocado. ([módulos](https://go.dev/ref/mod))

## Não faça
- `template.HTML`, `template.JS` ou `template.URL` com texto de fora: saem sem escape. ([doc](https://pkg.go.dev/html/template#HTML))
- `InsecureSkipVerify: true`: aceita qualquer certificado. O mínimo já é TLS 1.2, não baixe. ([doc](https://pkg.go.dev/crypto/tls#Config))
- `math/rand` para segredo. ([doc](https://pkg.go.dev/math/rand/v2))
- Ler e gravar o mesmo mapa em goroutines sem `sync.RWMutex`. ([blog](https://go.dev/blog/maps))
- `int32(x)` sem conferir a faixa: a conversão corta, e a soma estoura sem erro. ([linguagem](https://go.dev/ref/spec#Integer_overflow))
- `GOSUMDB=off` ou `GOFLAGS=-mod=mod` no CI: o primeiro aceita módulo novo sem conferir, o segundo altera `go.mod` sozinho. Para módulo privado, use `GOPRIVATE`. ([módulos](https://go.dev/ref/mod))
- Importar `net/http/pprof` em servidor público: ele registra `/debug/pprof/` no mux padrão. Sirva só em `localhost`. ([doc](https://pkg.go.dev/net/http/pprof))

## Exemplo
```go
// errado: db.Exec(fmt.Sprintf("UPDATE notas SET titulo = '%s' WHERE id = %s", t, id))
func salvar(db *sql.DB, dono func(context.Context) int64) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		ctx, cancel := context.WithTimeout(r.Context(), 3*time.Second)
		defer cancel()
		var nota struct{ Titulo string }
		dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 64<<10))
		dec.DisallowUnknownFields()
		id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
		if err != nil || dec.Decode(&nota) != nil || dec.Decode(&struct{}{}) != io.EOF {
			http.Error(w, "entrada inválida", 400)
			return
		}
		if nota.Titulo == "" || utf8.RuneCountInString(nota.Titulo) > 200 {
			http.Error(w, "entrada inválida", 400)
			return
		}
		res, err := db.ExecContext(ctx,
			"UPDATE notas SET titulo = $1 WHERE id = $2 AND dono_id = $3",
			nota.Titulo, id, dono(ctx)) // dono vem da sessão, e a rota já exige login
		if err != nil {
			http.Error(w, "erro interno", 500)
			return
		}
		if n, err := res.RowsAffected(); err != nil || n == 0 {
			http.Error(w, "não encontrada", 404)
		}
	}
}
```

## Muda entre versões
- 1.27 traz `encoding/json/v2`, que recusa chave repetida. Para campo a mais, ligue `RejectUnknownMembers`. ([doc](https://pkg.go.dev/encoding/json/v2))
- Antes da 1.26.5, `os.Root` seguia link para fora em caminho terminado em `/`. ([aviso](https://pkg.go.dev/vuln/GO-2026-4970))

## Manual oficial
- [Segurança](https://go.dev/doc/security/)
- [Falhas conhecidas](https://pkg.go.dev/vuln/)
