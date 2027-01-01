# Dart e Flutter

Conferido em 31/12/2026, para as linhas Dart 3.14 e Flutter 3.50. Leia junto `.claude/rules/securecode/mobile.md`.

## Faça
- Fique na última estável: só ela recebe correção de segurança. ([Dart](https://dart.dev/security), [Flutter](https://docs.flutter.dev/security))
- Ligue `strict-casts`, `strict-inference` e `strict-raw-types` em `analyzer: language:`. Os três vêm desligados. ([doc](https://dart.dev/tools/analysis))
- Ligue os lints `unawaited_futures` e `use_build_context_synchronously`. ([doc](https://dart.dev/tools/linter-rules/unawaited_futures), [doc](https://dart.dev/tools/linter-rules/use_build_context_synchronously))
- Valide o retorno de `jsonDecode`, que é `dynamic`, com `if (x case {...})`. ([doc](https://dart.dev/language/patterns))
- Trate erro global em `FlutterError.onError` e em `PlatformDispatcher.instance.onError`. O primeiro não vê erro fora dos callbacks do Flutter. ([doc](https://docs.flutter.dev/testing/errors))
- Depois de `await`, confira `mounted` antes de `setState` ou `context`. ([doc](https://dart.dev/tools/linter-rules/use_build_context_synchronously))
- Cancele inscrições e libere recursos em `dispose`. ([doc](https://api.flutter.dev/flutter/widgets/State/dispose.html))
- Token e código aleatório: `Random.secure()`. `Random()` não serve para criptografia. ([doc](https://api.dart.dev/dart-math/Random-class.html))
- `flutter_secure_storage` 11.2: no iOS, use `KeychainAccessibility.unlocked_this_device`, que não migra para outro aparelho. ([doc](https://pub.dev/documentation/flutter_secure_storage/latest/flutter_secure_storage/KeychainAccessibility.html))
- Dê prazo a toda chamada HTTP. `Future.timeout` só para de esperar. Para cancelar, use `AbortableRequest` do `http`. ([doc](https://api.dart.dev/dart-async/Future/timeout.html), [http](https://pub.dev/packages/http))
- No app, versione o `pubspec.lock`. No CI, rode `dart pub get --enforce-lockfile`, que falha se versão ou hash não bater. ([doc](https://dart.dev/tools/pub/private-files), [doc](https://dart.dev/tools/pub/cmd/pub-get))
- Leia os avisos de segurança que o `pub get` mostra. ([doc](https://dart.dev/tools/pub/security-advisories))
- `webview_flutter`: libere só seus domínios em `onNavigationRequest` e valide a mensagem de `addJavaScriptChannel`, que vem da página. ([doc](https://pub.dev/documentation/webview_flutter/latest/webview_flutter/NavigationDelegate/onNavigationRequest.html), [doc](https://pub.dev/documentation/webview_flutter/latest/webview_flutter/WebViewController/addJavaScriptChannel.html))
- No servidor, use `Process.run` com caminho absoluto e argumentos em lista. ([doc](https://api.dart.dev/dart-io/Process/run.html))

## Não faça
- `valor!` para calar o analisador: se for nulo, lança em execução. ([doc](https://dart.dev/null-safety/understanding-null-safety))
- `as Tipo` em dado externo: lança se o tipo for outro. Use `is` ou padrão. ([doc](https://dart.dev/language/operators))
- `unawaited()` em Future que pode falhar: o erro continua sem tratamento. ([doc](https://api.dart.dev/dart-async/unawaited.html))
- `badCertificateCallback` que devolve `true`: aceita certificado não confiável. ([doc](https://api.dart.dev/dart-io/HttpClient/badCertificateCallback.html))
- Segredo em `--dart-define` ou no código. `--obfuscate` com `--split-debug-info` só troca nomes. Guarde cópia dos símbolos para ler os erros. ([doc](https://docs.flutter.dev/deployment/obfuscate), [define](https://dart.dev/libraries/core/environment-declarations))
- `runInShell: true` com dado de fora. No Windows, `.bat` e `.cmd` podem passar pelo shell mesmo com `false`. ([doc](https://api.dart.dev/dart-io/Process/run.html))

## Exemplo
```dart
import 'dart:convert';

typedef Pedido = ({String id, int centavos});
// errado: final p = jsonDecode(corpo) as Map<String, dynamic>;
//         return (id: p['id']!, centavos: p['centavos']!);
Pedido lerPedido(String corpo) {
  final Object? dado = jsonDecode(corpo);
  if (dado case {'id': String id, 'centavos': int centavos}
      when id.isNotEmpty && id.length <= 64 && centavos > 0) {
    return (id: id, centavos: centavos);
  }
  throw const FormatException('pedido inválido');
}
```

## Muda entre versões
- Dart antes de 3.13.7 e Flutter antes de 3.47.8 aceitam certificado forjado no Android, Windows e Linux desatualizado. Atualize, recompile e publique. ([aviso](https://github.com/dart-lang/sdk/security/advisories/GHSA-frr6-h895-5pxp))
- Dart 3.14.5: o `pub` deixa de extrair links simbólicos e físicos de pacotes. O Flutter 3.50.4 ainda traz o 3.14.4. ([Dart](https://github.com/dart-lang/sdk/blob/3.14.5/CHANGELOG.md), [Flutter](https://github.com/flutter/flutter/blob/stable/CHANGELOG.md))
- Flutter 3.50: no Android, a versão de loja ignora rota e entrada vindas de `Intent` de outro app. Link profundo segue aceito, então valide. ([doc](https://docs.flutter.dev/release/breaking-changes/stricter-android-entrypoint-intent-verification))
- `flutter_secure_storage` 11 não lê dado de algoritmo antigo. Vindo da 9, passe antes pela 10. ([notas](https://pub.dev/packages/flutter_secure_storage/changelog))

## Manual oficial
- https://dart.dev/security
- https://docs.flutter.dev/security
