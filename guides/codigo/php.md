# PHP bem construído

Conferido em 01/01/2027, para PHP 8.3 a 8.6. [Segurança](../securecode/php.md) · [Princípios](README.md)

## Comece certo
- `declare(strict_types=1);` em todo arquivo. Carregamento PSR-4 pelo Composer, `composer.lock` versionado e estilo [PER](https://www.php-fig.org/per/coding-style/).
- [PHPStan](https://phpstan.org/user-guide/rule-levels) no nível mais alto que o projeto aguentar. Em projeto antigo, comece com linha de base e suba.
- Confira a [versão com suporte](https://www.php.net/supported-versions.php).

## Faça
- Tipo em parâmetro, retorno e propriedade. Dado em [`final readonly class`](https://www.php.net/manual/en/language.oop5.basic.php#language.oop5.basic.class.readonly).
- [`enum`](https://www.php.net/manual/en/language.enumerations.php) no lugar de texto ou número solto. [`match`](https://www.php.net/manual/en/control-structures.match.php) no lugar de `switch`: compara com tipo e falha no caso esquecido.
- Exceção própria para recusa de negócio. Converta aviso em exceção no início do programa.
- Dependência pelo construtor. Regra sem ler `$_POST`, sessão ou banco.
- Diga o conteúdo da lista no comentário de tipo: `@param list<Carro> $carros`. O PHPStan confere.
- `DateTimeImmutable` com fuso. Dinheiro em centavos ou com `bcmath`.

## Não faça
- `==`. Use `===` e `in_array(..., true)`.
- `@` para esconder erro, ou `empty()` para conferir entrada, porque `"0"` conta como vazio.
- Vetor associativo passeando pelo sistema todo. Vire objeto na borda.
- Consulta dentro de laço, HTML misturado com regra, classe estática de utilidades.

## Exemplo
```php
<?php
declare(strict_types=1);

final readonly class Carro
{
    private function __construct(public string $id, public int $servico, public bool $prior = false) {}

    /** @throws InvalidArgumentException */
    public static function ler(mixed $entrada): self
    {
        $id = is_array($entrada) ? ($entrada['id'] ?? null) : null;
        $servico = is_array($entrada) ? ($entrada['servico'] ?? null) : null;
        // \z e não $, que aceitaria uma quebra de linha no fim
        if (!is_string($id) || preg_match('/\A[0-9]{4}\z/', $id) !== 1) {
            throw new InvalidArgumentException('id fora do formato');
        }
        if (!is_int($servico) || $servico <= 0) {
            throw new InvalidArgumentException('servico fora do formato');
        }
        return new self($id, $servico);
    }

    public function priorizado(): self
    {
        return new self($this->id, $this->servico, true);
    }
}

enum Motivo
{
    case NaoEncontrado;
    case SemEquipe;

    public function texto(): string
    {
        return match ($this) {
            self::NaoEncontrado => 'Este carro não está na oficina.',
            self::SemEquipe => 'Todas as equipes já têm carro.',
        };
    }
}

final class Recusa extends DomainException
{
    public function __construct(public readonly Motivo $motivo)
    {
        parent::__construct($motivo->texto());
    }
}

/**
 * @param list<Carro> $carros
 * @return list<Carro>
 * @throws Recusa
 */
function priorizar(array $carros, string $id, int $limite): array
{
    $carros = array_values($carros); // depois de array_filter as chaves têm buraco
    $posicao = array_search($id, array_column($carros, 'id'), true);
    if ($posicao === false) {
        throw new Recusa(Motivo::NaoEncontrado);
    }
    $ocupadas = count(array_filter($carros, fn (Carro $c): bool => $c->prior));
    if (!$carros[$posicao]->prior && $ocupadas >= $limite) {
        throw new Recusa(Motivo::SemEquipe);
    }
    $carros[$posicao] = $carros[$posicao]->priorizado(); // a função recebe cópia da lista
    return $carros;
}
```

```php teste
function confere(bool $certo, string $regra): void
{
    if (!$certo) {
        throw new LogicException($regra);
    }
    echo "ok $regra\n";
}

function motivo(callable $fazer): ?Motivo
{
    try {
        $fazer();
    } catch (Recusa $r) {
        return $r->motivo;
    }
    return null;
}

$fila = [Carro::ler(['id' => '2768', 'servico' => 30]), Carro::ler(['id' => '3390', 'servico' => 45])];
$uma = priorizar($fila, '2768', 1);
confere($uma[0]->prior && !$fila[0]->prior, 'prioriza sem alterar a lista recebida');
confere(priorizar($uma, '2768', 1) == $uma, 'repetir não ocupa outra equipe');
confere(motivo(fn () => priorizar($uma, '3390', 1)) === Motivo::SemEquipe, 'recusa sem equipe');
confere(motivo(fn () => priorizar($fila, '9999', 1)) === Motivo::NaoEncontrado, 'recusa carro desconhecido');
$repetida = priorizar([$fila[0], $fila[0]], '2768', 1);
confere(count(array_filter($repetida, fn (Carro $c): bool => $c->prior)) === 1, 'id repetido não passa do limite');
$filtrada = array_filter([$fila[0], ...$fila], fn (int $i): bool => $i > 0, ARRAY_FILTER_USE_KEY);
confere(priorizar($filtrada, '3390', 1)[1]->prior, 'lista filtrada prioriza o carro certo');
foreach ([null, 'x', [], ['id' => "2768\n", 'servico' => 1], ['id' => 2768, 'servico' => 1], ['id' => '2768', 'servico' => '30']] as $ruim) {
    $recusou = false;
    try {
        Carro::ler($ruim);
    } catch (InvalidArgumentException) {
        $recusou = true;
    }
    confere($recusou, 'recusa entrada hostil');
}
```

No projeto, use [PHPUnit](https://docs.phpunit.de/) ou Pest.

## Com Laravel
- Conferência em [Form Request](https://laravel.com/docs/validation#form-request-validation), permissão em Policy, regra em classe própria. Controlador só liga.
- Fora de produção, ligue [`Model::shouldBeStrict()`](https://laravel.com/docs/eloquent#configuring-eloquent-strictness), que acusa consulta em laço.
- Envio e integração vão para [fila](https://laravel.com/docs/queues), com prazo, tentativas e trabalho que pode repetir sem estrago.
