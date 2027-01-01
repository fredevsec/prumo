# Objective-C

Conferido em 01/01/2027, para as linhas Xcode 27 e Clang, com ARC. Leia junto `.claude/rules/securecode/mobile.md`.

## Faça
- Escreva trecho novo em Swift, que confere limite de vetor e uso de memória liberada. Migre uma classe por vez. ([memória](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/memorysafety/), [troca](https://developer.apple.com/documentation/swift/migrating-your-objective-c-code-to-swift))
- Ligue ARC em todo o projeto e o analisador do Clang em todo build (`RUN_CLANG_STATIC_ANALYZER`). ([opções](https://developer.apple.com/documentation/xcode/build-settings-reference))
- Marque o cabeçalho com `NS_ASSUME_NONNULL_BEGIN` e `nullable` no que pode faltar. Sem isso, o Swift recebe opcional implícito. ([doc](https://developer.apple.com/documentation/swift/designating-nullability-in-objective-c-apis))
- Formato de texto é sempre literal: `NSLog(@"%@", texto)`. Vale para `stringWithFormat:`, `appendFormat:` e `predicateWithFormat:`. ([guia](https://developer.apple.com/library/archive/documentation/Security/Conceptual/SecureCodingGuide/Articles/ValidatingInput.html))
- Não registre dado pessoal nem segredo com `NSLog`: antes do iOS 26 e do macOS 26 o texto não é ocultado. Use `os_log` com `%{private}@`. ([notas](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-26-release-notes))
- Arquivo de objetos: `NSSecureCoding` e `unarchivedObjectOfClasses:fromData:error:` com a menor lista de classes. Dentro de `initWithCoder:`, `decodeObjectOfClass:forKey:`. Com `decodeObjectForKey:` e `isKindOfClass:`, o objeto já foi criado quando você confere. ([NSSecureCoding](https://developer.apple.com/documentation/foundation/nssecurecoding))
- `NSPredicate`: valor em `%@`, que põe as aspas sozinho. Nome de campo em `%K`, vindo de lista fixa. ([doc](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/Predicates/Articles/pCreating.html))
- Falha esperada usa `NSError`. Confira o retorno, não o ponteiro de erro. ([doc](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/ErrorHandling/ErrorHandling.html))
- Tamanho de alocação com número de fora: `__builtin_mul_overflow` antes do `malloc`, e recuse se estourar. ([Clang](https://clang.llvm.org/docs/LanguageExtensions.html))
- Keychain: `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` e confira o `OSStatus`. ([acesso](https://developer.apple.com/documentation/security/ksecattraccessiblewhenunlockedthisdeviceonly), [status](https://developer.apple.com/documentation/security/adding-a-password-to-the-keychain))
- `NSURLSession`: defina `timeoutIntervalForResource`, que cobre a resposta inteira e vem em 7 dias. ([doc](https://developer.apple.com/documentation/foundation/urlsessionconfiguration/timeoutintervalforresource))
- Compare HMAC e token com `timingsafe_bcmp`, após conferir que os tamanhos são iguais. Aceite só se o retorno for `0`, que quer dizer igual. ([manual](https://github.com/apple-oss-distributions/Libc/blob/main/string/FreeBSD/timingsafe_bcmp.3))
- Block guardado em propriedade: capture `__weak` de `self`. ([doc](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/WorkingwithBlocks/WorkingwithBlocks.html))
- Estado compartilhado: fila serial ou `@synchronized` sempre com o mesmo objeto, nunca nulo. ([trava](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/Multithreading/ThreadSafety/ThreadSafety.html), [nulo](https://clang.llvm.org/docs/analyzer/checkers.html))
- Ligue `-Wformat-nonliteral`, que vem desligado, e não cale `-Wformat-security` nem `-Warc-retain-cycles`. ([avisos](https://clang.llvm.org/docs/DiagnosticsReference.html))
- Teste com Address, Thread e Undefined Behavior Sanitizer. O Address não vai para produção. ([Xcode](https://developer.apple.com/documentation/xcode/diagnosing-memory-thread-and-crash-issues-early), [ASan](https://clang.llvm.org/docs/AddressSanitizer.html))

## Não faça
- `performSelector:` ou `NSClassFromString` com texto de fora: use um mapa fixo. ([seletor](https://developer.apple.com/documentation/objectivec/nsobjectprotocol/perform(_:)), [classe](https://developer.apple.com/documentation/foundation/nsclassfromstring(_:)))
- `@try`/`@catch` como controle de fluxo: o ARC vaza memória na exceção. ([ARC](https://clang.llvm.org/docs/AutomaticReferenceCounting.html))
- `strcpy`, `strcat`, `sprintf` e `gets`. Use `strlcpy`, `strlcat` e `snprintf`. ([guia](https://developer.apple.com/library/archive/documentation/Security/Conceptual/SecureCodingGuide/Articles/BufferOverflows.html))
- Aceitar qualquer certificado no desafio do `NSURLSession`. Sem motivo, não trate o desafio. ([doc](https://developer.apple.com/documentation/foundation/performing-manual-server-trust-authentication))
- `UIWebView`: descontinuada. Use `WKWebView` e libere só seus domínios no `WKNavigationDelegate`. ([aviso](https://developer.apple.com/documentation/uikit/uiwebview), [doc](https://developer.apple.com/documentation/webkit/wknavigationdelegate))

## Exemplo
```objc
#import <Foundation/Foundation.h>
NS_ASSUME_NONNULL_BEGIN
// errado: [NSString stringWithFormat:@"donoId == '%@'", dono] como formato
NSPredicate *NotaDoDono(NSString *nota, NSString *dono) {
    return [NSPredicate predicateWithFormat:@"notaId == %@ AND donoId == %@", nota, dono];
}
// errado: [NSKeyedUnarchiver unarchiveObjectWithData:dados]
NSString *_Nullable LerNome(NSData *dados, NSError **erro) {
    return [NSKeyedUnarchiver unarchivedObjectOfClass:NSString.class
                                             fromData:dados error:erro];
}
NS_ASSUME_NONNULL_END
```

## Muda entre versões
- `unarchivedObjectOfClass` existe desde o iOS 11. ([doc](https://developer.apple.com/documentation/foundation/nskeyedunarchiver/unarchivedobject(ofclass:from:)))

## Manual oficial
- https://developer.apple.com/documentation/objectivec
