# ethers

Conferido em 24/12/2026, para a linha 6.

## Faça
- Assine no servidor, com a chave vinda de cofre ou KMS. No navegador, use `BrowserProvider` e deixe a carteira do usuário assinar. `Wallet` guarda a chave na memória do processo ([doc](https://docs.ethers.org/v6/api/wallet/)).
- Passe todo endereço por `getAddress()`. Ele confere o EIP-55 e recusa maiúscula errada. Endereço todo em minúscula não tem o que conferir, então mostre a forma final para a pessoa confirmar ([doc](https://docs.ethers.org/v6/api/address/)).
- Recuse nome ENS onde você espera endereço. `resolveAddress` aceita os dois ([doc](https://docs.ethers.org/v6/api/address/)).
- Fixe o `chainId` esperado na configuração. Compare com `(await provider.getNetwork()).chainId` e informe `chainId` na transação. O `populateTransaction` recusa se for diferente ([código](https://raw.githubusercontent.com/ethers-io/ethers.js/main/src.ts/providers/abstract-signer.ts)).
- Valor sempre em `bigint`, com `parseUnits(texto, decimais)`. `formatUnits` só para mostrar ([doc](https://docs.ethers.org/v6/api/utils/)).
- Limite `maxFeePerGas` e `gasLimit` com teto seu. `getFeeData()` é só estimativa do nó ([doc](https://docs.ethers.org/v6/api/providers/)).
- Grave no banco a transação assinada, o hash e o nonce **antes** de `broadcastTransaction`. Se cair, reenvie os mesmos bytes, não uma transação nova.
- Reserve o nonce no banco, um por conta. O `NonceManager` conta só na memória e avança mesmo se o envio falhar. Nesse caso, chame `reset()` ([código](https://raw.githubusercontent.com/ethers-io/ethers.js/main/src.ts/providers/signer-noncemanager.ts)).
- Espere `tx.wait(confirmacoes, tempo)` e confira `receipt.status === 1`. O padrão é 1 confirmação, pouco para creditar valor ([doc](https://docs.ethers.org/v6/api/providers/)).
- Trate `TRANSACTION_REPLACED`: se `cancelled` for verdadeiro, o efeito original não aconteceu ([doc](https://docs.ethers.org/v6/api/utils/errors/)).
- Em EIP-712, ponha `chainId` e `verifyingContract` no domínio, e `nonce` e `prazo` na mensagem. O padrão não protege contra repetição ([EIP](https://eips.ethereum.org/EIPS/eip-712)).
- Para saldo e recibo que valem dinheiro, consulte mais de um provedor com `FallbackProvider` e `quorum` ([doc](https://docs.ethers.org/v6/api/providers/fallback-provider/)).

## Não faça
- `Number(valor)` ou `parseFloat` em saldo: perde precisão.
- `staticNetwork: true` com carteira do navegador: o usuário troca de rede e a conferência não roda ([doc](https://docs.ethers.org/v6/api/providers/jsonrpc/)).
- Tratar `TIMEOUT` como falha e enviar de novo: a operação ainda pode ter efeito ([doc](https://docs.ethers.org/v6/api/utils/errors/)).
- Registrar o erro inteiro no log: a mensagem inclui a requisição, que pode levar a chave do provedor ([doc](https://docs.ethers.org/v6/api/utils/errors/)).
- Aceitar assinatura legada sem `chainId` (`v` 27 ou 28): pode ser repetida em outra rede ([EIP-155](https://eips.ethereum.org/EIPS/eip-155)).
- Instalar pacote de nome parecido: `ethers-provider2`, `ethers-providerz` e `ethers-jss` são maliciosos ([aviso](https://github.com/advisories/GHSA-9p3m-hfp2-pjf4)).

## Exemplo
```ts
// errado: valor em number, rede e taxa sem conferir
// await carteira.sendTransaction({ to, value: Number(valor) * 1e18 })

const { chainId } = await provider.getNetwork()
if (chainId !== REDE_ESPERADA) throw new Error('rede errada')
const tx = await carteira.populateTransaction({
  to: getAddress(destino), value: parseEther(valorTexto), chainId, nonce: nonceReservado,
})
if (BigInt(tx.maxFeePerGas ?? tx.gasPrice ?? 0) > TETO_TAXA) throw new Error('taxa acima do teto')
if (BigInt(tx.gasLimit ?? 0) > TETO_GAS) throw new Error('gás acima do teto')
```

## Muda entre versões
- As duas fixam um `ws` com falha de negação de serviço: 8.17.1 na 6.16.0 e 8.21.0 na 6.17.0. A 6.18.0 traz a correção. Pesa em servidor que usa `WebSocketProvider` ([aviso](https://github.com/websockets/ws/security/advisories/GHSA-37g9-w4hg-h9qr), [notas](https://raw.githubusercontent.com/ethers-io/ethers.js/main/CHANGELOG.md)).
- Desde a 6.15.0, assinatura com S não canônico é aceita na leitura e o erro só aparece ao acessar o campo. Não use a assinatura como identificador único ([notas](https://raw.githubusercontent.com/ethers-io/ethers.js/main/CHANGELOG.md)).

## Manual oficial
- [Documentação v6](https://docs.ethers.org/v6/api/providers/) e [erros](https://docs.ethers.org/v6/api/utils/errors/)
