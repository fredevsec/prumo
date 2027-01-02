# Rust bem construído

Conferido em 01/01/2027, para Rust 1.101, edição 2024. [Segurança](../securecode/rust.md) · [Princípios](README.md)

## Comece certo
- `cargo fmt`, [`cargo clippy -- -D warnings`](https://doc.rust-lang.org/clippy/usage.html) e testes no CI. `Cargo.lock` versionado em programa.
- Regra em `lib.rs`, `main.rs` só monta. Módulo por assunto, tudo privado até precisar de `pub`.
- Em programa, [`#![forbid(unsafe_code)]`](https://doc.rust-lang.org/reference/attributes/diagnostics.html#lint-check-attributes) até existir motivo medido.

## Faça
- Use [`enum`](https://doc.rust-lang.org/book/ch06-00-enums.html) com dado para cada situação e `match` sem `_` nos tipos do projeto. Caso novo quebra o build.
- Tipo próprio com campo privado e construtor que confere. Depois disso, ninguém confere de novo.
- Recusa em `Result` com enum de erro. Biblioteca expõe o enum, programa pode usar um tipo único com contexto. `?` repassa.
- Receba `&str` e `&[T]`, devolva tipo com dono. Veja as [diretrizes de API](https://rust-lang.github.io/api-guidelines/).
- Prefira iterador a índice. Índice fora do limite derruba.
- Em `async`, trabalho bloqueante vai para [`spawn_blocking`](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html), e nenhuma trava comum atravessa `.await`.

## Não faça
- `unwrap` fora de teste. Quando for impossível falhar, `expect` diz por quê.
- `clone()` para calar o compilador sem entender de quem é o dado.
- `Rc<RefCell<_>>` ou `Arc<Mutex<_>>` como primeira ideia. Reveja quem é dono.
- Tempo de vida e genérico que um tipo com dono resolveria.
- `as` entre números. Use `try_from`, que recusa em vez de cortar.

## Exemplo
```rust
use std::fmt;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Carro {
    id: String,
    servico: u32,
    prior: bool,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Recusa {
    Formato(&'static str),
    NaoEncontrado,
    SemEquipe { limite: usize },
}

impl fmt::Display for Recusa {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Formato(campo) => write!(f, "{campo} fora do formato"),
            Self::NaoEncontrado => write!(f, "este carro não está na oficina"),
            Self::SemEquipe { limite } => write!(f, "as {limite} equipes já têm carro"),
        }
    }
}

impl std::error::Error for Recusa {}

impl Carro {
    pub fn ler(id: &str, servico: &str) -> Result<Self, Recusa> {
        if id.len() != 4 || !id.bytes().all(|b| b.is_ascii_digit()) {
            return Err(Recusa::Formato("id"));
        }
        let servico: u32 = servico.parse().map_err(|_| Recusa::Formato("servico"))?;
        if servico == 0 {
            return Err(Recusa::Formato("servico"));
        }
        Ok(Self { id: id.to_owned(), servico, prior: false })
    }

    pub fn prior(&self) -> bool {
        self.prior
    }

    pub fn servico(&self) -> u32 {
        self.servico
    }
}

pub fn priorizar(carros: &[Carro], id: &str, limite: usize) -> Result<Vec<Carro>, Recusa> {
    let ocupadas = carros.iter().filter(|c| c.prior).count();
    let mut novos = carros.to_vec();
    let carro = novos.iter_mut().find(|c| c.id == id).ok_or(Recusa::NaoEncontrado)?;
    if !carro.prior && ocupadas >= limite {
        return Err(Recusa::SemEquipe { limite });
    }
    carro.prior = true;
    Ok(novos)
}
```

```rust teste
#[cfg(test)]
mod testes {
    use super::*;

    fn fila() -> Vec<Carro> {
        vec![Carro::ler("2768", "30").unwrap(), Carro::ler("3390", "45").unwrap()]
    }

    #[test]
    fn prioriza_sem_alterar_a_lista_recebida() {
        let antes = fila();
        let depois = priorizar(&antes, "2768", 1).unwrap();
        assert!(depois[0].prior() && !antes[0].prior());
        assert_eq!(priorizar(&depois, "2768", 1).unwrap(), depois);
        assert_eq!(depois[0].servico(), 30);
    }

    #[test]
    fn recusa_com_motivo() {
        assert_eq!(priorizar(&fila(), "9999", 1), Err(Recusa::NaoEncontrado));
        let erro = priorizar(&fila(), "2768", 0).unwrap_err();
        assert_eq!(erro.to_string(), "as 0 equipes já têm carro");
    }

    #[test]
    fn id_repetido_nao_passa_do_limite() {
        let repetida = [fila()[0].clone(), fila()[0].clone()];
        assert_eq!(priorizar(&repetida, "2768", 1).unwrap().iter().filter(|c| c.prior()).count(), 1);
    }

    #[test]
    fn recusa_entrada_hostil() {
        for (id, servico) in [("", "1"), ("27", "1"), ("27a8", "1"), ("2768", "0"), ("2768", "-1"), ("2768", "99999999999")] {
            assert!(Carro::ler(id, servico).is_err(), "aceitou {id:?} {servico:?}");
        }
    }
}
```

## Confira
`cargo test`, `cargo clippy` e [`cargo audit`](https://rustsec.org/) nas dependências.
