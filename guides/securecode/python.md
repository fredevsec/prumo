# Python

Conferido em 02/01/2027, para a linha 3.15, com o que muda desde a 3.12.

## Faça
- Use 3.15.3, 3.14.11, 3.13.18 ou 3.12.16, ou correção mais nova. Nas linhas 3.12 e 3.13 a correção sai só em código-fonte. Confira se a imagem ou a distribuição já a traz. ([versões](https://www.python.org/downloads/))
- Gere token com `secrets.token_urlsafe(32)` e compare com `secrets.compare_digest`. ([secrets](https://docs.python.org/3.15/library/secrets.html))
- Chame programa com `subprocess.run([...], check=True, timeout=N)`, em lista. Sem `check`, a falha passa calada. ([subprocess](https://docs.python.org/3.15/library/subprocess.html))
- Extraia tar com `extractall(destino, filter="data")`, em pasta nova, com limite de quantidade e tamanho. Até a 3.13 o padrão é `fully_trusted`. ([tarfile](https://docs.python.org/3.15/library/tarfile.html))
- Em zip, some o tamanho descompactado e limite antes de extrair. `zipfile.Path` não limpa o nome do arquivo. ([zipfile](https://docs.python.org/3.15/library/zipfile.html))
- Em XML de fora, confira se `pyexpat.EXPAT_VERSION` é 2.7.2 ou mais nova. Abaixo disso, um arquivo pequeno pode esgotar a memória. Para recusar DTD e entidade, use `defusedxml`. ([xml](https://docs.python.org/3.15/library/xml.html))
- Crie TLS com `ssl.create_default_context()` e passe `server_hostname`. `CERT_REQUIRED` sozinho não confere o nome. ([ssl](https://docs.python.org/3.15/library/ssl.html))
- Guarde senha com Argon2id (`argon2-cffi`). Sem ele, `hashlib.scrypt` com `n=2**17, r=8, p=1`, `maxmem` maior que 128 MB e sal de 16 bytes por senha. ([hashlib](https://docs.python.org/3.15/library/hashlib.html))
- Calcule dinheiro com `Decimal` criado de texto, nunca com `float`. ([decimal](https://docs.python.org/3.15/library/decimal.html))
- Guarde a referência de `asyncio.create_task`. Sem ela, a tarefa pode sumir no meio. ([asyncio](https://docs.python.org/3.15/library/asyncio-task.html))
- Rode script de serviço com `python -I`, ou `-P`, para não importar módulo plantado na pasta atual. ([segurança](https://docs.python.org/3.15/library/security_warnings.html))
- Capture a exceção específica, com `try` curto, e use `raise X from e`. ([PEP 8](https://peps.python.org/pep-0008/))

## Não faça
- `pickle.loads` ou `shelve` em dado de fora: executa código. Prefira JSON. `multiprocessing.Connection.recv` também usa pickle. ([pickle](https://docs.python.org/3.15/library/pickle.html), [segurança](https://docs.python.org/3.15/library/security_warnings.html))
- `eval` ou `exec` com texto de fora: executa código. Para literal simples existe `ast.literal_eval`, com limite de tamanho. ([funções](https://docs.python.org/3.15/library/functions.html))
- `assert` para permissão ou validação: some com `python -O`. ([assert](https://docs.python.org/3.15/reference/simple_stmts.html))
- `random` para token, senha ou sorteio de valor: é previsível. ([segurança](https://docs.python.org/3.15/library/security_warnings.html))
- `shell=True` com texto de fora: injeção de comando. ([subprocess](https://docs.python.org/3.15/library/subprocess.html))
- `tempfile.mktemp`: outro processo pode criar o arquivo antes. Use `mkstemp` ou `NamedTemporaryFile`. ([tempfile](https://docs.python.org/3.15/library/tempfile.html))
- `except:` vazio: esconde falha e captura até `SystemExit`. ([PEP 8](https://peps.python.org/pep-0008/))
- `http.server` em produção. ([segurança](https://docs.python.org/3.15/library/security_warnings.html))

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
- 3.13: a linha agora só recebe correção de segurança, até outubro de 2029. A 3.12 também, até outubro de 2028. ([prazos](https://devguide.python.org/versions/))
- 3.13: saem módulos antigos, como `cgi`, `crypt` e `telnetlib`. ([novidades](https://docs.python.org/3.13/whatsnew/3.13.html))
- 3.14: `extractall` passa a usar `filter="data"` por padrão. Escreva o filtro mesmo assim, para valer em versão antiga. ([tarfile](https://docs.python.org/3.15/library/tarfile.html))
- 3.14: no Linux, `multiprocessing` troca `fork` por `forkserver`. Código que contava com memória herdada falha. ([novidades](https://docs.python.org/3.14/whatsnew/3.14.html))
- 3.14: outro processo com permissão pode injetar código com `sys.remote_exec`. Em produção, desligue com `PYTHON_DISABLE_REMOTE_DEBUG=1`. ([novidades](https://docs.python.org/3.14/whatsnew/3.14.html))
- 3.14: a t-string (`t"..."`) separa texto fixo de valor. Sozinha não protege: quem recebe precisa escapar ou parametrizar. ([novidades](https://docs.python.org/3.14/whatsnew/3.14.html))
- 3.15: `base64.urlsafe_b64decode` aceita texto sem `=`. Dois textos podem virar o mesmo valor, e isso já acontecia antes: `QQ==` e `QR==` dão o mesmo byte. Em bloqueio ou comparação, use os bytes, nunca o texto. Para recusar a forma alternativa, use `b64decode(s, altchars=b'-_', validate=True, canonical=True)`. ([base64](https://docs.python.org/3.15/library/base64.html))
- 3.15.2, 3.14.10, 3.13.18 e 3.12.16: o `ssl` recusa certificados intermediários comprometidos da eMudhra. ([novidades](https://docs.python.org/3.15/whatsnew/3.15.html))

## Manual oficial
- [Security Considerations](https://docs.python.org/3.15/library/security_warnings.html)
- [PEP 8](https://peps.python.org/pep-0008/)
