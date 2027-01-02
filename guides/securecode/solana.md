# Solana: @solana/web3.js e @solana/kit

Conferido em 24/12/2026, para web3.js 1.x e 3.x e kit até a 8.7.0.

## Faça
- Confira no arquivo de trava se há `@solana/web3.js` 1.95.6 ou 1.95.7. As duas roubam chave privada. Se já rodaram, troque todas as chaves a partir de outra máquina ([aviso](https://github.com/solana-foundation/solana-web3.js/security/advisories/GHSA-jcxm-7wvp-g6p5)).
- Projeto novo: `@solana/kit`. A linha 1.x só recebe correção crítica ([doc](https://raw.githubusercontent.com/solana-foundation/solana-web3.js/main/README.md)).
- Gere a chave como não exportável, que é o padrão de `generateKeyPair()`. No servidor, prefira um assinador ligado a KMS ou HSM ([doc](https://www.solanakit.com/docs/advanced-guides/keypairs)).
- Valor em `bigint`: `lamports(10_000_000n)` ([doc](https://raw.githubusercontent.com/anza-xyz/kit/main/packages/kit/README.md)).
- Para creditar depósito, espere `finalized`. `confirmed` tem voto de 66% ou mais, e `finalized` soma 31 blocos ou mais por cima ([doc](https://docs.anza.xyz/consensus/commitments)).
- Guarde a assinatura (`getSignatureFromTransaction`), os bytes e o `lastValidBlockHeight` antes de enviar. A assinatura já é conhecida nesse momento ([doc](https://www.solanakit.com/docs/advanced-guides/transactions)).
- Passou de `lastValidBlockHeight`, a transação não entra mais, mas pode já ter entrado. O Kit avisa com `SOLANA_ERROR__BLOCK_HEIGHT_EXCEEDED`. Não achar a assinatura não prova que ela não entrou: o nó pode estar atrasado ou sem o histórico. Trate como desconhecido e concilie antes de assinar outra ([doc](https://raw.githubusercontent.com/anza-xyz/kit/main/packages/transaction-confirmation/README.md)).
- Assinatura demorada ou fora da rede: durable nonce, com `AdvanceNonceAccount` como primeira instrução. Proteja a autoridade do nonce, que também saca o saldo da conta ([doc](https://docs.anza.xyz/implemented-proposals/durable-tx-nonces)).
- Token SPL: use `TransferChecked`, que leva o mint e as casas decimais ([doc](https://docs.rs/spl-token/latest/spl_token/instruction/enum.TokenInstruction.html)).
- Token recebido: compare o endereço do mint e o programa dono (Token ou Token-2022) com lista fixa por rede. Os dois programas têm instruções iguais e só o `program_id` muda ([doc](https://www.solana-program.com/docs/token-2022)).
- Token-2022: leia as extensões do mint e recuse as que você não trata, como taxa de transferência, delegado permanente e gancho ([doc](https://www.solana-program.com/docs/token-2022)).
- Confira se a transação falhou (`meta.err`) antes de creditar. Transação com erro também fica registrada.

## Não faça
- Tratar tempo esgotado como falha e reenviar com blockhash novo: a primeira ainda pode entrar, e o pagamento sai duas vezes ([doc](https://raw.githubusercontent.com/anza-xyz/kit/main/packages/transaction-confirmation/README.md)).
- Identificar token por nome ou símbolo: qualquer um cria um mint igual.
- Creditar pelo `amount` pedido em token com taxa de transferência. Use a diferença real de saldo.
- Assinar transação montada por terceiro sem ler programas, contas e valores.
- Exportar bytes da chave: outro código da página ou um log pode levá-los ([doc](https://www.solanakit.com/docs/advanced-guides/keypairs)).
- Dar valor de fora ao `bigint-buffer`, que vem junto com `@solana/spl-token`: há estouro de memória sem correção ([aviso](https://github.com/advisories/GHSA-3gc7-fjrx-p6mg)).

## Exemplo
```ts
// errado: qualquer erro gera outra transação, com outro blockhash
// catch { await enviarPagamento(pedido) }

try {
  await enviarEConfirmar(tx, { commitment: 'finalized' })
} catch (e) {
  if (!isSolanaError(e, SOLANA_ERROR__BLOCK_HEIGHT_EXCEEDED)) throw e // fica pendente
  const status = await consultarStatus(assinatura) // com searchTransactionHistory: true
  if (status) return aguardarFinalized(pedido.id) // pagou ou falhou, só com finalized
  await marcarDesconhecido(pedido.id) // não achou: não assina outra, vai para a conciliação
}
```
Na conciliação, libere outra assinatura só quando tudo isto for verdade. Se algo faltar ou divergir, uma pessoa decide:
- A altura `finalized` já passou de `lastValidBlockHeight` em cada nó consultado.
- Dois provedores independentes, com histórico completo do período, não têm a assinatura.
- O extrato `finalized` da conta que paga não mostra a saída.

Cada pedido tem uma só assinatura em aberto, garantida no banco.

Com durable nonce, troque a primeira condição por esta: o nonce avançou e isso está `finalized`. As outras duas continuam valendo, porque o nonce também avança quando a própria transação antiga entra.

`aguardarFinalized` tem prazo. Se vencer, ou se a transação sumir, o pedido também vira desconhecido.

## Muda entre versões
- 1.x para Kit: `Keypair` vira `CryptoKeyPair` e assinadores, `PublicKey` vira `address()`, e valores viram `bigint` ([guia](https://www.solanakit.com/docs/upgrade-guide)).
- web3.js 3.x: é a linha ativa do pacote e depende do `@solana/kit` ([registro](https://registry.npmjs.org/@solana/web3.js/latest)).
- web3.js 1.x: versões até a 1.91.2 têm queda por entrada não confiável, com correção por linha ([aviso](https://github.com/solana-foundation/solana-web3.js/security/advisories/GHSA-8m45-2rjm-j347)).

## Manual oficial
- [Documentação do Kit](https://www.solanakit.com/docs) e [níveis de confirmação](https://docs.anza.xyz/consensus/commitments)
- [Programa de token](https://www.solana-program.com/docs/token)
