---
paths:
  - "**/{api,routes,rotas,controllers,handlers,server,servidor,backend,functions,services,graphql,db,models}/**/*"
  - "**/*.{py,php,go,rb,cs,java,sql,prisma,graphql}"
  - "**/{route,actions,server,app,index,main,db,database,supabase,firebase}.{ts,js,mjs,cjs}"
  - "**/*.{controller,service,resolver,repository,entity,dto}.ts"
  - "**/{firestore,storage}.rules"
  - "**/database.rules.json"
---
# API, servidor e banco

Base: OWASP API Security Top 10 2023, Top 10:2025, ASVS 5.0 (V1, V2, V4, V5, V8).

## Permissão, em toda rota
- Login e permissão exigidos por padrão no roteador. Rota pública é exceção escrita e justificada.
- **Dono do registro (API1):** a consulta já filtra por quem pediu: `WHERE id = ? AND usuario_id = ?`. O identificador do usuário vem da sessão, nunca do corpo ou da URL.
- **Empresa (multi-tenant):** todo acesso filtra pelo tenant da sessão. Prefira também trava no banco (RLS).
- **Cliente que acessa o banco direto (Supabase, Firebase), web ou mobile:** a regra do banco é o único controle, então é obrigatória. Ligue RLS em toda tabela exposta, com política por operação que compare o dono com `auth.uid()`. No Firebase, negue por padrão e libere por dono. Nunca `USING (true)` nem `allow read, write: if true` em dado que não seja público. A chave `service_role` ou secreta ignora a RLS: só no servidor.
- **Campo (API3):** receba com esquema de campos permitidos e devolva com esquema de saída. `papel`, `saldo`, `aprovado` e `dono` nunca vêm do cliente.
- **Função (API5):** rota administrativa confere o papel no servidor. Esconder o botão não protege.
- Registro que não é seu responde 404, igual a registro que não existe.

## Entrada
- Valide com esquema (Zod, Pydantic, Bean Validation): tipo, tamanho, faixa, formato. Recuse campo desconhecido.
- SQL só com parâmetro. Ordenação e nome de coluna vêm de lista fixa. ORM com consulta crua tem o mesmo risco.
- NoSQL: garanta que o valor é texto ou número. Objeto como `{"$ne": null}` fura o filtro.
- Comando do sistema: evite. Se precisar, programa fixo, lista de argumentos, sem shell e com `--` antes do valor de fora.
- Expressão regular sobre texto de fora: limite o tamanho e evite repetição dentro de repetição.
- Desserialização: dado de fora só em JSON com esquema. Nunca `pickle`, `yaml.load` sem `SafeLoader`, `unserialize`, `ObjectInputStream`, `BinaryFormatter` ou `eval`.
- XML: desligue DTD e entidade externa no leitor.
- Template: texto de fora entra como variável, nunca como parte do modelo (`render_template_string`, `Template(entrada)`).
- Caminho de arquivo: use identificador interno. Se precisar do nome, resolva o caminho real e confirme que continua dentro da pasta permitida.

## Consumo (API4) e negócio (API6)
- Limite por usuário e por IP, tamanho do corpo, itens por página, tempo máximo e profundidade de GraphQL.
- Dinheiro em centavos inteiros ou decimal, nunca ponto flutuante. Preço, desconto e total são calculados no servidor.
- Operação que não pode repetir usa chave de idempotência e transação. Saldo e estoque mudam com condição na própria consulta (`WHERE saldo >= ?`), para duas chamadas ao mesmo tempo não passarem.
- Pense no abuso em série: cadastro, cupom, envio de SMS, consulta de CPF.

## Chamada para fora (API7 e API10)
- URL vinda do usuário: evite. Se os destinos são conhecidos, use lista fixa de domínios. Se não, só `https` na porta 443. Resolva o DNS e confira **todos** os endereços (A e AAAA) com biblioteca de IP, não com texto. Converta antes IPv4 embutido em IPv6 (`::ffff:0:0/96`, `64:ff9b::/96`). Aceite só endereço público global: recuse 0/8, 10/8, 100.64/10, 127/8, 169.254/16, 172.16/12, 192.168/16, 224/4, 240/4, `::`, `::1`, `fc00::/7`, `fe80::/10`, `ff00::/8` e demais faixas especiais da IANA. Conecte no IP já conferido e não siga redirecionamento.
- Resposta de terceiro também é entrada: valide, limite o tamanho e ponha tempo máximo.

## Webhook
- Confira a assinatura (HMAC) sobre o corpo cru, em tempo constante, antes de interpretar.
- Recuse mensagem antiga e repetida. Guarde o identificador já processado.

## Upload
- Confira tamanho, extensão permitida e tipo real pelo conteúdo. Nome novo, gerado pelo servidor.
- Guarde fora da pasta pública. Sirva de outro domínio, com `Content-Disposition: attachment` e `nosniff`.
- SVG e HTML executam script. Arquivo compactado: limite o total descompactado e recuse caminho com `..`.

## Erro e registro
- Resposta de erro neutra, com um código para achar no log. Nunca pilha, consulta ou versão.
- Registre login, recusa de permissão e ação sensível: quem, o quê, quando e resultado.
- Documentação, rota de depuração e versão antiga da API não ficam abertas em produção (API9).

## Teste de abuso
Sem login, com login de outro usuário, com papel menor, campo a mais no corpo, `' OR 1=1 --`, página de 1.000.000 de itens e a mesma operação duas vezes em paralelo.
