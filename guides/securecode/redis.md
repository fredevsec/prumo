# Redis

Conferido em 02/01/2027, para a linha 8.12, com o que muda desde a 7.2.

## Faça
- Deixe a porta fora da internet, com `bind` no endereço interno e `protected-mode yes`. Redis foi feito para rede confiável ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).
- Crie um usuário ACL por serviço, com comandos, chaves e canais próprios. Depois desligue o padrão: `ACL SETUSER default off` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Libere só o necessário: `+get +set +del ~sessao:*`. Se partir de categoria ampla, acrescente `-@dangerous -@admin` no fim, porque a ordem conta ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Separe leitura e escrita com `%R~padrao` e `%W~padrao`, da 7.0 em diante ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Gere a senha com `ACL GENPASS`. No arquivo de ACL, guarde o hash com `#<sha256>` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Ligue TLS com `tls-port 6379` e `port 0`. Mantenha `tls-auth-clients` no padrão, que exige certificado do cliente. Some `tls-replication yes` e `tls-cluster yes`. Sem `tls-cluster`, a porta interna do cluster não pede autenticação, e quem chega nela entra no cluster ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/encryption/), [notas](https://raw.githubusercontent.com/redis/redis/8.10/00-RELEASENOTES)).
- Script Lua fixo, com chave em `KEYS` e valor em `ARGV` ([doc](https://redis.io/docs/latest/develop/programmability/eval-intro/)).
- Trava: `SET chave token NX PX ms`, com token aleatório. Solte com `DELEX chave IFEQ token`, da 8.4 em diante, ou com script que compara o token antes do `DEL` ([doc](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks)).
- Em dinheiro, a trava é só ajuda. A garantia fica no banco, com restrição única ou número de ordem (fencing token) ([doc](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks)).
- Rode com usuário do sistema sem privilégio ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).

## Não faça
- Usar o usuário `default` sem senha: ele nasce com `nopass ~* &* +@all` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Confiar no padrão de chave para isolar cliente: `FLUSHALL`, `FLUSHDB` e `SWAPDB` ignoram esse padrão ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Montar o corpo do Lua com texto de fora: vira execução de código e enche o cache de scripts ([doc](https://redis.io/docs/latest/develop/programmability/eval-intro/)).
- Dar `RESTORE` à aplicação: a CVE-2026-25243 levava a execução de código por ele ([aviso](https://github.com/redis/redis/security/advisories/GHSA-c8h9-259x-jff4)).
- Dar `CONFIG` à aplicação: permite gravar arquivo em qualquer pasta do servidor ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).
- `rename-command`: está em desuso. Use ACL ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).
- Dar `EVAL` e `EVALSHA` a quem não precisa: a CVE-2025-49844 (crítica) partia de um script Lua ([aviso](https://github.com/redis/redis/security/advisories/GHSA-4789-qfc9-5f9q)).

## Exemplo
```ts
// errado: apaga a trava de outro processo se a sua já venceu
// await redis.del('trava:saque:42')

// 8.4 em diante: só apaga se o token ainda for o seu
await redis.call('DELEX', 'trava:saque:42', 'IFEQ', token) // ioredis

// antes da 8.4, como 7.x e 8.2: o mesmo com script
const SOLTAR = `if redis.call('get', KEYS[1]) == ARGV[1]
then return redis.call('del', KEYS[1]) else return 0 end`
await redis.eval(SOLTAR, 1, 'trava:saque:42', token)
```

## Muda entre versões
- 8.0: a licença passa a ser RSALv2, SSPLv1 ou AGPLv3, à sua escolha. Confira antes de vender o Redis como serviço ([notas](https://raw.githubusercontent.com/redis/redis/8.0/00-RELEASENOTES)).
- 8.0: busca, JSON, séries temporais e filtros vêm juntos, e os comandos deles entram em `@read` e `@write`. Revise a ACL que usa categoria, porque ela passou a liberar mais ([notas](https://raw.githubusercontent.com/redis/redis/8.0/00-RELEASENOTES)).
- 8.4: chegam `DELEX` e `SET ... IFEQ`, que soltam e renovam a trava sem script. Antes disso, o que inclui a 8.2, use o script acima ([doc](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks)).
- Use 8.12.2, 8.10.5 ou 8.2.13, ou mais nova. Elas corrigem comando que rodava como `default` depois de o usuário ser apagado. A 8.12.2 corrige também vazamento entre usuários no `SCRIPT DEBUG` e, no Sentinel, falha que podia levar a execução de código ([8.12](https://raw.githubusercontent.com/redis/redis/8.12/00-RELEASENOTES), [8.10](https://raw.githubusercontent.com/redis/redis/8.10/00-RELEASENOTES), [8.2](https://raw.githubusercontent.com/redis/redis/8.2/00-RELEASENOTES)).
- Com suporte hoje: 8.12, 8.10, 8.2, 7.4 e 7.2. A 8.8 acaba em 29/01/2027. A 8.0, a 8.4 e a 8.6 já acabaram ([prazos](https://endoflife.date/api/redis.json)).
- Se ficar na 7: 7.4.12 ou 7.2.17, ou mais nova. Antes da 7.4.11 e da 7.2.16 havia desvio de permissão de chave em `SORT`, `GEORADIUS` e `XREAD` ([7.4](https://raw.githubusercontent.com/redis/redis/7.4/00-RELEASENOTES), [7.2](https://raw.githubusercontent.com/redis/redis/7.2/00-RELEASENOTES)).

## Manual oficial
- [Segurança](https://redis.io/docs/latest/operate/oss_and_stack/management/security/), [ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/) e [TLS](https://redis.io/docs/latest/operate/oss_and_stack/management/security/encryption/)
