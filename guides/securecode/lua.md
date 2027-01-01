# Lua

Conferido em 01/01/2027, para as linhas Lua 5.5, 5.4 e 5.1, LuaJIT 2.1 e OpenResty 1.31.

## Faça
- Projeto novo: 5.5.1 ou mais nova. A 5.4 parou na 5.4.9 e a 5.1 na 5.1.5, de 2012: não sai mais versão delas. ([versões](https://www.lua.org/versions.html))
- LuaJIT: ramo `v2.1`, direto do git oficial. Não há pacote de versão. ([situação](https://luajit.org/status.html))
- OpenResty: 1.31.11.1 ou mais nova. ([versões](https://github.com/openresty/openresty/releases)) O nginx até a 1.31.10 tem falhas de memória. ([avisos](https://nginx.org/en/security_advisories.html))
- Declare tudo com `local`. Nome sem declaração vira global. ([manual](https://www.lua.org/manual/5.4/manual.html#3.2)) No OpenResty, ache as globais com `lua-releng`. ([doc](https://github.com/openresty/lua-nginx-module#lua-variable-scope))
- Código de terceiro: isole em processo separado. O LuaJIT não trata fuga do ambiente restrito como falha dele. ([FAQ](https://luajit.org/faq.html#sandbox))
- Dentro do processo, some `load(codigo, nome, "t", env)`, com `env` só do necessário. ([5.4](https://www.lua.org/manual/5.4/manual.html#pdf-load), [LuaJIT](https://luajit.org/extensions.html)) A 5.1 pura ignora o `"t"`: recuse texto que começa com o byte 27 e use `loadstring` com `setfenv`. ([caso](https://luarocks.org/security-incident-september-2026))
- No hospedeiro em C, limite instruções com `lua_sethook` e `LUA_MASKCOUNT`, e memória no alocador de `lua_newstate`. A contagem não corre dentro de função C. ([manual](https://www.lua.org/manual/5.4/manual.html#lua_sethook)) No LuaJIT, código já compilado pelo JIT não passa pelo gancho: desligue com `luaJIT_setmode(L, 0, LUAJIT_MODE_ENGINE | LUAJIT_MODE_OFF)` e não exponha `jit`. ([código](https://github.com/LuaJIT/LuaJIT/blob/v2.1/src/lj_record.c), [C API](https://luajit.org/ext_c_api.html))
- Confira o retorno `nil, mensagem` e use `pcall` onde há `error`. ([livro](https://www.lua.org/pil/8.3.html), [manual](https://www.lua.org/manual/5.4/manual.html#pdf-pcall))
- Segredo no OpenResty: `resty.random.bytes(16, true)`, tratando `nil`. ([doc](https://github.com/openresty/lua-resty-string))
- Redis (Lua 5.1): script fixo, chave em `KEYS` e valor em `ARGV`. ([doc](https://redis.io/docs/latest/develop/programmability/eval-intro/)) Mantenha curto: ele para o servidor, e passar do prazo não o encerra. ([doc](https://redis.io/docs/latest/develop/programmability/)) Veja [redis.md](redis.md).
- Cosocket: `settimeouts(conexão, envio, leitura)`. Vale por operação, não pelo total: confira também um prazo geral e limite o tamanho lido. ([doc](https://github.com/openresty/lua-nginx-module#tcpsocksettimeouts))
- TLS: `sslhandshake(nil, host, true)` com `lua_ssl_trusted_certificate`. Em `resty.redis` e `resty.mysql`, ligue `ssl = true` e `ssl_verify = true`. Os dois vêm desligados. ([doc](https://github.com/openresty/lua-nginx-module#tcpsocksslhandshake), [redis](https://github.com/openresty/lua-resty-redis), [mysql](https://github.com/openresty/lua-resty-mysql))
- LuaRocks: 3.12 ou mais nova. A 3.11.1 e anteriores podem rodar bytecode do servidor na 5.1 e no LuaJIT. ([aviso](https://luarocks.org/security-incident-september-2026)) Fixe versões com `--pin` e guarde o `luarocks.lock`. ([doc](https://github.com/luarocks/luarocks/blob/main/docs/pinning_versions_with_a_lock_file.md))

## Não faça
- `load` ou `loadstring` em dado de fora. O padrão aceita bytecode, e bytecode malicioso derruba o interpretador ou executa código. ([manual](https://www.lua.org/manual/5.4/manual.html#pdf-load), [caso](https://luarocks.org/security-incident-september-2026))
- Pôr `os`, `io`, `debug` ou `ffi` no ambiente restrito. `debug` e `ffi` são inseguras por natureza. ([FAQ](https://luajit.org/faq.html#sandbox))
- `os.execute` e `io.popen` com texto de fora: o comando vai ao shell, sem lista de argumentos. ([manual](https://www.lua.org/manual/5.4/manual.html#pdf-os.execute))
- `math.random` para segredo. ([LuaJIT](https://luajit.org/extensions.html))
- `#t` em lista com `nil` no meio: a contagem pode parar em qualquer buraco. Índice começa em 1. ([manual](https://www.lua.org/manual/5.4/manual.html#3.4.7))
- Dado do pedido em variável de módulo: todos os pedidos do processo a compartilham. ([doc](https://github.com/openresty/lua-nginx-module#data-sharing-within-an-nginx-worker)) Use `local` ou `ngx.ctx`. ([doc](https://github.com/openresty/lua-nginx-module#ngxctx))
- `share_all_vars` em subpedido: ele passa a mexer no `ngx.var` do pedido pai. ([doc](https://github.com/openresty/lua-nginx-module#ngxlocationcapture))
- Chamada que bloqueia, como `os.execute` ou LuaSocket, no pedido. Use cosocket. ([doc](https://github.com/openresty/lua-nginx-module#description))

## Exemplo
`resty.mysql` não tem parâmetro: valide e passe todo valor por `ngx.quote_sql_str`, que segue a regra do MySQL e não serve para outro banco. Não use com o modo `NO_BACKSLASH_ESCAPES`: a aspa deixa de ser escapada. ([doc](https://github.com/openresty/lua-resty-mysql), [função](https://github.com/openresty/lua-nginx-module#ngxquote_sql_str))
```lua
-- errado: "SELECT texto FROM notas WHERE id = " .. ngx.var.arg_id
local function ler_nota(db, id, dono) -- dono vem da sessão
  if type(id) ~= "string" or #id > 18 or not id:match("^%d+$") or not dono then
    return nil, "pedido inválido"
  end
  local res, err = db:query("SELECT texto FROM notas WHERE id = "
    .. ngx.quote_sql_str(id) .. " AND dono_id = "
    .. ngx.quote_sql_str(tostring(dono)))
  if not res then return nil, err end
  return res[1]
end
```

## Muda entre versões
- 5.3 trouxe inteiro de 64 bits, que dá a volta sem erro ao estourar. Na 5.1, todo número é `double`. ([5.4](https://www.lua.org/manual/5.4/manual.html#2.1), [5.1](https://www.lua.org/manual/5.1/manual.html#2.2))
- 5.5: `global` é palavra reservada e, declarada, obriga a declarar as demais. ([manual](https://www.lua.org/manual/5.5/manual.html#2.2))

## Manual oficial
- https://www.lua.org/manual/
- https://github.com/openresty/lua-nginx-module
