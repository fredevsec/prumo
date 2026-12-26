# bitcoinjs-lib e liquidjs-lib

Conferido em 24/12/2026, para bitcoinjs-lib 5, 6 e 7 e liquidjs-lib 6.0.2-liquid.

## Faça
- Use bitcoinjs-lib 5.2.3, 6.1.10 ou 7.0.5, ou mais nova da mesma linha. Elas corrigem a conferência de prova de trabalho. Antes de 5.2.2, 6.1.9 e 7.0.4, `getFee()`, `getFeeRate()` e o limite de taxa ainda podem ser enganados por uma PSBT de fora ([aviso 1](https://github.com/bitcoinjs/bitcoinjs-lib/security/advisories/GHSA-h52v-8xwg-7j95), [aviso 2](https://github.com/bitcoinjs/bitcoinjs-lib/security/advisories/GHSA-4mfv-5394-26c7)).
- Antes de assinar, busque cada UTXO gasto no seu nó e confira valor e script. Informe `nonWitnessUtxo`. Se vier também `witnessUtxo`, recuse se divergir ([aviso](https://github.com/bitcoinjs/bitcoinjs-lib/security/advisories/GHSA-4mfv-5394-26c7)).
- Confira toda saída em `psbt.txOutputs`: destino, valor e troco para endereço seu. Saída sem `address` é script fora do padrão ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/psbt.ts)).
- Calcule a taxa você mesmo (entradas menos saídas) e aplique um teto do negócio. O padrão `maximumFeeRate` é 5000 sat/vB, e o próprio código diz para não confiar nele ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/psbt.ts)).
- Chame `validateSignaturesOfAllInputs(validador)` antes de finalizar PSBT assinada por outros ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/psbt.ts)).
- Passe a rede sempre: `address.toOutputScript(destino, rede)`. Na bitcoinjs-lib, sem rede vale mainnet ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/address.ts)).
- Liquid: passe a rede também. Sem ela, a biblioteca adivinha pelo prefixo do endereço ([código](https://raw.githubusercontent.com/vulpemventures/liquidjs-lib/master/ts_src/address.ts)).
- Liquid: confira o ativo (`asset`) de cada saída, não só o valor. Use lista fixa de ativos aceitos por rede.
- Liquid: antes de extrair, exija `pset.needsBlinding() === false`. Some entradas e saídas por ativo e limite a taxa por conta própria, porque o `Pset` não confere taxa ([código](https://raw.githubusercontent.com/vulpemventures/liquidjs-lib/master/ts_src/psetv2/pset.ts)).
- Grave o txid e os bytes assinados antes de transmitir. Marque as UTXOs como reservadas na mesma transação do banco.

## Não faça
- `extractTransaction(true)`: desliga a conferência de taxa ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/psbt.ts)).
- Ligar `__UNSAFE_SIGN_NONSEGWIT`: abre a manipulação de taxa em entrada que não é segwit ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/psbt.ts)).
- Assinar com `sighash` pedido por terceiro. Limite à lista permitida, em geral só `SIGHASH_ALL` ou, em Taproot, `SIGHASH_DEFAULT` ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/psbt.ts)).
- Aceitar endereço segwit de versão futura: a biblioteca só avisa no console, e o valor pode se perder ([código](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/ts_src/address.ts)).
- Confiar em `pset.isFullyBlinded()`: no código atual ele sempre devolve `false` ([código](https://raw.githubusercontent.com/vulpemventures/liquidjs-lib/master/ts_src/psetv2/pset.ts)).
- Instalar nome parecido: `bitcoin-main-lib` e `bitcoin-lib-js` são maliciosos ([aviso](https://github.com/advisories/GHSA-2869-rqcg-vfpc)).

## Exemplo
```ts
// errado: confia na taxa e nas saídas que vieram na PSBT
// const tx = psbt.extractTransaction(true)

const entrada = await somarUtxosNoMeuNo(psbt.txInputs) // bigint
const saida = psbt.txOutputs.reduce((s, o) => s + BigInt(o.value), 0n)
const taxa = entrada - saida
if (taxa < 0n || taxa > TETO_TAXA) throw new Error('taxa fora do limite')
conferirDestinos(psbt.txOutputs, pedido)
if (!psbt.validateSignaturesOfAllInputs(validador)) throw new Error('assinatura inválida')
const tx = psbt.finalizeAllInputs().extractTransaction()
```

## Muda entre versões
- 6: `ECPair` e `bip32` saem para os pacotes `ecpair` e `bip32` ([notas](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/CHANGELOG.md)).
- 7: valor de saída e `getFee()` passam de `number` para `bigint`, e o retorno passa de `Buffer` para `Uint8Array` ([notas](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/CHANGELOG.md)).
- liquidjs-lib: o valor no `Pset` ainda é `number`. Exija `Number.isSafeInteger` ([código](https://raw.githubusercontent.com/vulpemventures/liquidjs-lib/master/ts_src/psetv2/pset.ts)).

## Manual oficial
- [README da bitcoinjs-lib](https://raw.githubusercontent.com/bitcoinjs/bitcoinjs-lib/master/README.md), com a orientação de auditar o pacote do npm
- [README da liquidjs-lib](https://raw.githubusercontent.com/vulpemventures/liquidjs-lib/master/README.md)
