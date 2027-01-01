# C e C++

Conferido em 01/01/2027, para as linhas GCC 14 a 16, Clang 23 e MSVC 14.52, com C23 e C++23.

## Faça
- Código novo que recebe dado de fora: prefira linguagem com memória segura, como Rust ou Go. ([OpenSSF](https://memorysafety.openssf.org/memory-safety-continuum/))
- Use GCC 16.2, 15.3 ou 14.4, Clang 23.1.8, ou correção mais nova. ([GCC](https://gcc.gnu.org/), [LLVM](https://llvm.org/))
- Fixe o padrão: `-std=c23` e `-std=c++23`. No MSVC, `/std:c++23`, e para C só há até `/std:c17` estável. No GCC, C++23 ainda é experimental. ([GCC](https://gcc.gnu.org/projects/cxx-status.html), [MSVC](https://learn.microsoft.com/en-us/cpp/overview/what-s-new-for-msvc))
- Posse com `unique_ptr`, `vector` e RAII, sem `new` e `delete` soltos. Ponteiro cru só observa. Inicialize toda variável. ([R.11, R.20, ES.20](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines))
- Passe buffer como `std::span`, não ponteiro solto. Em `vector`, use `at()`. O `span` do C++23 não tem `at()`: confira o índice. ([span](https://learn.microsoft.com/en-us/cpp/standard-library/span-class))
- Tamanho vindo de fora: no GCC e no Clang em C23, multiplique com `ckd_mul`, de `<stdckdint.h>`. No MSVC, use `SizeTMult`, de `<intsafe.h>`, e recuse se o retorno não for `S_OK`. Ou aloque com `calloc`, que recusa estouro. ([SizeTMult](https://learn.microsoft.com/en-us/windows/win32/api/intsafe/nf-intsafe-sizetmult), [C23](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3220.pdf), [malloc](https://man7.org/linux/man-pages/man3/malloc.3.html))
- Confira `NULL` após `malloc`. Em `snprintf`, negativo é erro, e valor igual ou maior que o buffer é texto cortado. ([snprintf](https://man7.org/linux/man-pages/man3/snprintf.3.html))
- Programa externo: `execve` com caminho fixo, lista de argumentos e `--` antes do valor de fora. ([execve](https://man7.org/linux/man-pages/man2/execve.2.html))
- Arquivo: abra direto e trate o erro, pois conferir o caminho antes dá corrida. `O_NOFOLLOW` só barra link no último trecho. No Linux, `openat2` com `RESOLVE_BENEATH` prende à pasta. ([CWE-367](https://cwe.mitre.org/data/definitions/367.html), [open](https://man7.org/linux/man-pages/man2/open.2.html), [openat2](https://man7.org/linux/man-pages/man2/openat2.2.html))
- Apague segredo com `explicit_bzero` ou, no Windows, `SecureZeroMemory`. `memset_explicit` é do C23 e pode faltar na glibc. ([Linux](https://man7.org/linux/man-pages/man3/memset_explicit.3.html), [Windows](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/legacy/aa366877(v=vs.85)))
- Sorteio: `getrandom` ou `BCryptGenRandom`, conferindo o retorno. ([Linux](https://man7.org/linux/man-pages/man2/getrandom.2.html), [Windows](https://learn.microsoft.com/en-us/windows/win32/api/bcrypt/nf-bcrypt-bcryptgenrandom))
- GCC e Clang: `-O2 -Wall -Wformat=2 -Wconversion -Werror=format-security -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=3 -fstack-protector-strong -fstack-clash-protection -ftrivial-auto-var-init=zero -fPIE -pie -Wl,-z,relro -Wl,-z,now`. `-fPIE -pie` é para executável: em biblioteca, `-fPIC -shared`. Some `-fcf-protection=full` em x86_64 e `-mbranch-protection=standard` em aarch64. As opções `-Wl,-z` valem no Linux, não no macOS. Com sanitizer, tire o `_FORTIFY_SOURCE`. ([OpenSSF](https://best.openssf.org/Compiler-Hardening-Guides/Compiler-Options-Hardening-Guide-for-C-and-C++.html))
- Biblioteca C++ endurecida: `-D_GLIBCXX_ASSERTIONS` na libstdc++ e `-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST` na libc++. ([libstdc++](https://gcc.gnu.org/onlinedocs/libstdc++/manual/using_macros.html), [libc++](https://libcxx.llvm.org/Hardening.html))
- MSVC: `/sdl /guard:cf /analyze`, com `/DYNAMICBASE /CETCOMPAT /GUARD:CF` no ligador. ([guia](https://learn.microsoft.com/en-us/cpp/code-quality/build-reliable-secure-programs))
- No teste, `-fsanitize=address,undefined` e, no Clang, fuzzing com `-fsanitize=fuzzer,address`. ([libFuzzer](https://llvm.org/docs/LibFuzzer.html))
- No CI, `clang-tidy`. O `-fanalyzer` do GCC só serve para C. ([tidy](https://clang.llvm.org/extra/clang-tidy/), [GCC](https://gcc.gnu.org/onlinedocs/gcc/Static-Analyzer-Options.html))

## Não faça
- `gets`, nunca. `strcpy` e `sprintf` com dado de fora: não conhecem o tamanho do destino. ([gets](https://man7.org/linux/man-pages/man3/gets.3.html), [CWE-120](https://cwe.mitre.org/data/definitions/120.html))
- `strncpy` para criar texto: pode ficar sem o zero final. ([doc](https://man7.org/linux/man-pages/man3/strncpy.3.html))
- `printf(texto)`: use `printf("%s", texto)`. ([doc](https://man7.org/linux/man-pages/man3/printf.3.html))
- `system` ou `popen` com dado de fora: passam pelo shell. ([system](https://man7.org/linux/man-pages/man3/system.3.html), [popen](https://man7.org/linux/man-pages/man3/popen.3.html))
- Usar memória já liberada, ou devolver ponteiro, referência ou `span` de variável local. ([CWE-416](https://cwe.mitre.org/data/definitions/416.html), [CWE-562](https://cwe.mitre.org/data/definitions/562.html))
- Contar com comportamento indefinido, como estouro de inteiro com sinal. ([UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html))
- AddressSanitizer em produção: pode enfraquecer o programa. ([doc](https://clang.llvm.org/docs/AddressSanitizer.html))

## Exemplo
```c
// GCC e Clang, -std=c23. No MSVC, troque ckd_mul por SizeTMult
#include <stdckdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int id, qtd; } Item;
// errado: o produto estoura e a leitura passa do fim
// Item *v = malloc(n * sizeof *v); memcpy(v, buf, n * sizeof *v);
Item *copiar(const unsigned char *buf, size_t len, size_t n) {
    size_t total;
    if (n == 0 || ckd_mul(&total, n, sizeof(Item)) || total > len) return NULL;
    Item *v = malloc(total);
    if (v == NULL) return NULL;
    memcpy(v, buf, total);
    return v; // quem chama libera
}
```

## Muda entre versões
- GCC 15 passou o C padrão para `gnu23`, e o 16 passou o C++ para `gnu++20`. ([15](https://gcc.gnu.org/gcc-15/changes.html), [16](https://gcc.gnu.org/gcc-16/changes.html))

## Manual oficial
- [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)
