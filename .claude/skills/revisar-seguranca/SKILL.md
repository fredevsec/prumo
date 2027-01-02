---
name: revisar-seguranca
description: Revisão de segurança do código alterado, com prova para cada achado. Use antes de entregar, abrir PR ou publicar mudança que toque login, permissão, dinheiro, dado pessoal, entrada externa, mobile ou infraestrutura.
---

# Revisar segurança

Quem revisa não é quem escreveu. No Claude Code, chame o agente `revisor-seguranca`. No Codex, abra uma sessão nova em modo só leitura e chame o agente de mesmo nome. Ele herda a permissão da sessão, então numa sessão que grava ele também pode gravar. Entregue a ele o objetivo da mudança, a lista de arquivos, o diff completo (com as linhas removidas) e o resultado das ferramentas, sem a sua conclusão. No Claude Code ele só lê: não roda comando nem vê o histórico. Se não der, revise você e diga que não foi independente.

1. Junte o diff completo, inclusive o que já teve commit na branch, e rode o que o projeto tiver de testes, lint, busca de segredo e auditoria de dependência. Ferramenta que não rodou é dita como não rodada, nunca tratada como aprovação. Ferramenta acha padrão conhecido. Falha de permissão e de regra de negócio é trabalho da revisão.
2. Para cada entrada nova (rota, formulário, link, mensagem, arquivo), siga o dado até o uso final, de um arquivo a outro.
3. Confira, nesta ordem:
   - **Permissão:** toda rota confere login, papel e dono no servidor? Troque o identificador mentalmente.
   - **Entrada:** SQL, comando, HTML, caminho, URL e desserialização.
   - **Sessão, token e segredo.**
   - **Negócio:** valor negativo, repetição, corrida entre duas chamadas, passo pulado.
   - **Vazamento:** campo a mais na resposta, erro, log.
   - **Correção:** erro engolido, permissão sem `await`, `return` em `finally`, condição sempre verdadeira, regra de segurança copiada, teste que não confere nada (`.claude/rules/securecode/codigo-correto.md`).
   - **Mobile:** armazenamento, link de abertura, WebView, componente exportado.
   - **Entrega:** dependência nova (nome, versão e falha conhecida), CI, contêiner.
4. Achado só vale com caminho completo: quem ataca, por onde entra, o que consegue. Sem isso, marque como dúvida.
5. Relate por gravidade: arquivo e linha, o ataque, o impacto, a correção, e o requisito do ASVS quando houver. Se não achou nada, diga o que foi lido e o que ficou fora.
6. Corrigiu? Escreva o teste que falhava antes e passa depois, e revise de novo só a correção.
