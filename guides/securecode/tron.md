# TronWeb

Conferido em 24/12/2026, para a versão 6 (até a 6.5.3).

## Faça
- No navegador, crie o `TronWeb` sem `privateKey` e peça a assinatura à carteira (TronLink) ([doc](https://developers.tron.network/docs/tronweb-1), [doc](https://tronweb.network/docu/docs/intro/)).
- No servidor, assine fora da aplicação: HSM, carteira física ou processo isolado. Tesouraria com múltiplas assinaturas ([doc](https://developers.tron.network/docs/exchange-wallet-integration)).
- Leia depósito só de bloco solidificado, cerca de um minuto atrás da ponta. Na consulta, use `/walletsolidity/` ou `trx.getTransactionInfo` ([doc](https://developers.tron.network/docs/exchangewallet-integrate-with-the-tron-network), [doc](https://tronweb.network/docu/docs/API%20List/trx/getTransactionInfo/)).
- Só credite contrato com `receipt.result === 'SUCCESS'`. Resposta `{}` quer dizer que o recibo ainda não existe ([doc](https://tronweb.network/docu/docs/API%20List/trx/getTransactionInfo/)).
- TRC20: aceite o evento `Transfer` só de contrato em lista fixa por rede. Confira `topics[0]`, origem, destino e valor ([doc](https://developers.tron.network/docs/exchangewallet-integrate-with-the-tron-network)).
- Chave única do depósito: rede, `txID`, tipo e índice do evento. Uma transação pode ter vários ([doc](https://developers.tron.network/docs/exchange-wallet-integration)).
- Defina `feeLimit` em toda chamada de contrato, em sun (1 TRX = 1.000.000 sun). Estime com `estimateEnergy` ou `triggerConstantContract` e aplique um teto ([doc](https://developers.tron.network/docs/set-feelimit)).
- Valide o destino com `TronWeb.isAddress()` ([código](https://raw.githubusercontent.com/tronprotocol/tronweb/master/src/utils/address.ts)). Ele não diz a rede: mainnet e Shasta usam o mesmo prefixo. Fixe a rede na configuração.
- Guarde `txID`, a transação assinada e `raw_data.expiration` antes de transmitir ([doc](https://developers.tron.network/docs/exchangewallet-integrate-with-the-tron-network)).
- Leia valor grande com `trx.raw`, que devolve texto (6.5.0 ou mais nova). Depois converta para `BigInt` ([doc](https://tronweb.network/docu/docs/API%20List/trx/getTransactionInfo/)).

## Não faça
- Montar outra transação porque a consulta não achou a primeira: ela ainda pode entrar, e o saque sai duas vezes ([doc](https://developers.tron.network/docs/exchangewallet-integrate-with-the-tron-network)).
- Reconhecer USDT pelo nome ou símbolo: token falso usa o mesmo texto. Compare o endereço do contrato.
- Tratar a transmissão aceita como pagamento feito: a execução pode falhar depois e ainda gastar energia ([doc](https://developers.tron.network/docs/set-feelimit)).
- `feeLimit: 100` pensando em TRX: são 0,0001 TRX e a chamada falha por falta de energia ([doc](https://developers.tron.network/docs/set-feelimit)).
- Creditar transação interna com `rejected` verdadeiro ou com origem igual ao destino ([doc](https://developers.tron.network/docs/exchangewallet-integrate-with-the-tron-network)).
- Pôr a chave `TRON-PRO-API-KEY` no pacote do navegador. Passe pelo seu servidor.

## Exemplo
```ts
// errado: credita qualquer contrato que emita Transfer
// for (const ev of info.log) creditar(ev)

if (info.receipt?.result !== 'SUCCESS') return
info.log.forEach((ev, indice) => {
  if (ev.address !== CONTRATO_USDT_HEX) return // fixo por rede
  if (ev.topics[0] !== TOPICO_TRANSFER) return
  const destino = ev.topics[2].slice(-40) // 20 bytes, sem o prefixo 41
  if (!MEUS_ENDERECOS_HEX.has(destino)) return // Transfer para outra pessoa não é depósito
  creditarUmaVez({ rede, txId: info.id, indice, valor: BigInt('0x' + ev.data) })
})
```
Confira o formato do endereço que o seu nó devolve: com ou sem o prefixo `41`.

## Muda entre versões
- 6.5.1: `sign` não altera mais o objeto recebido. Use a transação devolvida ([notas](https://raw.githubusercontent.com/tronprotocol/tronweb/master/CHANGELOG.md)).
- 6.5.2: confere melhor a transação que o nó devolve, e o envio de contrato só vale com `result: true`. Prefira esta ou mais nova, para nó desonesto não trocar a operação ([notas](https://raw.githubusercontent.com/tronprotocol/tronweb/master/CHANGELOG.md)).
- 6.5.3: traz `trx.waitForTransactionReceipt` e exige Node 22.24, 24.24 ou 26.15.1. Projeto em Node 20 precisa subir ([notas](https://raw.githubusercontent.com/tronprotocol/tronweb/master/CHANGELOG.md)).

## Manual oficial
- [TronWeb](https://tronweb.network/docu/docs/intro/) e [limite de taxa](https://developers.tron.network/docs/set-feelimit)
- [Integração de corretora e carteira](https://developers.tron.network/docs/exchangewallet-integrate-with-the-tron-network)
