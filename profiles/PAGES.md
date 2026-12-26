# Cloudflare Pages · estáticos

Use para avaliar landing pages e sites públicos. Confirme se há funções, formulários, analytics ou dados privados que alterem o risco. Documente versão do gerador, comando de build, diretório de saída, domínio, redirects e cabeçalhos. Publique somente a saída prevista, nunca a pasta inteira do kit.

## Um único responsável pela promoção

- Se a política exigir testes sobre o commit de merge antes de publicar, desative deploy automático da branch de produção na integração Git e use promoção controlada após os checks. Não deixe uma integração paralela publicar no push. Confirme a configuração antes de conectar código real.
- A publicação nativa por push só cabe quando a política autorizada aceitar esse momento de promoção e as verificações exigidas já tiverem sido satisfeitas. Proteção da branch, sozinha, não aguarda jobs posteriores ao merge.
- Limite branches de preview ou desligue a criação automática. Links de preview são públicos por padrão. Antes de qualquer preview restrito, configure e confirme controle de acesso com sessão anônima e autorizada. Verifique separadamente domínio principal, pages.dev e domínios próprios. Noindex não restringe leitura.
- Não envie segredos ao cliente nem dados reais aos previews. Defina remoção e retenção. Se não puder garantir o acesso exigido, use apenas validação local.

## Prova e reversão

Registre SHA, artefato, ID de produção e domínio. Confirme versão servida, rotas, página inexistente, cache, TLS, acessibilidade e formulário simulado. Conserve uma implantação de produção bem-sucedida ainda disponível como alvo de rollback. Um preview não é alvo de reversão de produção. Antes de reverter, impeça nova promoção conflitante. Depois confira versão efetiva e dependências externas.
