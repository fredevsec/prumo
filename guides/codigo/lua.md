# Lua bem construído

Conferido em 01/01/2027, para Lua 5.4 e 5.5. [Segurança](../securecode/lua.md) · [Princípios](README.md)

## Comece certo
- Saiba a versão de quem hospeda. Redis usa 5.1, LuaJIT parte da 5.1, Roblox usa Luau. Recurso muda entre elas.
- [Luacheck](https://github.com/lunarmodules/luacheck) no CI pega variável global por engano, o erro mais comum.
- Módulo é uma tabela local devolvida no fim. Nunca escreva em `_G`.

## Faça
- `local` em tudo, inclusive função.
- Recusa esperada devolve [`nil, motivo`](https://www.lua.org/pil/8.3.html). `error` para defeito, com `pcall` só na borda.
- Confira tipo na entrada com `type` e `math.type`.
- Lista sem buraco. [`#` só é certo em sequência](https://www.lua.org/manual/5.4/manual.html#3.4.7).
- Junte texto em laço com `table.concat`.
- Recurso que fecha em [`local x <close>`](https://www.lua.org/manual/5.4/manual.html#3.3.8), da 5.4 em diante.

## Não faça
- `a and b or c` quando `b` pode ser `false` ou `nil`.
- Tirar item da lista durante `ipairs`.
- Contar com a ordem de `pairs`.
- Herança com metatabela para três funções. Tabela e função bastam.

## Exemplo
```lua
local Oficina = {}

function Oficina.ler(entrada)
  if type(entrada) ~= "table" then return nil, "formato" end
  local id, servico = entrada.id, entrada.servico
  if type(id) ~= "string" or not id:find("^[0-9][0-9][0-9][0-9]$") then return nil, "formato" end
  if math.type(servico) ~= "integer" or servico <= 0 then return nil, "formato" end
  return { id = id, servico = servico, prior = false }
end

--- Devolve lista nova, ou nil e o motivo: "nao_encontrado" ou "sem_equipe".
function Oficina.priorizar(carros, id, limite)
  local novos, alvo, ocupadas = {}, nil, 0
  for i, carro in ipairs(carros) do
    novos[i] = { id = carro.id, servico = carro.servico, prior = carro.prior }
    if carro.prior then ocupadas = ocupadas + 1 end
    if carro.id == id then alvo = novos[i] end
  end
  if not alvo then return nil, "nao_encontrado" end
  if not alvo.prior and ocupadas >= limite then return nil, "sem_equipe" end
  alvo.prior = true
  return novos
end
```

```lua teste
local function confere(certo, regra)
  if not certo then error(regra, 2) end
  print("ok " .. regra)
end

local function motivo(_, m) return m end

local fila = { Oficina.ler({ id = "2768", servico = 30 }), (Oficina.ler({ id = "3390", servico = 45 })) }
local uma = Oficina.priorizar(fila, "2768", 1)
confere(#fila == 2 and uma[1].prior and not fila[1].prior, "prioriza sem alterar a lista recebida")
confere(Oficina.priorizar(uma, "2768", 1) ~= nil, "repetir não ocupa outra equipe")
confere(motivo(Oficina.priorizar(uma, "3390", 1)) == "sem_equipe", "recusa sem equipe")
confere(motivo(Oficina.priorizar(fila, "9999", 1)) == "nao_encontrado", "recusa carro desconhecido")
for _, ruim in ipairs({ false, {}, { id = "27", servico = 1 }, { id = "2768\n", servico = 1 }, { id = 2768, servico = 1 },
  { id = "2768", servico = "30" }, { id = "2768", servico = 1.5 }, { id = "2768", servico = 0 } }) do
  confere(motivo(Oficina.ler(ruim)) == "formato", "recusa entrada hostil")
end
```

No módulo real, termine o arquivo com `return Oficina`. `math.type` não existe na 5.1: lá, use `type(x) == "number" and x % 1 == 0`. Para testes, use [busted](https://lunarmodules.github.io/busted/).
