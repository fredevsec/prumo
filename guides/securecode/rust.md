# Rust

Conferido em 24/12/2026, para o canal estável (1.100.1 e 1.101.0). Foco em serviço que guarda chaves.

## Faça
- Guarde segredo em `SecretBox` ou `SecretString` (`secrecy`). O `Debug` sai como `[REDACTED]`, a leitura exige `expose_secret()` e o drop apaga. ([secrecy](https://docs.rs/secrecy/latest/secrecy/struct.SecretBox.html))
- Crie com `SecretBox::init_with_mut`, que preenche direto no heap. `init_with` pode deixar cópia na pilha. ([secrecy](https://docs.rs/secrecy/latest/secrecy/struct.SecretBox.html))
- Em tipo próprio, derive `Zeroize` e `ZeroizeOnDrop`. Em buffer temporário, use `Zeroizing`. ([zeroize](https://docs.rs/zeroize/latest/zeroize/))
- Reserve a capacidade final do `Vec` ou `String` com segredo. Realocar deixa cópia antiga na memória. ([zeroize](https://docs.rs/zeroize/latest/zeroize/))
- Apague a chave também de forma explícita após o uso. O drop pode não rodar. ([ANSSI](https://anssi-fr.github.io/rust-guide/print.html))
- Ponha `#![forbid(unsafe_code)]` na raiz do crate. Se `unsafe` for inevitável, isole atrás de API segura e escreva o contrato. ([Rustonomicon](https://doc.rust-lang.org/nomicon/safe-unsafe-meaning.html), [ANSSI](https://anssi-fr.github.io/rust-guide/print.html))
- Em valor, taxa e saldo, use `checked_add`, `checked_sub` e `checked_mul` e trate o `None`. ([u64](https://doc.rust-lang.org/std/primitive.u64.html))
- Ligue `overflow-checks = true` em `[profile.release]`. O padrão é `false` e a conta dá a volta calada. ([Cargo](https://doc.rust-lang.org/cargo/reference/profiles.html))
- Converta inteiro com `try_from`. `as` para tipo menor corta os bits. ([referência](https://doc.rust-lang.org/reference/expressions/operator-expr.html))
- Compare MAC e token com `subtle::ConstantTimeEq`, em build release. ([subtle](https://docs.rs/subtle/latest/subtle/))
- Devolva `Result` com erro próprio e leia posição com `get`. ([ANSSI](https://anssi-fr.github.io/rust-guide/print.html))
- Versione o `Cargo.lock`, compile com `--locked` e rode `cargo audit` e `cargo deny check` no CI. ([Cargo](https://doc.rust-lang.org/cargo/commands/cargo-build.html), [RustSec](https://rustsec.org/), [cargo-deny](https://embarkstudios.github.io/cargo-deny/))
- No `deny.toml`, ponha `yanked`, `unknown-registry` e `unknown-git` em `"deny"`. O padrão só avisa. ([advisories](https://embarkstudios.github.io/cargo-deny/checks/advisories/cfg.html), [sources](https://embarkstudios.github.io/cargo-deny/checks/sources/cfg.html))

## Não faça
- `#[derive(Debug)]` em struct com chave em texto puro: a chave vai para o log. O próprio `rustls` errou nisso. ([RUSTSEC-2026-0346](https://rustsec.org/advisories/RUSTSEC-2026-0346.html))
- Implementar `ZeroizeOnDrop` na mão sem `Drop`: é só um marcador e nada é apagado. ([RUSTSEC-2026-0590](https://rustsec.org/advisories/RUSTSEC-2026-0590.html))
- `unwrap`, `expect` ou `v[i]` em dado de fora: derruba a tarefa ou o serviço. ([ANSSI](https://anssi-fr.github.io/rust-guide/print.html))
- `mem::forget` e `Box::leak`: o drop não roda e o segredo fica. ([ANSSI](https://anssi-fr.github.io/rust-guide/print.html))
- Implementar `SerializableSecret` ou `CloneableSecret` sem motivo: libera cópia e saída do segredo. ([secrecy](https://docs.rs/secrecy/latest/secrecy/))
- Contar com `zeroize` contra swap, dump ou registrador: ele não faz `mlock`. Trate isso no sistema. ([zeroize](https://docs.rs/zeroize/latest/zeroize/))

## Exemplo
```rust
// errado
// #[derive(Debug, Clone)] struct Chave(Vec<u8>);
// let total = valor + taxa;
use secrecy::SecretBox;
struct Cofre { chave: SecretBox<[u8; 32]> }
fn total(valor: u64, taxa: u64) -> Result<u64, Erro> {
    valor.checked_add(taxa).ok_or(Erro::Estouro)
}
```

## Muda entre versões
- Só a estável mais nova recebe correção. Atualize com frequência. ([versões](https://endoflife.date/api/rust.json))
- Cargo anterior a 1.96.0 aceita link simbólico em crate de registro de terceiros. ([CVE-2026-5223](https://blog.rust-lang.org/2026/05/25/cve-2026-5223/))
- `strict_add` e família existem desde a 1.91: sempre param no estouro. ([u64](https://doc.rust-lang.org/std/primitive.u64.html))
- 1.101 traz `trim-paths`, que tira do binário o caminho da máquina de build. ([1.101](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/))

## Manual oficial
- [Guia seguro da ANSSI](https://anssi-fr.github.io/rust-guide/)
- [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/checklist.html)
