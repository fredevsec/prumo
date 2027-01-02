---
paths:
  - "**/*{auth,Auth,login,Login,session,Session,sessao,Sessao,senha,Senha,password,Password,token,Token,jwt,Jwt,oauth,Oauth,permiss,Permiss,role,Role,papel,Papel,JWT,OAuth}*"
  - "**/{auth,Auth,autenticacao,Autenticacao,middleware,Middleware,guards,Guards,policies,Policies}/**/*"
  - "**/{middleware,Middleware,proxy,Proxy}.{ts,js,mjs}"
  - "**/{login,Login,logout,Logout,signup,Signup,signUp,SignUp,cadastro,Cadastro,session,Session,sessions,Sessions}/**/*"
---
# Login, sessão e permissão

Base: ASVS 5.0 (V6 a V10), MASVS-AUTH.

Prefira um provedor ou biblioteca conhecida. Escrever login do zero é a última opção. Escolha entre cookie e JWT, renovação, passkey e exemplos testados: `guides/securecode/autenticacao-pratica.md`.

## Senha
- Argon2id (19 MiB, 2 passadas, 1 linha, ou mais forte). Sem Argon2id: scrypt com N=2^17, r=8, p=1, informado no código, porque o padrão da biblioteca pode ser mais fraco. Bcrypt só em sistema legado, custo 10 ou mais, recusando senha acima de 72 bytes em vez de cortar.
- Mínimo de 8 caracteres com segundo fator e 15 sem. Aceite pelo menos 64, permita colar e não exija composição. Recuse senha vazada.
- Mesma mensagem e mesmo tempo para usuário inexistente e senha errada. Isso vale também no cadastro e na recuperação.
- Limite tentativas por conta e por IP, com espera crescente. Bloqueio permanente vira arma contra o usuário.

## Sessão
- Identificador aleatório de 128 bits ou mais, novo a cada login e a cada mudança de papel.
- Expira por inatividade e por tempo total. Sair apaga no servidor, não só no navegador.
- Trocar senha ou segundo fator encerra as outras sessões.

## Token (JWT)
- Algoritmo fixo na verificação. Confira assinatura, `iss`, `aud`, `exp` e o tipo do token. A chave vem da configuração do emissor, nunca de `jwk`, `jku`, `x5c` ou `x5u` do próprio token. `kid` só escolhe entre chaves já confiáveis e nunca entra em caminho de arquivo ou consulta.
- Acesso curto (5 a 15 minutos). Renovação com troca a cada uso e detecção de reuso.
- O conteúdo do JWT é legível. Não ponha dado pessoal.

## OAuth e OIDC
- Código de autorização com PKCE (S256), `state` e `nonce`. Nunca fluxo implícito nem senha direta.
- `redirect_uri` por igualdade exata. App e página não guardam `client_secret`.
- Identifique a conta externa por `iss` + `sub`, nunca pelo e-mail. Só ligue a uma conta existente com a pessoa já autenticada nela, ou com e-mail verificado nos dois lados e provedor confiável para aquele domínio.

## Recuperação e segundo fator
- Link de uso único, aleatório, guardado como hash, com validade de até 1 hora. O domínio do link vem da configuração, não do cabeçalho `Host`.
- Ofereça passkey ou aplicativo autenticador. SMS é o mais fraco. Limite tentativas do código.
- Peça a autenticação de novo para trocar e-mail, senha, segundo fator e para mover dinheiro.

## Permissão
- Uma função central decide, nega por padrão e é chamada no servidor em toda ação.
- O papel vem do banco ou de token verificado, nunca de campo enviado pelo cliente.
- Compare segredo em tempo constante (`crypto.timingSafeEqual`, `hmac.compare_digest`).

## Teste de abuso
Token expirado, assinatura trocada, `alg: none`, sessão usada depois de sair, link de recuperação usado duas vezes e 100 tentativas seguidas.
