---
name: modelar-ameacas
description: Modelagem de ameaças (STRIDE e abuso de negócio) antes de codar. Use em função nova ou mudança que envolva login, permissão, dinheiro, dado pessoal, upload, webhook, integração, app mobile ou IA.
---

# Modelar ameaças

1. Leia o código e a configuração que a função vai tocar. Não suponha controle que você não viu.
2. Copie `guides/securecode/modelo-de-ameacas.md` para `docs/seguranca/<nome-da-funcao>.md` só se o repositório for privado. Se for ou puder ficar público, guarde o detalhe em local restrito, fora dele. Em `docs/ARCHITECTURE.md` ficam só o resumo sem detalhe explorável e a referência, conforme `profiles/SECURITY.md`.
3. Desenhe o caminho do dado e marque cada passagem de um lugar menos confiável para outro.
4. Em cada passagem, pergunte:
   - Alguém se passa por outra pessoa, serviço ou aparelho?
   - Alguém muda valor, dono, papel, preço ou ordem dos passos?
   - Dá para negar que fez?
   - Sai dado pessoal, segredo ou diferença de resposta que revele algo?
   - Dá para esgotar servidor, cota paga ou a paciência do usuário?
   - Quem tem pouco acesso consegue o de quem tem mais? E o de outra empresa?
   - Como um fraudador ganha dinheiro com isto? E repetindo mil vezes, ou duas vezes ao mesmo tempo?
5. No mobile, some: aparelho perdido, app modificado, outro app no mesmo aparelho e rede hostil.
6. Cada ameaça real ganha uma defesa e um teste. Ameaça sem defesa vai para "Risco que ficou", e a pessoa decide se aceita.
7. Mostre as três piores à pessoa antes de codar.

Prefira poucas ameaças concretas a uma lista genérica.
