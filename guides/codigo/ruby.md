# Ruby bem construído

Conferido em 01/01/2027, para Ruby 3.4 a 4.1. [Segurança](../securecode/ruby.md) · [Princípios](README.md)

## Comece certo
- `# frozen_string_literal: true` no topo. `Gemfile.lock` e `.ruby-version` versionados.
- [RuboCop](https://docs.rubocop.org/rubocop/) com a configuração do projeto, ou a [padrão do Rails](https://github.com/rails/rubocop-rails-omakase). Discuta código, não vírgula.

## Faça
- Dado em [`Data.define`](https://docs.ruby-lang.org/en/master/Data.html), que não muda e compara por valor.
- Argumento nomeado quando houver mais de dois ou algum booleano.
- Erro próprio herdando de `StandardError`. `rescue` com a classe exata e o menor trecho possível.
- [`case/in`](https://docs.ruby-lang.org/en/master/syntax/pattern_matching_rdoc.html) para conferir formato de dado que vem de fora.
- Método curto, saída cedo, `private` no que é interno. Nome com `?` devolve verdadeiro ou falso.
- Bloco para recurso que fecha: `File.open(caminho) { |f| ... }`.

## Não faça
- `rescue Exception` ou `rescue => e` que segue como se nada fosse.
- `^` e `$` para conferir entrada. Valem por linha. Use `\A` e `\z`.
- `method_missing`, `define_method` e remendo em classe alheia por conveniência.
- `&.` em cadeia. Esconde onde o nulo nasceu.

## Exemplo
```ruby
# frozen_string_literal: true

Carro = Data.define(:id, :servico, :prior) do
  def self.ler(entrada)
    case entrada
    in { id: /\A[0-9]{4}\z/ => id, servico: Integer => servico } if servico.positive?
      new(id: id.dup.freeze, servico:, prior: false)
    else
      raise ArgumentError, "carro fora do formato"
    end
  end
end

module Oficina
  class Recusa < StandardError; end

  class NaoEncontrado < Recusa
    def initialize = super("Este carro não está na oficina.")
  end

  class SemEquipe < Recusa
    def initialize(limite) = super("As #{limite} equipes já têm carro.")
  end

  def self.priorizar(carros, id:, limite:)
    i = carros.index { |c| c.id == id } or raise NaoEncontrado
    raise SemEquipe, limite if !carros[i].prior && carros.count(&:prior) >= limite

    carros.dup.tap { |novos| novos[i] = novos[i].with(prior: true) }
  end
end
```

```ruby teste
def confere(certo, regra)
  raise regra unless certo

  puts "ok #{regra}"
end

def recusa(classe)
  yield
  false
rescue classe
  true
end

fila = [Carro.ler({ id: "2768", servico: 30 }), Carro.ler({ id: "3390", servico: 45 })].freeze
uma = Oficina.priorizar(fila, id: "2768", limite: 1)
confere(uma[0].prior && !fila[0].prior, "prioriza sem alterar a lista recebida")
confere(Oficina.priorizar(uma, id: "2768", limite: 1) == uma, "repetir não ocupa outra equipe")
confere(recusa(Oficina::SemEquipe) { Oficina.priorizar(uma, id: "3390", limite: 1) }, "recusa sem equipe")
confere(recusa(Oficina::NaoEncontrado) { Oficina.priorizar(fila, id: "9999", limite: 1) }, "recusa carro desconhecido")
repetida = Oficina.priorizar([fila[0], fila[0]], id: "2768", limite: 1)
confere(repetida.count(&:prior) == 1, "id repetido não passa do limite")
[nil, [], {}, { id: "2768\n", servico: 1 }, { id: "x\n2768", servico: 1 }, { id: "2768", servico: "30" }, { id: "2768", servico: 0 }].each do |ruim|
  confere(recusa(ArgumentError) { Carro.ler(ruim) }, "recusa entrada hostil")
end
```

No projeto, use [Minitest](https://docs.seattlerb.org/minitest/) ou RSpec. JSON chega com chave em texto: leia com `symbolize_names: true`.

## Com Rails
- Siga o [caminho do Rails](https://rubyonrails.org/doctrine) antes de criar camada. Quando a regra envolver vários modelos, aí sim uma classe própria.
- Regra de unicidade e obrigatoriedade também [no banco](https://guides.rubyonrails.org/active_record_validations.html#uniqueness), não só no modelo.
- `includes` para evitar consulta em laço, e [`strict_loading`](https://guides.rubyonrails.org/active_record_querying.html#strict-loading) para acusar.
- Retorno de modelo (`callback`) só para o próprio registro. E-mail e integração saem em [tarefa](https://guides.rubyonrails.org/active_job_basics.html), depois da gravação.
