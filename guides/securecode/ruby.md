# Ruby e Rails

Conferido em 01/01/2027, para as linhas Ruby 4.1, 4.0, 3.4 e 3.3 e Rails 8.1 e 8.0.

## Faça
- Use Ruby 4.1.0, 4.0.10, 3.4.13, 3.3.14 ou correção mais nova da linha. ([versões](https://www.ruby-lang.org/en/downloads/releases/)) A 3.3 acaba por volta de 31/03/2027. ([prazos](https://www.ruby-lang.org/en/downloads/branches/))
- Use Rails 8.1.4.1, com segurança até 10/10/2027. Na 8.0, use 8.0.5.2 e troque já: o prazo dela acaba em 31/01/2027. ([prazos](https://rubyonrails.org/maintenance)) Elas saíram para corrigir 21 falhas, entre elas execução de código no Active Storage. ([aviso](https://rubyonrails.org/2026/11/4/Rails-8.0.5.2-and-8.1.4.1-have-been-released))
- Busque sempre pelo dono: `current_user.notas.find(id)`, nunca `Nota.find(id)`. ([guia](https://guides.rubyonrails.org/security.html#privilege-escalation))
- SQL: `where(titulo: t)` ou `where("titulo = ?", t)`. Em `LIKE`, passe antes por `sanitize_sql_like`. ([guia](https://guides.rubyonrails.org/active_record_querying.html))
- Em `order` e `pluck`, escolha a coluna em lista fixa. ([doc](https://api.rubyonrails.org/classes/ActiveRecord/UnknownAttributeReference.html))
- Campos: `params.expect(nota: [:titulo])`, que responde 400 se o formato for outro. ([guia](https://guides.rubyonrails.org/action_controller_overview.html))
- CSRF: `ActionController::Base` já vem protegido com `:exception`. Não use `skip_forgery_protection` em rota com cookie. ([doc](https://api.rubyonrails.org/classes/ActionController/RequestForgeryProtection.html))
- Chame `reset_session` no login. A sessão padrão fica no cookie, e cópia dele segue valendo: para encerrar no servidor, guarde a sessão no banco. Ligue `config.force_ssl`. ([guia](https://guides.rubyonrails.org/security.html#sessions))
- Senha: gem `argon2`, com `Argon2::Password.create` e `verify_password`. O padrão é Argon2id. ([gem](https://github.com/technion/ruby-argon2)) `has_secure_password` usa bcrypt, com limite de 72 bytes: só em legado. ([doc](https://api.rubyonrails.org/classes/ActiveModel/SecurePassword/ClassMethods.html))
- Limite o login por IP, com `rate_limit to: 10, within: 3.minutes, only: :create, name: "ip"`, e por conta, com outro que some `by: -> { params[:email].to_s.strip.downcase }` e `name: "conta"`. Use cache compartilhado entre os processos. ([doc](https://api.rubyonrails.org/classes/ActionController/RateLimiting/ClassMethods.html))
- Regex: `\A` e `\z`. `^` e `$` valem por linha e deixam passar texto depois da quebra. ([guia](https://docs.ruby-lang.org/en/4.1/security/security_rdoc.html))
- Defina `Regexp.timeout`, que no Ruby vem sem limite. ([doc](https://docs.ruby-lang.org/en/4.1/Regexp.html)) `load_defaults 8.0` põe 1 segundo. ([config](https://guides.rubyonrails.org/configuring.html))
- Programa externo: `system("prog", "--", valor)`, que não passa pelo shell. ([doc](https://docs.ruby-lang.org/en/4.1/Process.html))
- Segredo em `bin/rails credentials:edit`. Nunca versione `config/master.key`. ([guia](https://guides.rubyonrails.org/security.html#custom-credentials))
- Versione o `Gemfile.lock` e instale com `BUNDLE_DEPLOYMENT=true`. ([doc](https://guides.rubygems.org/command-reference/bundle-install/)) Em lockfile antigo, rode `bundle lock --add-checksums`. ([guia](https://guides.rubygems.org/security/))
- No CI, rode `bin/bundler-audit` e `bin/brakeman`, que a aplicação nova do Rails 8.1 já traz no `bin/ci`. Na 8.0, confira se existem. ([notas](https://guides.rubyonrails.org/8_1_release_notes.html))

## Não faça
- `Marshal.load` em dado de fora: pode executar código. Use JSON. ([doc](https://docs.ruby-lang.org/en/4.1/Marshal.html))
- `YAML.unsafe_load`. Se precisar de YAML, `YAML.safe_load`, sem liberar classe. ([doc](https://docs.ruby-lang.org/en/4.1/Psych.html))
- `eval`, `send` ou `public_send` com nome vindo de fora. ([guia](https://docs.ruby-lang.org/en/4.1/security/security_rdoc.html))
- `constantize` ou `safe_constantize` com texto de fora. Use um `Hash` fixo de nome para classe. ([aviso](https://github.com/rails/rails/security/advisories/GHSA-8474-xrp6-wh69))
- `open(valor)`, `IO.read(valor)` e outros métodos de classe de `IO`: até o Ruby 3.4, `|` no início executa comando. Use `File.open` e `File.read`, com o caminho conferido. ([guia](https://guides.rubyonrails.org/security.html#command-line-injection))
- `html_safe` ou `raw` com texto de usuário. Para HTML, `sanitize`. ([doc](https://api.rubyonrails.org/classes/String.html#method-i-html_safe))
- `redirect_to params[:url], allow_other_host: true`. ([doc](https://api.rubyonrails.org/classes/ActionController/Redirecting.html))
- `permit!`: libera todo campo, até `admin`. ([guia](https://guides.rubyonrails.org/action_controller_overview.html))

## Exemplo
```ruby
class NotasController < ApplicationController
  ORDEM = { "titulo" => :titulo, "data" => :created_at }.freeze

  def index
    # errado: Nota.order(Arel.sql(params[:ordem]))
    @notas = current_user.notas.order(ORDEM.fetch(params[:ordem], :created_at)).limit(50)
  end

  def update
    # errado: Nota.find(params[:id]).update!(params[:nota].permit!)
    nota = current_user.notas.find(params.expect(:id))
    nota.update!(params.expect(nota: [:titulo, :texto]))
    redirect_to nota
  end
end
```

## Muda entre versões
- Ruby 4.0 tirou o `|` de `Kernel#open` e dos métodos de classe de `IO`. ([notas](https://docs.ruby-lang.org/en/4.0/NEWS_md.html))
- Bundler 4 grava checksum em lockfile novo. ([notas](https://blog.rubygems.org/2025/12/03/upgrade-to-rubygems-bundler-4.html)) Desde o 4.0.13, `bundle config set cooldown 7` adia gem recém-publicada. ([mudanças](https://github.com/ruby/rubygems/blob/master/CHANGELOG.md))

## Manual oficial
- [Segurança do Ruby](https://docs.ruby-lang.org/en/4.1/security/security_rdoc.html)
- [Segurança do Rails](https://guides.rubyonrails.org/security.html)
