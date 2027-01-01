# PHP

Conferido em 31/12/2026, para as linhas 8.3 a 8.6.

## Faça
- Use 8.3.38, 8.4.29, 8.5.14, 8.6.1 ou correção mais nova da mesma linha. As quatro saíram em 17/12/2026 com correção de segurança. ([mudanças](https://www.php.net/ChangeLog-8.php))
- Planeje a troca: a segurança acaba em 31/12 de 2027 (8.3), 2028 (8.4), 2029 (8.5) e 2030 (8.6). A 8.2 já saiu da lista. ([versões](https://www.php.net/supported-versions.php))
- No PDO com MySQL, desligue `PDO::ATTR_EMULATE_PREPARES`, que vem ligado. Na emulação o PHP monta o SQL como texto, e com `gb18030` isso já deu injeção. ([aviso](https://github.com/php/php-src/security/advisories/GHSA-2pc2-jj6q-5rph))
- Guarde senha com `password_hash($senha, PASSWORD_ARGON2ID)` e confira com `password_verify`. Se a compilação não tiver Argon2id, siga `autenticacao.md`. Bcrypt, o padrão da função, só em legado, recusando senha acima de 72 bytes, porque ele corta o resto. ([password_hash](https://www.php.net/manual/en/function.password-hash.php))
- Na sessão, ligue `use_strict_mode`, `cookie_secure`, `cookie_httponly` e `cookie_samesite`. ([sessão](https://www.php.net/manual/en/session.security.ini.php))
- Chame `session_regenerate_id()` após o login, antes de gravar o usuário em `$_SESSION`. ([gestão](https://www.php.net/manual/en/features.session.security.management.php))
- Ponha `declare(strict_types=1)` em cada arquivo: vale só para as chamadas feitas nele. ([tipos](https://www.php.net/manual/en/language.types.declarations.php))
- Compare com `===`, passe `true` no terceiro parâmetro de `in_array` e use `hash_equals` para token. ([in_array](https://www.php.net/manual/en/function.in-array.php), [hash_equals](https://www.php.net/manual/en/function.hash-equals.php))
- Receba upload com `move_uploaded_file` e nome novo, pois ele sobrescreve o destino. Veja o tipo com Fileinfo, não com `getimagesize`. ([mover](https://www.php.net/manual/en/function.move-uploaded-file.php), [getimagesize](https://www.php.net/manual/en/function.getimagesize.php))
- Chame programa fixo com `proc_open` e comando em lista, que não passa pelo shell, com `--` antes do valor de fora. No Windows, não passe dado de fora a `.bat` ou `.cmd`. ([proc_open](https://www.php.net/manual/en/function.proc-open.php))
- Em produção, `display_errors=Off`, `log_errors=On` e `expose_php=Off`. ([erros](https://www.php.net/manual/en/errorfunc.configuration.php), [expose_php](https://www.php.net/manual/en/security.hiding.php))
- Versione o `composer.lock`, publique com `composer install --no-dev` e rode `composer audit`. ([lock](https://getcomposer.org/doc/01-basic-usage.md), [comandos](https://getcomposer.org/doc/03-cli.md))
- Defina `policy.cooldown.period` no Composer, como `"7 days"`: vem desligado. Libere só plugin conhecido em `allow-plugins`. ([config](https://getcomposer.org/doc/06-config.md))

## Não faça
- `unserialize` em dado de fora, nem com `allowed_classes`: pode executar código. Use JSON. ([unserialize](https://www.php.net/manual/en/function.unserialize.php))
- `==` em segredo ou código: `"10" == "1e1"` é verdadeiro. ([comparação](https://www.php.net/manual/en/language.operators.comparison.php))
- `include` com caminho vindo de fora: o arquivo roda como PHP. Deixe `allow_url_include` em 0. ([include](https://www.php.net/manual/en/function.include.php), [opções](https://www.php.net/manual/en/filesystem.configuration.php))
- `LIBXML_NOENT`, `LIBXML_DTDLOAD` ou `LIBXML_DTDVALID` em XML de fora: abrem caminho para XXE. ([libxml](https://www.php.net/manual/en/libxml.constants.php))
- Confiar em `escapeshellcmd` ou no quinto argumento de `mail()` com texto de fora: já permitiu injeção de comando. ([aviso](https://github.com/php/php-src/security/advisories/GHSA-8w5p-3fr7-83xp))
- Laravel: `APP_DEBUG=true` em produção ou `{!! !!}` com texto de usuário. ([deploy](https://laravel.com/docs/deployment), [Blade](https://laravel.com/docs/blade))
- WordPress: usar nonce como permissão. Confira `current_user_can()` e monte SQL com `$wpdb->prepare()`. ([nonces](https://developer.wordpress.org/apis/security/nonces/), [prepare](https://developer.wordpress.org/reference/classes/wpdb/prepare/))

## Exemplo
```php
// errado
// $pdo->query("SELECT id FROM notas WHERE id = {$_GET['id']}");
$pdo = new PDO($dsn, $usuario, $senha, [
    PDO::ATTR_EMULATE_PREPARES => false,
]);
$st = $pdo->prepare('SELECT id FROM notas WHERE id = ? AND dono_id = ?');
$st->execute([$id, $_SESSION['usuario_id']]);
```

## Muda entre versões
- 8.6 liga por padrão o modo estrito e o `HttpOnly` da sessão, com `SameSite=Lax`. Antes dela, configure. ([8.6](https://www.php.net/manual/en/migration86.incompatible.php))
- 8.5 descontinuou o DSN `uri:` do PDO, por segurança. ([8.5](https://www.php.net/manual/en/migration85.deprecated.php))
- 8.4 subiu o custo padrão do bcrypt de 10 para 12. ([password_hash](https://www.php.net/manual/en/function.password-hash.php))

## Manual oficial
- [Segurança](https://www.php.net/manual/en/security.php)
- [Avisos do php-src](https://github.com/php/php-src/security/advisories)
