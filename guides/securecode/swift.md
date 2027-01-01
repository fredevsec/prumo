# Swift

Conferido em 01/01/2027, para as linhas Swift 6.4 e Xcode 27. Leia junto `.claude/rules/securecode/mobile.md`.

## Faça
- Use Swift 6.4.4, que vem no Xcode 27.3, ou mais novo. ([versões](https://www.swift.org/install/macos/), [Xcode](https://developer.apple.com/support/xcode/))
- Ligue o modo de linguagem Swift 6, que é opcional: a corrida de dados vira erro de compilação. ([doc](https://developer.apple.com/documentation/swift/adoptingswift6))
- Guarde estado compartilhado em `actor`. Após cada `await`, confira a condição de novo: outra tarefa pode ter mudado o estado. ([SE-0306](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0306-actors.md))
- Trate erro com `do`/`catch` e valide com `guard` e `throw`: `assert` não roda na versão de loja. ([assert](https://developer.apple.com/documentation/swift/assert(_:_:file:line:)))
- Conta com número de fora: `addingReportingOverflow` (há o de multiplicar), e recuse se estourar. ([doc](https://developer.apple.com/documentation/swift/fixedwidthinteger/addingreportingoverflow(_:)))
- `Codable` só confere tipo. Valide faixa e tamanho depois de decodificar. ([doc](https://developer.apple.com/documentation/foundation/jsondecoder))
- Keychain: `kSecAttrAccessibleWhenUnlockedThisDeviceOnly`, que não migra de aparelho, e confira o `OSStatus`. ([acesso](https://developer.apple.com/documentation/security/ksecattraccessiblewhenunlockedthisdeviceonly), [status](https://developer.apple.com/documentation/security/adding-a-password-to-the-keychain))
- Biometria: item do Keychain com `SecAccessControl` e `.biometryCurrentSet`, que perde a validade se a biometria mudar. ([doc](https://developer.apple.com/documentation/security/secaccesscontrolcreateflags/biometrycurrentset))
- Cifra e HMAC: CryptoKit. Confira com `isValidAuthenticationCode`. ([doc](https://developer.apple.com/documentation/cryptokit/hmac))
- Token: `SecRandomCopyBytes`, conferindo o retorno. ([doc](https://developer.apple.com/documentation/security/secrandomcopybytes(_:_:_:)))
- Rede: defina `timeoutIntervalForResource`, que cobre a resposta inteira e vem em 7 dias. O de `Request` recomeça a cada dado. ([doc](https://developer.apple.com/documentation/foundation/urlsessionconfiguration/timeoutintervalforresource))
- No macOS, `Process` com programa fixo e `arguments` em lista, que não passa pelo shell, com `--` antes do valor de fora. ([doc](https://developer.apple.com/documentation/foundation/process/arguments))
- Closure guardada em propriedade: `[weak self]`, para não criar ciclo. ([ARC](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/automaticreferencecounting/))
- `Logger` oculta texto e objeto por padrão. Em dado pessoal, use `privacy: .private`, até em número. ([doc](https://developer.apple.com/documentation/os/logger))
- Universal Links: valide cada parâmetro e não apague nem mostre dado sensível direto do link. ([doc](https://developer.apple.com/documentation/xcode/supporting-universal-links-in-your-app))
- Versione o `Package.resolved`. No CI, `xcodebuild -disableAutomaticPackageResolution`. ([doc](https://developer.apple.com/documentation/xcode/building-swift-packages-or-apps-that-use-them-in-continuous-integration-workflows))
- `WKWebView`: libere só seus domínios em `decidePolicyFor`. ([doc](https://developer.apple.com/documentation/webkit/wknavigationdelegate))

## Não faça
- `!`, `try!` ou `as!` em dado de fora: derrubam o app. ([`!`](https://developer.apple.com/documentation/swift/optional), [`try!`](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/errorhandling/), [`as!`](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/typecasting/))
- `&+`, `&-` e `&*` em tamanho ou dinheiro: cortam o valor sem avisar. ([doc](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/advancedoperators/))
- `@unchecked Sendable` para calar o compilador: só com trava ou fila em todo acesso. ([doc](https://developer.apple.com/documentation/swift/sendable))
- Ponteiro `Unsafe*` sem necessidade: o de buffer não confere limite na versão de loja. ([doc](https://developer.apple.com/documentation/swift/unsafemutablebufferpointer))
- Aceitar qualquer certificado no desafio do `URLSession`. Sem motivo, não trate o desafio. ([doc](https://developer.apple.com/documentation/foundation/performing-manual-server-trust-authentication))
- `NSAllowsArbitraryLoads`: desliga o App Transport Security. ([doc](https://developer.apple.com/documentation/bundleresources/information-property-list/nsapptransportsecurity/nsallowsarbitraryloads))
- `NSPredicate(format: "nome == '\(x)'")`. Passe `%@` e o argumento. ([doc](https://developer.apple.com/documentation/foundation/nspredicate/init(format:_:)))

## Exemplo
```swift
import Foundation

struct Pedido: Decodable, Sendable { let id: String; let centavos: Int }
enum ErroPedido: Error { case invalido }

// errado: return try! JSONDecoder().decode(Pedido.self, from: dados)
func lerPedido(_ dados: Data) throws -> Pedido {
    guard dados.count <= 65_536 else { throw ErroPedido.invalido }
    let p = try JSONDecoder().decode(Pedido.self, from: dados)
    guard (1...64).contains(p.id.utf8.count),
          (1...100_000_000).contains(p.centavos) else { throw ErroPedido.invalido }
    return p
}
```

## Muda entre versões
- 6.2 trouxe `-strict-memory-safety`, desligado por padrão, que avisa em cada uso inseguro de memória. ([doc](https://docs.swift.org/compiler/documentation/diagnostics/strict-memory-safety))

## Manual oficial
- https://docs.swift.org/swift-book/
- https://developer.apple.com/documentation/security
