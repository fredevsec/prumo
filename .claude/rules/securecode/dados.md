# Dado pessoal, cifra, segredo e log

Base: ASVS 5.0 (V11, V13, V14, V16), MASVS-STORAGE, MASVS-CRYPTO, MASVS-PRIVACY e LGPD.

## Dado pessoal (LGPD)
- Colete só o que a função usa. Escreva a finalidade, quem acessa e por quanto tempo fica.
- Dado sensível (saúde, biometria, religião, origem racial, vida sexual, opinião política) e dado de criança pedem decisão da pessoa responsável antes do código.
- Preveja acesso, correção, exportação e exclusão, inclusive em cópia, cache, busca e fornecedor.
- Mostre mascarado por padrão: `***.456.789-**`. Ambiente de teste usa dado fictício, nunca cópia de produção.
- Cartão: não receba nem guarde o número. Use o campo do provedor de pagamento.

## Cifra
- Em trânsito: TLS 1.2 ou mais novo, com verificação de certificado sempre ligada.
- Em repouso: AES-256-GCM ou ChaCha20-Poly1305 por biblioteca conhecida. Nonce novo a cada mensagem, nunca repetido com a mesma chave.
- Integridade: HMAC-SHA-256. Sorteio de segredo: gerador criptográfico do sistema.
- Não use MD5, SHA-1, DES, RC4 ou ECB. Não crie algoritmo.

## Segredo
- Vem de cofre ou variável de ambiente. O programa para no início se faltar um obrigatório, sem valor padrão.
- `.env` no `.gitignore`. O repositório leva só `.env.example`, com nome e sem valor.
- O agente não lê nem preenche `.env`. A pessoa preenche.
- Um segredo por ambiente e por serviço, com a menor permissão e troca planejada.
- Vazou? Troque primeiro. Apagar do histórico não desfaz.

## Log
- Nunca: senha, token, cookie, cabeçalho `Authorization`, corpo completo, CPF, cartão, chave Pix.
- Use identificador interno. Limpe quebra de linha do texto de fora, para ninguém forjar registro.
- Alerte sobre muitas falhas de login, muitas recusas de permissão e erro fora do normal.
