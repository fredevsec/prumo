# Dart e Flutter bem construídos

Conferido em 01/01/2027, para Dart 3. [Segurança](../securecode/dart.md) · [Princípios](README.md)

## Comece certo
- `dart format` e `dart analyze` no CI, com [`flutter_lints`](https://pub.dev/packages/flutter_lints) ou `lints` e os modos [`strict-casts`, `strict-inference` e `strict-raw-types`](https://dart.dev/tools/analysis#enabling-additional-type-checks).
- `pubspec.lock` versionado em aplicativo.
- Siga o [guia de estilo](https://dart.dev/effective-dart) e a [arquitetura recomendada](https://docs.flutter.dev/app-architecture/guide): tela, modelo de tela, repositório.

## Faça
- Situações em [`sealed class`](https://dart.dev/language/class-modifiers#sealed) e `switch` de expressão sem `_`.
- Campo `final` e construtor `const`. Lista exposta com `List.unmodifiable`.
- Confira dado de fora com [padrão](https://dart.dev/language/patterns#validating-incoming-json), que testa formato e extrai de uma vez.
- `await` em toda `Future`, ou `unawaited` com motivo. Ligue `unawaited_futures`.
- Libere no `dispose` o que criou: controlador, assinatura, temporizador.

## Não faça
- `!` e `dynamic`. `late` para fugir do nulo.
- Usar `BuildContext` depois de `await` sem conferir [`mounted`](https://dart.dev/tools/linter-rules/use_build_context_synchronously).
- Criar `Future` dentro do `build`. [Cada desenho busca de novo](https://api.flutter.dev/flutter/widgets/FutureBuilder-class.html).
- Método que devolve widget no lugar de [classe de widget](https://docs.flutter.dev/perf/best-practices).
- Conta pesada na thread da tela. Use [`Isolate.run`](https://dart.dev/language/isolates).

## Exemplo
```dart
final class Carro {
  const Carro._(this.id, this.servico, {this.prior = false});

  factory Carro.ler(Object? entrada) => switch (entrada) {
        {'id': final String id, 'servico': final int servico} when _formato.hasMatch(id) && servico > 0 =>
          Carro._(id, servico),
        _ => throw const FormatException('carro fora do formato'),
      };

  static final _formato = RegExp(r'^[0-9]{4}$');

  final String id;
  final int servico;
  final bool prior;

  Carro priorizado() => Carro._(id, servico, prior: true);
}

sealed class Resultado {
  const Resultado();
}

final class Feito extends Resultado {
  Feito(Iterable<Carro> carros) : carros = List.unmodifiable(carros);
  final List<Carro> carros;
}

final class NaoEncontrado extends Resultado {
  const NaoEncontrado();
}

final class SemEquipe extends Resultado {
  const SemEquipe(this.limite);
  final int limite;
}

Resultado priorizar(List<Carro> carros, String id, int limite) {
  final i = carros.indexWhere((c) => c.id == id);
  if (i < 0) return const NaoEncontrado();
  if (!carros[i].prior && carros.where((c) => c.prior).length >= limite) return SemEquipe(limite);
  return Feito([...carros]..[i] = carros[i].priorizado());
}

String explicar(Resultado resultado) => switch (resultado) {
      Feito() => 'Carro priorizado.',
      NaoEncontrado() => 'Este carro não está na oficina.',
      SemEquipe(:final limite) => 'As $limite equipes já têm carro.',
    };
```

```dart teste
void confere(bool certo, String regra) {
  if (!certo) throw StateError(regra);
  print('ok $regra');
}

bool recusa(Object? entrada) {
  try {
    Carro.ler(entrada);
    return false;
  } on FormatException {
    return true;
  }
}

void main() {
  final fila = [Carro.ler({'id': '2768', 'servico': 30}), Carro.ler({'id': '3390', 'servico': 45})];
  final uma = priorizar(fila, '2768', 1) as Feito;
  confere(uma.carros[0].prior && !fila[0].prior, 'prioriza sem alterar a lista recebida');
  confere(priorizar(uma.carros, '2768', 1) is Feito, 'repetir não ocupa outra equipe');
  confere(explicar(priorizar(uma.carros, '3390', 1)) == 'As 1 equipes já têm carro.', 'recusa sem equipe');
  confere(priorizar(fila, '9999', 1) is NaoEncontrado, 'recusa carro desconhecido');
  final repetida = priorizar([fila[0], fila[0]], '2768', 1) as Feito;
  confere(repetida.carros.where((c) => c.prior).length == 1, 'id repetido não passa do limite');
  for (final ruim in [
    null,
    <Object>[],
    {'id': '27', 'servico': 1},
    {'id': '2768\n', 'servico': 1},
    {'id': '2768', 'servico': '30'},
    {'id': '2768', 'servico': 0},
  ]) {
    confere(recusa(ruim), 'recusa entrada hostil');
  }
}
```

No projeto, use [`package:test`](https://pub.dev/packages/test) e [teste de widget](https://docs.flutter.dev/testing/overview).
