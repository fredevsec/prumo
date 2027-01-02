# Python bem construído

Conferido em 01/01/2027, para Python 3.13 a 3.15. [Segurança](../securecode/python.md) · [Princípios](README.md)

## Comece certo
- Um [`pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) guarda tudo. Ambiente isolado por projeto e arquivo de trava, por exemplo com [uv](https://docs.astral.sh/uv/).
- [Ruff](https://docs.astral.sh/ruff/) formata e analisa. Um verificador de tipos em modo estrito, como [mypy](https://mypy.readthedocs.io/en/stable/getting_started.html), entra no CI.
- Código em `src/nome/`. Roteiro tem `def main()` e `if __name__ == "__main__":`.

## Faça
- Dado de negócio em [`@dataclass(frozen=True, slots=True)`](https://docs.python.org/3/library/dataclasses.html). Entrada de API com Pydantic, na borda.
- Tipos em toda função pública. Receba o geral (`Iterable`, `Sequence`), devolva o exato (`list`).
- Exceção própria para recusa de negócio e `raise ... from erro` ao repassar.
- `with` para arquivo, conexão e trava. `pathlib` para caminho. `encoding="utf-8"` sempre.
- Data com fuso: `datetime.now(UTC)`. Dinheiro em `Decimal` ou centavos.
- Em `asyncio`, [`TaskGroup`](https://docs.python.org/3/library/asyncio-task.html#task-groups) cuida das tarefas e [`asyncio.timeout`](https://docs.python.org/3/library/asyncio-task.html#timeouts) dá o prazo.
- `logging` com nome do módulo. `print` só para saída de roteiro.

## Não faça
- Lista ou dicionário como valor padrão de argumento. Ele é compartilhado entre chamadas.
- `except Exception: pass`, ou `except` sem tipo.
- Função bloqueante dentro de `async`. Use `asyncio.to_thread`.
- `assert` para conferir entrada. Some com `-O`.
- Classe só com métodos estáticos. Módulo já agrupa funções.

## Exemplo
```python
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace


@dataclass(frozen=True, slots=True)
class Carro:
    id: str
    servico: int
    prior: bool = False


class Recusa(Exception):
    """Motivo que pode ser mostrado à pessoa."""


class NaoEncontrado(Recusa):
    pass


class SemEquipe(Recusa):
    pass


def ler_carro(entrada: object) -> Carro:
    if not isinstance(entrada, Mapping):
        raise ValueError("carro precisa ser um objeto")
    id_, servico = entrada.get("id"), entrada.get("servico")
    if not (isinstance(id_, str) and len(id_) == 4 and id_.isascii() and id_.isdigit()):
        raise ValueError("id inválido")
    # bool é um int em Python, por isso a comparação exata
    if type(servico) is not int or servico <= 0:
        raise ValueError("servico inválido")
    return Carro(id_, servico)


def priorizar(carros: Sequence[Carro], id_: str, limite: int) -> list[Carro]:
    posicao = next((i for i, c in enumerate(carros) if c.id == id_), None)
    if posicao is None:
        raise NaoEncontrado("Este carro não está na oficina.")
    if not carros[posicao].prior and sum(c.prior for c in carros) >= limite:
        raise SemEquipe(f"As {limite} equipes já têm carro.")
    novos = list(carros)
    novos[posicao] = replace(novos[posicao], prior=True)
    return novos
```

```python teste
import unittest


class Priorizar(unittest.TestCase):
    fila = (ler_carro({"id": "2768", "servico": 30}), ler_carro({"id": "3390", "servico": 45}))

    def test_prioriza_sem_alterar_a_lista_recebida(self):
        self.assertTrue(priorizar(self.fila, "2768", 1)[0].prior)
        self.assertFalse(self.fila[0].prior)

    def test_recusa_com_motivo(self):
        with self.assertRaises(NaoEncontrado):
            priorizar(self.fila, "9999", 1)
        with self.assertRaises(SemEquipe):
            priorizar(priorizar(self.fila, "2768", 1), "3390", 1)

    def test_repetir_nao_ocupa_outra_equipe(self):
        uma = priorizar(self.fila, "2768", 1)
        self.assertEqual(priorizar(uma, "2768", 1), uma)

    def test_id_repetido_nao_passa_do_limite(self):
        self.assertEqual(sum(c.prior for c in priorizar(self.fila[:1] * 2, "2768", 1)), 1)

    def test_recusa_entrada_hostil(self):
        for ruim in (None, [], {}, {"id": "27", "servico": 1}, {"id": "٢٧٦٨", "servico": 1},
                     {"id": "2768", "servico": "30"}, {"id": "2768", "servico": True}):
            with self.subTest(ruim), self.assertRaises(ValueError):
                ler_carro(ruim)


unittest.main()
```

## Confira
`ruff check`, `ruff format --check`, `mypy --strict` e [pytest](https://docs.pytest.org/en/stable/).
