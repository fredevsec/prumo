# RabbitMQ

Conferido em 24/12/2026, para a linha 3.13.

A 3.13 perdeu o suporte aberto em 30/09/2024. A última versão aberta é a 3.13.7. As correções posteriores da 3.13 são só para cliente comercial ([prazos](https://www.rabbitmq.com/release-information), [avisos](https://www.rabbitmq.com/security)). Projeto novo começa na 4.x. Projeto em 3.x precisa de plano de migração.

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
- Na 3.13, defina `x-delivery-limit` e fila de mensagens mortas na quorum queue. Nessa versão não há limite padrão ([doc](https://www.rabbitmq.com/docs/quorum-queues)).
- Trate o segredo do Erlang (cookie) como senha e feche as portas entre nós para fora do cluster ([doc](https://www.rabbitmq.com/docs/production-checklist)).

## Não faça
- `nack` ou `reject` sem reenfileirar em fila sem Dead Letter Exchange: a mensagem é descartada ([doc](https://www.rabbitmq.com/docs/confirms)).
- `loopback_users = none`: libera o `guest`, de senha conhecida, pela rede ([doc](https://www.rabbitmq.com/docs/access-control)).
- `nack` com `requeue` ligado em todo erro: cria laço sem fim. No `amqplib` esse é o padrão ([doc](https://amqp-node.github.io/amqplib/channel_api.html)).
- Confirmação automática em mensagem que importa: ela se perde se o processo cair ([doc](https://www.rabbitmq.com/docs/confirms)).
- Expor a interface de administração: na 3.13.7 o log pode guardar usuário e senha do Basic Auth ([aviso](https://github.com/rabbitmq/rabbitmq-server/security/advisories/GHSA-gh3x-4x42-fvq8)).
- Ignorar o evento `error` do canal e da conexão: sem tratamento, derruba o processo ([doc](https://amqp-node.github.io/amqplib/channel_api.html)).

## Exemplo
```ts
await canal.assertExchange('saques.falhas', 'fanout', { durable: true })
await canal.assertQueue('saques.mortas', { durable: true })
await canal.bindQueue('saques.mortas', 'saques.falhas', '')
// errado: fila sem deadLetterExchange. O nack abaixo apagaria a mensagem
await canal.assertQueue('saques', { durable: true, deadLetterExchange: 'saques.falhas' })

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
- 4.0: quorum queue passa a ter limite padrão de 20 entregas ([doc](https://www.rabbitmq.com/docs/quorum-queues)).
- 4.3: `basic.nack` deixa de contar para esse limite. Use `basic.reject` para mensagem venenosa ([doc](https://www.rabbitmq.com/docs/quorum-queues)).
- 4.3: fila não durável e não exclusiva vem desligada por padrão ([doc](https://www.rabbitmq.com/docs/production-checklist)).

## Manual oficial
- [Guia de produção](https://www.rabbitmq.com/docs/production-checklist), [controle de acesso](https://www.rabbitmq.com/docs/access-control), [TLS](https://www.rabbitmq.com/docs/ssl) e [avisos](https://www.rabbitmq.com/security)
