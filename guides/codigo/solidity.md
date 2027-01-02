# Solidity bem construído

Conferido em 01/01/2027, para Solidity 0.9 e 0.8.39. [Segurança](../securecode/solidity.md) · [Princípios](README.md)

Contrato publicado não se corrige como site. Escreva menos, teste mais e peça auditoria antes de pôr valor.

## Comece certo
- Versão exata no `pragma` de contrato e no compilador: 0.9.0 em contrato sem base externa, 0.8.39 com OpenZeppelin 5.7, que ainda recusa a 0.9. [Foundry](https://www.getfoundry.sh/) ou [Hardhat](https://hardhat.org/docs) para compilar e testar.
- Base pronta e auditada, como [OpenZeppelin](https://docs.openzeppelin.com/contracts/), em versão fixa. Não copie e edite.
- Pergunte se precisa estar na rede. Conta, lista e histórico costumam ficar melhor fora.

## Faça
- Siga a [ordem e o estilo](https://docs.soliditylang.org/en/latest/style-guide.html) oficiais e documente com [NatSpec](https://docs.soliditylang.org/en/latest/natspec-format.html).
- [Erro próprio](https://docs.soliditylang.org/en/latest/contracts.html#errors) com dados, no lugar de texto.
- Ordem na função: confere, muda o estado, chama fora.
- `immutable` e `constant` no que não muda. `external` no que só se chama de fora.
- Evento em toda mudança que alguém de fora precise acompanhar.
- Guarde contador em vez de percorrer lista. Lista que cresce um dia não cabe no limite de gás.

## Não faça
- `modifier` com `virtual` ou `override`. A 0.9 [removeu](https://docs.soliditylang.org/en/latest/090-breaking-changes.html). Deixe o modificador fixo chamar uma função `virtual`.
- Laço sobre lista sem teto.
- Contrato atualizável por hábito. Isso cria um dono com poder total.
- Otimizar gás antes de medir, ou `unchecked` e `assembly` sem prova escrita.
- Número solto sem nome nem unidade.

## Exemplo
```solidity
// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.9.0;

/// @title Fila de conserto com limite de equipes
/// @notice Só o encarregado cadastra e prioriza.
contract Oficina {
    enum Situacao { Ausente, Parado, Priorizado }

    error SoEncarregado(address quem);
    error CarroJaExiste(uint16 carro);
    error CarroDesconhecido(uint16 carro);
    error SemEquipe(uint256 limite);

    event CarroEntrou(uint16 indexed carro);
    event CarroPriorizado(uint16 indexed carro);

    address public immutable encarregado;
    uint256 public immutable limite;
    uint256 public ocupadas;
    mapping(uint16 carro => Situacao) public situacao;

    modifier soEncarregado() {
        if (msg.sender != encarregado) revert SoEncarregado(msg.sender);
        _;
    }

    constructor(uint256 limite_) {
        encarregado = msg.sender;
        limite = limite_;
    }

    function entrar(uint16 carro) external soEncarregado {
        if (situacao[carro] != Situacao.Ausente) revert CarroJaExiste(carro);
        situacao[carro] = Situacao.Parado;
        emit CarroEntrou(carro);
    }

    /// @dev Repetir a chamada não ocupa outra equipe.
    function priorizar(uint16 carro) external soEncarregado {
        Situacao atual = situacao[carro];
        if (atual == Situacao.Ausente) revert CarroDesconhecido(carro);
        if (atual == Situacao.Priorizado) return;
        if (ocupadas >= limite) revert SemEquipe(limite);

        ocupadas += 1;
        situacao[carro] = Situacao.Priorizado;
        emit CarroPriorizado(carro);
    }
}
```

## Confira
Teste de unidade, [teste com entrada sorteada e de invariante](https://www.getfoundry.sh/forge/invariant-testing) ("ocupadas nunca passa do limite") e [Slither](https://github.com/crytic/slither). O otimizador e a versão usados no teste são os mesmos da publicação.
