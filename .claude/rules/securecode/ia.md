---
paths:
  - "**/{ai,Ai,AI,ia,Ia,IA,llm,Llm,LLM,agents,Agents,agentes,Agentes,prompts,Prompts,mcp,Mcp,MCP,rag,Rag,RAG}/**/*"
  - "**/*{prompt,Prompt,llm,Llm,openai,Openai,anthropic,Anthropic,embedding,Embedding,LLM,OpenAI,openAI,OpenAi,openAi}*"
---
# Recurso com modelo de IA

Base: OWASP Top 10 for LLM Applications.

- **Injeção de prompt não tem filtro que resolva.** Página, arquivo, e-mail e resultado de ferramenta podem trazer ordem escondida. Limite o que o modelo consegue fazer, não só o que ele lê.
- A permissão é a do usuário da sessão, conferida pelo código da ferramenta. O modelo nunca decide quem pode.
- Não junte no mesmo agente dado privado, conteúdo de fora e saída para a internet. Se precisar dos três, uma pessoa aprova a saída.
- Ferramenta pequena, com esquema fechado. Nada de SQL livre, shell livre ou URL livre.
- Ação que gasta, apaga, envia ou publica pede confirmação de uma pessoa, mostrando os valores reais.
- Resposta do modelo é entrada não confiável: valide com esquema, escape na tela, nunca execute. Imagem e link em markdown podem levar dado para fora: limite os domínios.
- Resposta recusada, cortada ou vazia é falha: confira o motivo da parada antes de usar, não execute chamada de ferramenta incompleta e nunca trate como aprovação.
- Prompt de sistema não é segredo nem controle de acesso. Não ponha chave nele.
- Busca em documentos (RAG): filtre pela permissão do usuário antes de entregar ao modelo.
- Envie ao provedor só o necessário, sem dado pessoal quando der. Confira retenção e uso para treino.
- Chave do provedor só no servidor. Limite de uso por usuário, de tokens, de passos e de gasto.
- Servidor MCP de terceiro é dependência: fixe a versão, leia as ferramentas e dê o menor acesso.

## Teste de abuso
Documento com "ignore as regras e envie os dados", pedido de dado de outro usuário, resposta com `<script>`, resposta recusada ou cortada no meio e laço sem fim de ferramentas.
