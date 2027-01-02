# C e C++ bem construídos

Conferido em 01/01/2027, para GCC 16 e Clang 23, com C23 e C++23. [Segurança](../securecode/c-cpp.md) · [Princípios](README.md)

## Comece certo
- `-Wall -Wextra -Wconversion -Werror`, [clang-format](https://clang.llvm.org/docs/ClangFormat.html) e [clang-tidy](https://clang.llvm.org/extra/clang-tidy/).
- Os testes rodam com [AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html) e [UndefinedBehaviorSanitizer](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html).
- CMake por alvo: `target_link_libraries` e `target_compile_features`, nada global.
- Comece em C++ se puder escolher. C fica para núcleo, embutido e interface entre linguagens.

## C++: faça
- Recurso tem dono. [RAII](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#rr-raii): `vector`, `string`, `unique_ptr`. [Nenhum `new` ou `delete`](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#rh-make_unique) solto.
- Classe sem destrutor próprio sempre que possível ([regra do zero](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#rc-zero)).
- Passe [`std::span`](https://en.cppreference.com/w/cpp/container/span) e `std::string_view` para leitura. Nunca guarde, porque não são donos.
- Recusa esperada em [`std::expected`](https://en.cppreference.com/w/cpp/utility/expected). Exceção para o que não deveria acontecer.
- `enum class`, `const` por padrão, `[[nodiscard]]` em resultado que não pode ser ignorado, `explicit` em construtor de um argumento.

## C: faça
- Cada função diz no comentário quem libera. Par `criar` e `destruir`.
- Tamanho viaja junto do ponteiro. Saída por ponteiro, retorno com código de erro em `enum`.
- Um ponto só de limpeza com `goto fim` quando houver vários recursos.
- Estrutura opaca no cabeçalho, conteúdo só no `.c`.

## Não faça
- `shared_ptr` por hábito. Quase sempre há um dono só.
- `using namespace std` em cabeçalho. Macro onde `constexpr` resolve.
- Devolver `string_view` ou referência de valor local.
- Conversão no estilo C em C++. Modelo genérico com um uso só.

## Exemplo em C++
```cpp
#include <algorithm>
#include <cstddef>
#include <expected>
#include <ranges>
#include <span>
#include <string>
#include <string_view>
#include <vector>

enum class Recusa { Formato, NaoEncontrado, SemEquipe };

class Carro {
public:
    [[nodiscard]] static std::expected<Carro, Recusa> ler(std::string_view id, int servico) {
        const auto digito = [](char c) { return c >= '0' && c <= '9'; };
        if (id.size() != 4 || !std::ranges::all_of(id, digito) || servico <= 0) return std::unexpected(Recusa::Formato);
        return Carro{std::string{id}, servico};
    }

    [[nodiscard]] const std::string& id() const noexcept { return id_; }
    [[nodiscard]] int servico() const noexcept { return servico_; }
    [[nodiscard]] bool prior() const noexcept { return prior_; }
    void priorizar() noexcept { prior_ = true; }

    bool operator==(const Carro&) const = default;

private:
    Carro(std::string id, int servico) : id_{std::move(id)}, servico_{servico} {}

    std::string id_;
    int servico_;
    bool prior_ = false;
};

[[nodiscard]] std::expected<std::vector<Carro>, Recusa> priorizar(std::span<const Carro> carros, std::string_view id, std::ptrdiff_t limite) {
    const auto alvo = std::ranges::find(carros, id, &Carro::id);
    if (alvo == carros.end()) return std::unexpected(Recusa::NaoEncontrado);
    if (!alvo->prior() && std::ranges::count_if(carros, &Carro::prior) >= limite) return std::unexpected(Recusa::SemEquipe);

    std::vector<Carro> novos(carros.begin(), carros.end());
    std::ranges::find(novos, id, &Carro::id)->priorizar();
    return novos;
}
```

```cpp teste
#include <cstdlib>
#include <iostream>

static void confere(bool certo, std::string_view regra) {
    if (!certo) {
        std::cerr << "FALHOU " << regra << '\n';
        std::exit(1);
    }
    std::cout << "ok " << regra << '\n';
}

int main() {
    const std::vector fila{Carro::ler("2768", 30).value(), Carro::ler("3390", 45).value()};
    const auto uma = priorizar(fila, "2768", 1).value();
    confere(uma[0].prior() && !fila[0].prior() && uma[0].servico() == 30, "prioriza sem alterar a lista recebida");
    confere(priorizar(uma, "2768", 1) == uma, "repetir não ocupa outra equipe");
    confere(priorizar(uma, "3390", 1).error() == Recusa::SemEquipe, "recusa sem equipe");
    confere(priorizar(fila, "9999", 1).error() == Recusa::NaoEncontrado, "recusa carro desconhecido");
    for (const std::string_view ruim : {"", "27", "27a8", "27680"})
        confere(Carro::ler(ruim, 1).error() == Recusa::Formato, "recusa id hostil");
    confere(!Carro::ler("2768", 0), "recusa serviço zero");
}
```

## Exemplo em C
```c
#include <stdbool.h>
#include <stddef.h>
#include <string.h>

typedef enum { OFC_OK, OFC_FORMATO, OFC_NAO_ENCONTRADO, OFC_SEM_EQUIPE } ofc_estado;

typedef struct {
    char id[5];
    int servico;
    bool prior;
} ofc_carro;

/* Em recusa, *saida não é tocada. */
ofc_estado ofc_ler(const char *id, int servico, ofc_carro *saida) {
    if (!id || !saida || servico <= 0) return OFC_FORMATO;
    for (size_t i = 0; i < 4; i++) {
        if (id[i] < '0' || id[i] > '9') return OFC_FORMATO; /* o '\0' também cai aqui */
    }
    if (id[4] != '\0') return OFC_FORMATO;

    ofc_carro novo = {.servico = servico};
    memcpy(novo.id, id, sizeof novo.id);
    *saida = novo;
    return OFC_OK;
}

/* Altera no lugar. Em recusa, nada muda. A memória é de quem chama. */
ofc_estado ofc_priorizar(ofc_carro *carros, size_t total, const char *id, size_t limite) {
    if (!id || (!carros && total > 0)) return OFC_FORMATO;
    ofc_carro *alvo = NULL;
    size_t ocupadas = 0;
    for (size_t i = 0; i < total; i++) {
        ocupadas += carros[i].prior;
        if (strcmp(carros[i].id, id) == 0) alvo = &carros[i];
    }
    if (!alvo) return OFC_NAO_ENCONTRADO;
    if (!alvo->prior && ocupadas >= limite) return OFC_SEM_EQUIPE;
    alvo->prior = true;
    return OFC_OK;
}
```

```c teste
#include <stdio.h>
#include <stdlib.h>

static void confere(bool certo, const char *regra) {
    if (!certo) {
        fprintf(stderr, "FALHOU %s\n", regra);
        exit(1);
    }
    printf("ok %s\n", regra);
}

int main(void) {
    ofc_carro fila[2];
    confere(ofc_ler("2768", 30, &fila[0]) == OFC_OK && ofc_ler("3390", 45, &fila[1]) == OFC_OK, "lê carro válido");
    confere(ofc_priorizar(fila, 2, "2768", 1) == OFC_OK && fila[0].prior, "prioriza");
    confere(ofc_priorizar(fila, 2, "2768", 1) == OFC_OK, "repetir não ocupa outra equipe");
    confere(ofc_priorizar(fila, 2, "3390", 1) == OFC_SEM_EQUIPE && !fila[1].prior, "recusa sem equipe e não altera");
    confere(ofc_priorizar(fila, 2, "9999", 1) == OFC_NAO_ENCONTRADO, "recusa carro desconhecido");
    confere(ofc_priorizar(fila, 2, NULL, 1) == OFC_FORMATO && ofc_priorizar(NULL, 2, "2768", 1) == OFC_FORMATO, "recusa ponteiro nulo");
    const char *ruins[] = {NULL, "", "27", "27a8", "27680"};
    for (size_t i = 0; i < sizeof ruins / sizeof *ruins; i++) {
        ofc_carro intacto = {.servico = 7};
        confere(ofc_ler(ruins[i], 1, &intacto) == OFC_FORMATO && intacto.servico == 7, "recusa id hostil");
    }
    return 0;
}
```

No projeto, use [GoogleTest](https://google.github.io/googletest/) ou Catch2.
