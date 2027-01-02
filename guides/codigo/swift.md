# Swift bem construído

Conferido em 01/01/2027, para Swift 6.4. [Segurança](../securecode/swift.md) · [Princípios](README.md)

## Comece certo
- Modo de linguagem 6, que acusa [corrida de dados](https://www.swift.org/migration/documentation/migrationguide/) na compilação. Em projeto antigo, migre um módulo por vez.
- Siga as [diretrizes de nome](https://www.swift.org/documentation/api-design-guidelines/): a chamada se lê como frase.
- Separe a regra em pacote próprio, sem importar SwiftUI nem UIKit. Testa-se sem simulador.

## Faça
- `struct` com `let` por padrão. `class` só quando a identidade importa, e então `final`.
- Situações em [`enum` com valor associado](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/enumerations/) e `switch` sem `default`.
- `guard` para sair cedo. Construtor que confere e lança erro.
- Erro em `enum` próprio. `throws(Tipo)` só quando a lista de erros for fechada.
- Estado compartilhado em [`actor`](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/concurrency/). Tela em `@MainActor`.
- Trabalho paralelo em grupo de tarefas. Ele espera e cancela junto.

## Não faça
- `!` e `try!` fora de teste. `try?` esconde o motivo.
- `@unchecked Sendable` para calar o compilador.
- `Task { }` solto quando a tela já oferece `.task`, que cancela sozinho.
- Confiar no estado do `actor` depois de um `await`. Ele pode ter mudado. Confira de novo.
- `self` forte em bloco guardado pelo próprio objeto.

## Exemplo
```swift
struct Carro: Equatable, Sendable {
    let id: String
    let servico: Int
    private(set) var prior = false

    init(id: String, servico: Int) throws {
        guard id.utf8.count == 4, id.utf8.allSatisfy({ (48...57).contains($0) }) else { throw Recusa.formato(campo: "id") }
        guard servico > 0 else { throw Recusa.formato(campo: "servico") }
        self.id = id
        self.servico = servico
    }

    func priorizado() -> Carro {
        var novo = self
        novo.prior = true
        return novo
    }
}

enum Recusa: Error, Equatable {
    case formato(campo: String)
    case naoEncontrado
    case semEquipe(limite: Int)

    var texto: String {
        switch self {
        case .formato(let campo): "O campo \(campo) está fora do formato."
        case .naoEncontrado: "Este carro não está na oficina."
        case .semEquipe(let limite): "As \(limite) equipes já têm carro."
        }
    }
}

func priorizar(_ carros: [Carro], id: String, limite: Int) throws -> [Carro] {
    guard let i = carros.firstIndex(where: { $0.id == id }) else { throw Recusa.naoEncontrado }
    guard carros[i].prior || carros.count(where: \.prior) < limite else { throw Recusa.semEquipe(limite: limite) }
    var novos = carros
    novos[i] = novos[i].priorizado()
    return novos
}
```

```swift teste
func confere(_ certo: Bool, _ regra: String) {
    guard certo else { fatalError(regra) }
    print("ok \(regra)")
}

func recusa(_ fazer: () throws -> Void) -> Recusa? {
    do { try fazer() } catch { return error as? Recusa }
    return nil
}

let fila = [try Carro(id: "2768", servico: 30), try Carro(id: "3390", servico: 45)]
let uma = try priorizar(fila, id: "2768", limite: 1)
confere(uma[0].prior && !fila[0].prior, "prioriza sem alterar a lista recebida")
confere(try priorizar(uma, id: "2768", limite: 1) == uma, "repetir não ocupa outra equipe")
confere(recusa { _ = try priorizar(uma, id: "3390", limite: 1) } == .semEquipe(limite: 1), "recusa sem equipe")
confere(recusa { _ = try priorizar(fila, id: "9999", limite: 1) } == .naoEncontrado, "recusa carro desconhecido")
let repetida = try priorizar([fila[0], fila[0]], id: "2768", limite: 1)
confere(repetida.count(where: \.prior) == 1, "id repetido não passa do limite")
for ruim in ["", "27", "27a8", "٢٧٦٨", "2768\n"] {
    confere(recusa { _ = try Carro(id: ruim, servico: 1) } == .formato(campo: "id"), "recusa id hostil")
}
confere(recusa { _ = try Carro(id: "2768", servico: 0) } == .formato(campo: "servico"), "recusa serviço zero")
```

No projeto, use [Swift Testing](https://developer.apple.com/documentation/testing).

## Com SwiftUI
- Modelo de tela com [`@Observable`](https://developer.apple.com/documentation/swiftui/managing-model-data-in-your-app). `@State` é de quem cria, `@Binding` de quem edita.
- `body` só descreve. Conta pesada e busca ficam fora.
- `ForEach` com identificador do dado, nunca o índice.
