# Python

Conferido em 24/12/2026, para a linha 3.12.

## Faça
- Use 3.12.16 ou correção mais nova. A linha só recebe correção de segurança, até outubro de 2028, e só em código-fonte. Confira se a imagem ou a distribuição já traz a correção. ([3.12.16](https://www.python.org/downloads/release/python-31216/))
- Gere token com `secrets.token_urlsafe(32)` e compare com `secrets.compare_digest`. ([secrets](https://docs.python.org/3.12/library/secrets.html))
- Chame programa com `subprocess.run([...], check=True, timeout=N)`, em lista. Sem `check`, a falha passa calada. ([subprocess](https://docs.python.org/3.12/library/subprocess.html))
- Extraia tar com `extractall(destino, filter="data")`, em pasta nova, com limite de quantidade e tamanho. Na 3.12 o padrão ainda é `fully_trusted`. ([tarfile](https://docs.python.org/3.12/library/tarfile.html))
- Em zip, some o tamanho descompactado e limite antes de extrair. `zipfile.Path` não limpa o nome do arquivo. ([zipfile](https://docs.python.org/3.12/library/zipfile.html))
- Leia XML de fora com `defusedxml`. ([xml](https://docs.python.org/3.12/library/xml.html))
- Crie TLS com `ssl.create_default_context()` e passe `server_hostname`. `CERT_REQUIRED` sozinho não confere o nome. ([ssl](https://docs.python.org/3.12/library/ssl.html))
- Guarde senha com Argon2id (`argon2-cffi`). Sem ele, `hashlib.scrypt` com `n=2**17, r=8, p=1`, `maxmem` maior que 128 MB e sal de 16 bytes por senha. ([hashlib](https://docs.python.org/3.12/library/hashlib.html))
- Calcule dinheiro com `Decimal` criado de texto, nunca com `float`. ([decimal](https://docs.python.org/3.12/library/decimal.html))
- Guarde a referência de `asyncio.create_task`. Sem ela, a tarefa pode sumir no meio. ([asyncio](https://docs.python.org/3.12/library/asyncio-task.html))
- Rode script de serviço com `python -I`, ou `-P`, para não importar módulo plantado na pasta atual. ([segurança](https://docs.python.org/3.12/library/security_warnings.html))
- Capture a exceção específica, com `try` curto, e use `raise X from e`. ([PEP 8](https://peps.python.org/pep-0008/))

## Não faça
- `pickle.loads` ou `shelve` em dado de fora: executa código. Prefira JSON. `multiprocessing.Connection.recv` também usa pickle. ([pickle](https://docs.python.org/3.12/library/pickle.html), [segurança](https://docs.python.org/3.12/library/security_warnings.html))
- `eval` ou `exec` com texto de fora: executa código. Para literal simples existe `ast.literal_eval`, com limite de tamanho. ([funções](https://docs.python.org/3.12/library/functions.html))
- `assert` para permissão ou validação: some com `python -O`. ([assert](https://docs.python.org/3.12/reference/simple_stmts.html))
- `random` para token, senha ou sorteio de valor: é previsível. ([segurança](https://docs.python.org/3.12/library/security_warnings.html))
- `shell=True` com texto de fora: injeção de comando. ([subprocess](https://docs.python.org/3.12/library/subprocess.html))
- `tempfile.mktemp`: outro processo pode criar o arquivo antes. Use `mkstemp` ou `NamedTemporaryFile`. ([tempfile](https://docs.python.org/3.12/library/tempfile.html))
- `except:` vazio: esconde falha e captura até `SystemExit`. ([PEP 8](https://peps.python.org/pep-0008/))
- `http.server` em produção. ([segurança](https://docs.python.org/3.12/library/security_warnings.html))

## Exemplo
```python
# errado
# assert usuario.pode_aprovar
# subprocess.run(f"analisar {arquivo}", shell=True)
if not usuario.pode_aprovar:
    raise PermissionError("sem permissão")
subprocess.run(["analisar", "--", arquivo], check=True, timeout=15)
```

## Muda entre versões
- 3.12.16 corrige o filtro `tar` do `tarfile`, e 3.12.15 corrige os filtros `data` e `tar`. ([mudanças](https://docs.python.org/3.12/whatsnew/changelog.html))
- 3.14 passa a usar `filter="data"` por padrão. Escreva o filtro mesmo assim. ([tarfile](https://docs.python.org/3.12/library/tarfile.html))
- 3.12 removeu `distutils` e descontinuou `datetime.utcnow()`. Use `datetime.datetime.now(tz=datetime.UTC)`. ([novidades](https://docs.python.org/3.12/whatsnew/3.12.html))

## Manual oficial
- [Security Considerations](https://docs.python.org/3.12/library/security_warnings.html)
- [PEP 8](https://peps.python.org/pep-0008/)
