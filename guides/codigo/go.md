# Go bem construído

Conferido em 01/01/2027, para Go 1.26 e 1.27. [Segurança](../securecode/go.md) · [Princípios](README.md)

## Comece certo
- Comece num pacote só. Separe quando houver motivo, [pelo que o pacote oferece](https://go.dev/blog/package-names), nunca `utils` ou `models`. O que é de uso próprio vai em [`internal/`](https://go.dev/doc/modules/layout).
- `gofmt`, `go vet` e [staticcheck](https://staticcheck.dev/docs/) no CI.
- A biblioteca padrão cobre servidor HTTP com [rota por método e caminho](https://go.dev/blog/routing-enhancements), JSON e [registro estruturado](https://pkg.go.dev/log/slog).

## Faça
- Trate o erro na linha seguinte e saia cedo. Ao repassar, [`fmt.Errorf("ler carro: %w", err)`](https://go.dev/blog/go1.13-errors). Compare com `errors.Is` e `errors.As`.
- [`context.Context`](https://pkg.go.dev/context) é o primeiro argumento de tudo que espera. Nunca guarde em struct.
- Quem usa declara a interface, pequena. Quem implementa devolve o tipo concreto.
- Faça o valor zero ser útil.
- Toda goroutine tem quem espere e como parar. Para grupo com erro e limite, [`errgroup`](https://pkg.go.dev/golang.org/x/sync/errgroup).
- `defer` para fechar, logo depois de abrir. Em escrita, confira o erro do `Close`.
- Fixe prazos no [`http.Server`](https://pkg.go.dev/net/http#Server) e no `http.Client`. O padrão é sem prazo.

## Não faça
- `panic` para erro esperado, ou `_` no lugar de erro.
- Interface antes do segundo uso. Genérico onde função simples serve.
- Devolver a fatia recebida depois de alterar. `append` pode mexer no original. Use [`slices.Clone`](https://pkg.go.dev/slices#Clone).
- Ponteiro só para evitar cópia pequena.

## Exemplo
```go
package oficina

import (
	"errors"
	"fmt"
	"regexp"
	"slices"
)

var (
	ErrNaoEncontrado = errors.New("carro não está na oficina")
	ErrSemEquipe     = errors.New("todas as equipes já têm carro")
	ErrFormato       = errors.New("carro fora do formato")
)

var formatoID = regexp.MustCompile(`^[0-9]{4}$`)

// Carro só é válido quando vem de LerCarro.
type Carro struct {
	ID      string
	Servico int
	Prior   bool
}

func LerCarro(id string, servico int) (Carro, error) {
	if !formatoID.MatchString(id) {
		return Carro{}, fmt.Errorf("id %q: %w", id, ErrFormato)
	}
	if servico <= 0 {
		return Carro{}, fmt.Errorf("servico %d: %w", servico, ErrFormato)
	}
	return Carro{ID: id, Servico: servico}, nil
}

// Priorizar devolve uma lista nova. A recebida não muda.
func Priorizar(carros []Carro, id string, limite int) ([]Carro, error) {
	i := slices.IndexFunc(carros, func(c Carro) bool { return c.ID == id })
	if i < 0 {
		return nil, fmt.Errorf("priorizar %s: %w", id, ErrNaoEncontrado)
	}
	if carros[i].Prior {
		return slices.Clone(carros), nil
	}
	ocupadas := 0
	for _, c := range carros {
		if c.Prior {
			ocupadas++
		}
	}
	if ocupadas >= limite {
		return nil, fmt.Errorf("priorizar %s com limite %d: %w", id, limite, ErrSemEquipe)
	}
	novos := slices.Clone(carros)
	novos[i].Prior = true
	return novos, nil
}
```

```go teste
package oficina

import (
	"errors"
	"slices"
	"testing"
)

func TestPriorizar(t *testing.T) {
	fila := []Carro{{ID: "2768", Servico: 30}, {ID: "3390", Servico: 45, Prior: true}}
	casos := []struct {
		nome, id string
		limite   int
		erro     error
	}{
		{"com equipe livre", "2768", 2, nil},
		{"sem equipe", "2768", 1, ErrSemEquipe},
		{"repetir não ocupa outra", "3390", 1, nil},
		{"carro desconhecido", "9999", 2, ErrNaoEncontrado},
	}
	for _, c := range casos {
		t.Run(c.nome, func(t *testing.T) {
			novos, err := Priorizar(fila, c.id, c.limite)
			if !errors.Is(err, c.erro) {
				t.Fatalf("erro = %v, esperado %v", err, c.erro)
			}
			if c.erro == nil && !slices.ContainsFunc(novos, func(x Carro) bool { return x.ID == c.id && x.Prior }) {
				t.Fatal("não priorizou")
			}
			if fila[0].Prior {
				t.Fatal("a lista recebida foi alterada")
			}
		})
	}
}

func TestLerCarroRecusa(t *testing.T) {
	for _, id := range []string{"", "27", "27680", "27a8", "2768\n"} {
		if _, err := LerCarro(id, 30); !errors.Is(err, ErrFormato) {
			t.Errorf("LerCarro(%q) aceitou", id)
		}
	}
	if _, err := LerCarro("2768", 0); !errors.Is(err, ErrFormato) {
		t.Error("aceitou serviço zero")
	}
}
```

## Confira
`go vet ./...`, `go test -race ./...` e [`testing/synctest`](https://pkg.go.dev/testing/synctest) para código com tempo e concorrência.
