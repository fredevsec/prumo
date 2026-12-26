# Redis

Conferido em 24/12/2026, para as versões 7.0, 7.2 e 7.4.

## Faça
- Deixe a porta fora da internet, com `bind` no endereço interno e `protected-mode yes`. Redis foi feito para rede confiável ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).
- Crie um usuário ACL por serviço, com comandos, chaves e canais próprios. Depois desligue o padrão: `ACL SETUSER default off` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Libere só o necessário: `+get +set +del ~sessao:*`. Se partir de categoria ampla, acrescente `-@dangerous -@admin` no fim, porque a ordem conta ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Separe leitura e escrita com `%R~padrao` e `%W~padrao`, da 7.0 em diante ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Gere a senha com `ACL GENPASS`. No arquivo de ACL, guarde o hash com `#<sha256>` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Ligue TLS com `tls-port 6379` e `port 0`. Mantenha `tls-auth-clients` no padrão, que exige certificado do cliente. Some `tls-replication yes` e `tls-cluster yes` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/encryption/)).
- Script Lua fixo, com chave em `KEYS` e valor em `ARGV` ([doc](https://redis.io/docs/latest/develop/programmability/eval-intro/)).
- Trava: `SET chave token NX PX ms`, com token aleatório. Solte com script que compara o token antes do `DEL` ([doc](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks)).
- Em dinheiro, a trava é só ajuda. A garantia fica no banco, com restrição única ou número de ordem (fencing token) ([doc](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks)).
- Rode com usuário do sistema sem privilégio ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).

## Não faça
- Usar o usuário `default` sem senha: ele nasce com `nopass ~* &* +@all` ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Confiar no padrão de chave para isolar cliente: `FLUSHALL`, `FLUSHDB` e `SWAPDB` ignoram esse padrão ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)).
- Montar o corpo do Lua com texto de fora: vira execução de código e enche o cache de scripts ([doc](https://redis.io/docs/latest/develop/programmability/eval-intro/)).
- Dar `CONFIG` à aplicação: permite gravar arquivo em qualquer pasta do servidor ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).
- `rename-command`: está em desuso. Use ACL ([doc](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)).
- Dar `EVAL` e `EVALSHA` a quem não precisa: a CVE-2025-49844 (crítica) parte de um script Lua ([aviso](https://github.com/redis/redis/security/advisories/GHSA-4789-qfc9-5f9q)).

## Exemplo
```ts
// errado: apaga a trava de outro processo se a sua já venceu
// await redis.del('trava:saque:42')

const SOLTAR = `if redis.call('get', KEYS[1]) == ARGV[1]
then return redis.call('del', KEYS[1]) else return 0 end`
await redis.eval(SOLTAR, 1, 'trava:saque:42', token) // ioredis
```

## Muda entre versões
- 7.0: chegam seletores, `%R~` e `%W~`, bloqueio de subcomando (`-config|set`) e canais negados por padrão. Está sem suporte ([ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/), [prazos](https://endoflife.date/api/redis.json)).
- 7.2: use 7.2.17 ou mais nova. A 7.2.16 corrige um desvio de permissão de chave da ACL em `SORT`, `GEORADIUS` e `XREAD` ([notas](https://raw.githubusercontent.com/redis/redis/7.2/00-RELEASENOTES)).
- 7.4: use 7.4.12 ou mais nova. A mesma correção de ACL está na 7.4.11 ([notas](https://raw.githubusercontent.com/redis/redis/7.4/00-RELEASENOTES)).
- `DELEX` e `SET ... IFEQ` só existem da 8.4 em diante. Na 7, use o script acima ([doc](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks)).

## Manual oficial
- [Segurança](https://redis.io/docs/latest/operate/oss_and_stack/management/security/), [ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/) e [TLS](https://redis.io/docs/latest/operate/oss_and_stack/management/security/encryption/)
