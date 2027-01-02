# RabbitMQ

Conferido em 02/01/2027, para a linha 4.4, com o que muda desde a 3.13.

**Use 4.4.2 ou mais nova.** Ela corrige dezenas de falhas. Várias deixam alguém sem login derrubar o nó por falta de memória, pela porta TLS, pela administração ou pelo Web MQTT. O suporte aberto da 4.3 acaba em 31/01/2027 e o da 4.4 em 31/07/2027. O da 3.13 acabou em 2024. ([prazos](https://www.rabbitmq.com/release-information), [avisos](https://github.com/rabbitmq/rabbitmq-server/security/advisories))

## Faça
- Apague o usuário `guest` e crie um usuário por aplicação, com senha gerada ([doc](https://www.rabbitmq.com/docs/production-checklist)).
- Dê permissão por vhost com expressões ancoradas para configurar, escrever e ler. `^$` nega tudo ([doc](https://www.rabbitmq.com/docs/access-control)).
- Separe ambiente ou cliente por vhost. O isolamento é fraco, então quem não confia no outro fica em cluster próprio ([doc](https://www.rabbitmq.com/docs/production-checklist)).
- Ligue `listeners.ssl.default = 5671` e `listeners.tcp = none`. Para exigir certificado do cliente, use `ssl_options.verify = verify_peer` com `ssl_options.fail_if_no_peer_cert = true` ([doc](https://www.rabbitmq.com/docs/ssl)).
- No cliente, confira a cadeia e o nome do servidor. O cliente Java não confere sem configuração ([doc](https://www.rabbitmq.com/docs/ssl)).
- Consuma com confirmação manual (`noAck: false`) e só confirme depois de gravar o resultado ([doc](https://www.rabbitmq.com/docs/confirms)).
- Torne o consumidor idempotente. Mensagem sem confirmação volta para a fila e chega de novo ([doc](https://www.rabbitmq.com/docs/confirms)).
- Publique com `createConfirmChannel` e `waitForConfirms`, `persistent: true` e fila durável ([doc](https://amqp-node.github.io/amqplib/channel_api.html)).
- Use `mandatory: true` e trate o evento `return`. Mensagem sem rota é descartada em silêncio, mesmo com confirmação ([doc](https://www.rabbitmq.com/docs/publishers)).
- Defina `prefetch`. De 100 a 300 costuma servir ([doc](https://www.rabbitmq.com/docs/confirms)).
- Em quorum queue, configure sempre a fila de mensagens mortas. Sem ela, a mensagem que passa de 20 entregas é apagada. No padrão, o envio para a fila de mortas ainda pode perder mensagem. Se ela não pode sumir, ligue `at-least-once` com overflow `reject-publish`. Fila que já existe não aceita argumento novo: use policy ([doc](https://www.rabbitmq.com/docs/quorum-queues)).
- Trate o segredo do Erlang (cookie) como senha e feche as portas entre nós para fora do cluster ([doc](https://www.rabbitmq.com/docs/production-checklist)).

## Não faça
- `nack` ou `reject` sem reenfileirar em fila sem Dead Letter Exchange: a mensagem é descartada ([doc](https://www.rabbitmq.com/docs/confirms)).
- `loopback_users = none`: libera o `guest`, de senha conhecida, pela rede ([doc](https://www.rabbitmq.com/docs/access-control)).
- `nack` com `requeue` ligado em todo erro: cria laço sem fim. No `amqplib` esse é o padrão ([doc](https://amqp-node.github.io/amqplib/channel_api.html)).
- Confirmação automática em mensagem que importa: ela se perde se o processo cair ([doc](https://www.rabbitmq.com/docs/confirms)).
- Expor a interface de administração: até a 4.0.7, e em toda a 3.13 aberta, o log podia guardar usuário e senha do Basic Auth. A 4.4.2 fecha outras falhas da API HTTP ([aviso](https://github.com/rabbitmq/rabbitmq-server/security/advisories/GHSA-gh3x-4x42-fvq8)).
- Ignorar o evento `error` do canal e da conexão: sem tratamento, derruba o processo ([doc](https://amqp-node.github.io/amqplib/channel_api.html)).

## Exemplo
```ts
await canal.assertExchange('saques.falhas', 'fanout', { durable: true })
await canal.assertQueue('saques.mortas', { durable: true, arguments: { 'x-queue-type': 'quorum' } })
await canal.bindQueue('saques.mortas', 'saques.falhas', '')
// errado: fila sem deadLetterExchange. O nack abaixo apagaria a mensagem
await canal.assertQueue('saques', {
  durable: true,
  arguments: {
    'x-queue-type': 'quorum', // copiada em vários nós
    'x-dead-letter-strategy': 'at-least-once', // não perde no caminho para a fila de mortas
    'x-overflow': 'reject-publish', // exigido pela linha acima
  },
  deadLetterExchange: 'saques.falhas',
})

canal.consume('saques', async (msg) => {
  if (!msg) return // consumidor cancelado pelo servidor
  // errado: canal.ack(msg) aqui, antes de processar
  try {
    await processarUmaVez(msg.properties.messageId, msg.content)
    canal.ack(msg)
  } catch {
    canal.nack(msg, false, false) // vai para a fila de mensagens mortas
  }
}, { noAck: false })
```

## Muda entre versões
- 4.0: fila clássica deixa de ter cópia em outro nó. Mensagem que não pode sumir vai para quorum queue ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.0.1.md)).
- 4.0: quorum queue passa a ter limite padrão de 20 entregas. Depois disso a mensagem vai para a fila de mortas, ou é apagada se não houver uma ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.0.1.md)).
- 4.0: mensagem acima de 16 MiB é recusada por padrão. Guarde o arquivo fora e mande só o identificador ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.0.1.md)).
- 4.3: `basic.nack` deixa de contar para o limite de entregas e pode repetir sem fim. Para mensagem venenosa, use `basic.reject` com `requeue` ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.3.0.md)).
- 4.3: fila não durável e não exclusiva vem desligada, e só dá para chegar nela vindo da 4.2 ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.3.0.md)).
- 4.4: a descoberta OpenID exige HTTPS e `issuer` igual ao endereço usado. Corrija o provedor em vez de desligar `verify_issuer` e `verify_https_endpoints` ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.4.0.md)).
- 4.4: gerar hash de senha virou `POST /api/auth/hash_password`, com a senha no corpo. Antes ela ia no endereço e podia parar em log ([notas](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.4.0.md)).

## Manual oficial
- [Guia de produção](https://www.rabbitmq.com/docs/production-checklist), [controle de acesso](https://www.rabbitmq.com/docs/access-control), [TLS](https://www.rabbitmq.com/docs/ssl) e [avisos](https://www.rabbitmq.com/security)
