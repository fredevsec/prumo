# FastAPI

Conferido em 02/01/2027, para a linha 0.170, com Starlette 1 e Pydantic 2.

**Servidor MCP não herda o login do app.** `app.mcp()`, da 0.169 em diante, ignora `dependencies=[...]`, até as globais. Quem alcança `/mcp` chama as ferramentas. ([doc](https://fastapi.tiangolo.com/tutorial/mcp/))

## Faça
- Em `app.mcp()`, passe sempre `auth=` com um provedor do FastMCP. Dentro da ferramenta, confira permissão e dono do registro. ([doc](https://fastapi.tiangolo.com/tutorial/mcp/))
- Fixe também o Starlette, em 1.11.2 ou mais novo. O FastAPI 0.170.9 aceita desde 1.6.0, que tem falhas conhecidas. ([avisos](https://github.com/Kludex/starlette/security/advisories))
- Exija login no app inteiro com `FastAPI(dependencies=[Depends(usuario_atual)])` ou no `APIRouter`. ([doc](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/))
- Permissão por escopo: `Security(usuario_atual, scopes=["pedidos:ler"])`, conferindo `SecurityScopes` na dependência. ([doc](https://fastapi.tiangolo.com/advanced/security/oauth2-scopes/))
- Modelo de entrada com `ConfigDict(extra="forbid")`. O padrão do Pydantic é `ignore`. ([doc](https://pydantic.dev/docs/validation/latest/api/pydantic/config/))
- Use `strict=True` onde a conversão automática atrapalha, como valor e booleano. ([doc](https://pydantic.dev/docs/validation/latest/api/pydantic/config/))
- Modelo de saída separado, no tipo de retorno ou em `response_model`. Ele filtra o que não foi declarado. ([doc](https://fastapi.tiangolo.com/tutorial/response-model/))
- Defina `max_body_size` no app e um valor maior só na rota de upload. Sem ele, o corpo não tem limite. ([doc](https://fastapi.tiangolo.com/advanced/request-body-limits/))
- Formulário: ajuste `form_limits` (`max_fields`, `max_files`, `max_part_size`). O padrão aceita 1.000 arquivos. ([doc](https://fastapi.tiangolo.com/advanced/request-body-limits/))
- Arquivo grande: `UploadFile`. Com `bytes`, o arquivo todo fica na memória. ([doc](https://fastapi.tiangolo.com/tutorial/request-files/))
- Biblioteca bloqueante: rota com `def`, que roda em outra thread. Dentro de `async def` ela para o servidor. ([doc](https://fastapi.tiangolo.com/async/))
- Use `TrustedHostMiddleware` com `allowed_hosts` fixo. ([doc](https://fastapi.tiangolo.com/advanced/middleware/))
- `SessionMiddleware`: passe `https_only=True`, porque o padrão é `False`. O conteúdo é assinado, mas legível. ([doc](https://starlette.dev/middleware/))
- Senha com `pwdlib` (Argon2) e token com `PyJWT`. Usuário inexistente também passa por um hash falso. ([doc](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/))

## Não faça
- Usar só o `Depends` do FastAPI em parâmetro de ferramenta MCP. O cliente pode preencher o valor, até o usuário atual. ([doc](https://fastapi.tiangolo.com/tutorial/mcp/))
- Ficar entre 0.123.2 e 0.163.1: muitos parâmetros numa requisição travam a CPU. ([aviso](https://github.com/fastapi/fastapi/security/advisories/GHSA-f56c-v883-vx8r))
- Achar que `OAuth2PasswordBearer` valida o token: ele só lê o cabeçalho. ([doc](https://fastapi.tiangolo.com/tutorial/security/first-steps/))
- Decidir permissão por `request.url.path` em middleware: `/admin%0A` já chegou em `/admin` antes do Starlette 1.11.1. Use dependência. ([aviso](https://github.com/Kludex/starlette/security/advisories/GHSA-r9ph-x68w-rx5r))
- Dois parâmetros no mesmo trecho da rota, como `/{ano}-{mes}`, com Starlette abaixo de 1.11.2: trava a CPU. ([aviso](https://github.com/Kludex/starlette/security/advisories/GHSA-c375-xmjr-3hg8))
- Devolver `str(exc)` ou `exc.body` de `RequestValidationError`: vaza arquivo, linha e o dado enviado. ([doc](https://fastapi.tiangolo.com/tutorial/handling-errors/))
- `strict_content_type=False` em serviço local ou interno sem login: abre caminho para CSRF. O tipo `Json` do Pydantic no corpo fura essa conferência mesmo com ela ligada. ([doc](https://fastapi.tiangolo.com/advanced/strict-content-type/))
- Usar `openapi_url=None` como proteção: só esconde a documentação, as rotas continuam lá. Feche em produção e proteja as rotas. ([doc](https://fastapi.tiangolo.com/how-to/conditional-openapi/))
- `--forwarded-allow-ips="*"`: aceita cabeçalho de proxy de qualquer um. ([doc](https://fastapi.tiangolo.com/advanced/behind-a-proxy/))

## Exemplo
```python
# errado: aceita campo a mais e devolve tudo o que está no banco
# @app.post("/usuarios")
# def criar(dados: dict): return salvar(dados)
class UsuarioEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nome: str = Field(max_length=80)

app = FastAPI(dependencies=[Depends(usuario_atual)], max_body_size=1024 * 1024)

@app.post("/usuarios", response_model=UsuarioSaida)
def criar(dados: UsuarioEntrada):
    return salvar(dados)
```

## Muda entre versões
- 0.122: falta de credencial responde 401, antes 403. ([notas](https://fastapi.tiangolo.com/release-notes/))
- 0.132: JSON sem `Content-Type` é recusado por padrão. ([doc](https://fastapi.tiangolo.com/advanced/strict-content-type/))
- 0.160: `extra` do modelo de query vale para todos os parâmetros da rota. ([notas](https://fastapi.tiangolo.com/release-notes/))
- 0.164 e 0.165: chegam `max_body_size` e `form_limits`. ([notas](https://fastapi.tiangolo.com/release-notes/))
- 0.169: chega o servidor MCP. ([doc](https://fastapi.tiangolo.com/tutorial/mcp/))
- 0.170: toda rota `GET` passa a responder `HEAD`. Mais um motivo para `GET` nunca gravar nada. Teste regra de proxy ou firewall que libera por método. ([notas](https://fastapi.tiangolo.com/release-notes/))
- A 0.170 teve 9 correções entre 28 e 31/12/2026. Se não precisa dela, espere assentar. ([notas](https://fastapi.tiangolo.com/release-notes/))
- Versão 0.x: a do meio pode quebrar. Fixe a versão exata. ([doc](https://fastapi.tiangolo.com/deployment/versions/))

## Manual oficial
- Segurança: https://fastapi.tiangolo.com/tutorial/security/
- Avisos: https://github.com/fastapi/fastapi/security/advisories
