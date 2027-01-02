# Solidity

Conferido em 01/01/2027, para as linhas 0.8.39 e 0.9.0 do compilador e OpenZeppelin Contracts 5.7. Fora da cadeia, leia [ethers.md](ethers.md) e [tron.md](tron.md).

## Faça
- Com OpenZeppelin 5.7, use 0.8.39: o `pragma ^0.8.20` dela recusa a 0.9.0. Sem ela, 0.9.0. Não se espera outra 0.8.x. ([anúncio](https://www.soliditylang.org/blog/2026/12/08/solidity-0.9.0-release-announcement/), [código](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/v5.7.0/contracts/utils/ReentrancyGuard.sol))
- Leia a lista de falhas do compilador. As duas versões têm duas abertas: uma baixa no otimizador Yul e uma muito baixa ao compilar via IR com `type(C).runtimeCode`. A correção vem na 0.9.1, que não saiu. ([falhas](https://docs.soliditylang.org/en/latest/bugs.html))
- Fixe a versão exata no `pragma` e o `evmVersion` da rede de destino. O padrão é `osaka`, e versão errada causa falha estranha. ([compilador](https://docs.soliditylang.org/en/latest/using-the-compiler.html))
- Siga a ordem checagem, efeito e interação. Prefira que a pessoa saque. ([segurança](https://docs.soliditylang.org/en/latest/security-considerations.html))
- Some `nonReentrant`, e `nonReentrantView` na leitura que outro contrato usa. `ReentrancyGuardTransient` exige rede com EIP-1153. ([utils](https://docs.openzeppelin.com/contracts/5.x/api/utils))
- Decida quem chama cada função `external` ou `public`, com `Ownable2Step` ou `AccessControl`. ([acesso](https://docs.openzeppelin.com/contracts/5.x/api/access))
- Dono e pausa em multisig, com `TimelockController` na mudança. ([guia](https://docs.openzeppelin.com/contracts/5.x/access-control), [pausa](https://ethereum.org/developers/docs/smart-contracts/security/))
- Token: `SafeERC20`, com `forceApprove` na aprovação. ([ERC20](https://docs.openzeppelin.com/contracts/5.x/api/token/erc20))
- Multiplique antes de dividir, porque a divisão corta a sobra. ([tipos](https://docs.soliditylang.org/en/latest/types.html)) Não suponha 18 casas: `decimals()` é opcional. ([EIP-20](https://eips.ethereum.org/EIPS/eip-20))
- Proxy: `initializer` na função de início e `_disableInitializers()` no construtor. Não mude ordem nem tipo das variáveis. ([guia](https://docs.openzeppelin.com/upgrades-plugins/writing-upgradeable)) Em UUPS, proteja `_authorizeUpgrade` com `onlyOwner` ou papel. Chame a função de início na mesma transação que cria o proxy. ([proxy](https://docs.openzeppelin.com/contracts/5.x/api/proxy))
- Assinatura: EIP-712 com `chainId` e `verifyingContract` no domínio, e nonce e prazo na mensagem. O padrão não impede repetição. ([EIP-712](https://eips.ethereum.org/EIPS/eip-712))
- Recupere com `ECDSA.recover`, que recusa assinatura maleável e endereço zero. ([cripto](https://docs.openzeppelin.com/contracts/5.x/api/utils/cryptography))
- Oráculo: em `latestRoundData`, exija `answer > 0` e `updatedAt` recente, e use `decimals()`. Em L2, confira também o feed do sequenciador, onde existir, e espere um prazo após a volta. ([L2](https://docs.chain.link/data-feeds/l2-sequencer-feeds), [API](https://docs.chain.link/data-feeds/api-reference), [riscos](https://docs.chain.link/data-feeds/selecting-data-feeds))
- Troca: receba do usuário o mínimo aceito e o prazo, contra sanduíche. ([MEV](https://ethereum.org/developers/docs/mev/))
- Teste com fuzz e invariante no Foundry, como "a soma dos saldos cabe no contrato". ([fuzz](https://www.getfoundry.sh/forge/testing), [invariante](https://www.getfoundry.sh/guides/invariant-testing))
- Antes da rede principal, auditoria independente. Ela não acha tudo. ([ethereum.org](https://ethereum.org/developers/docs/smart-contracts/security/))

## Não faça
- `tx.origin` como permissão. ([segurança](https://docs.soliditylang.org/en/latest/security-considerations.html))
- Ignorar o retorno de `call`. Conta sem código também devolve `true`. ([controle](https://docs.soliditylang.org/en/latest/control-structures.html))
- `transfer` e `send` de ETH: descontinuados, com só 2300 de gás. ([unidades](https://docs.soliditylang.org/en/latest/units-and-global-variables.html))
- `unchecked` sem prova de que não estoura. ([controle](https://docs.soliditylang.org/en/latest/control-structures.html))
- `delegatecall` para endereço vindo de fora: o código roda sobre o seu armazenamento. ([base](https://docs.soliditylang.org/en/latest/introduction-to-smart-contracts.html))
- Preço à vista de um par: empréstimo relâmpago o distorce. ([ethereum.org](https://ethereum.org/developers/docs/smart-contracts/security/))
- Laço sobre lista que cresce sem limite, ou segredo em variável `private`: tudo na cadeia é público. ([segurança](https://docs.soliditylang.org/en/latest/security-considerations.html))
- Sorteio com `block.timestamp` ou `blockhash`. Use [VRF](https://docs.chain.link/vrf). ([unidades](https://docs.soliditylang.org/en/latest/units-and-global-variables.html))
- `keccak256(abi.encodePacked(a, b))` com dois dinâmicos: há colisão. Use `abi.encode`. ([ABI](https://docs.soliditylang.org/en/latest/abi-spec.html))
- `selfdestruct`: desde Cancun, em geral só envia o saldo. ([EIP-6780](https://eips.ethereum.org/EIPS/eip-6780))

## Exemplo
```solidity
// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.39;
import {ReentrancyGuardTransient} from "@openzeppelin/contracts/utils/ReentrancyGuardTransient.sol";
contract Cofre is ReentrancyGuardTransient {
  mapping(address => uint256) public saldo;
  function depositar() external payable { saldo[msg.sender] += msg.value; }
  function sacar(uint256 v) external nonReentrant {
    // errado: envia antes de baixar o saldo
    // msg.sender.call{value: v}(""); saldo[msg.sender] -= v;
    require(saldo[msg.sender] >= v, "saldo");
    saldo[msg.sender] -= v;
    (bool ok, ) = msg.sender.call{value: v}("");
    require(ok, "envio");
  }
}
```

## Muda entre versões
- 0.9.0 removeu o ABI coder v1 e o modificador `virtual`. ([mudanças](https://docs.soliditylang.org/en/latest/090-breaking-changes.html))

## Manual oficial
- [Solidity](https://docs.soliditylang.org/en/latest/)
