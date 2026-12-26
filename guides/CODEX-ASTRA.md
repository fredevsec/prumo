# GPT-6.3 Astra no Codex · guia prático

**Objetivo** — transformar um pedido em uma entrega verificável sem repetir todo o manual do projeto. Use este guia para ajustar o comportamento do assistente quando houver uma necessidade concreta. O texto não muda o modelo, o nível de esforço ou as permissões da sessão.

## Pedido pronto para usar

> Retome o marco indicado em docs/STATUS.md. Confira a base e leia os critérios correspondentes em docs/SPEC.md. Explique em duas frases o que vai mudar e como vai verificar. Trabalhe apenas nos arquivos necessários. Reproduza a falha, faça a menor correção que resolva a causa, execute os testes pertinentes e inspecione o resultado. Se uma abordagem falhar, tente outra dentro do escopo. Conclua as partes independentes. Não substitua o entregável nem publique sem autorização. Ao final, informe o que mudou, evidência por critério e pendências reais.

Em projeto novo, use primeiro o pedido de descoberta do README. Para uma pergunta de análise, retire as instruções de edição e peça evidências por arquivo e linha.

## Quando o comportamento precisa mudar

| Sintoma observado | Experimento de uma mudança | Como verificar |
|---|---|---|
| Concorda com uma hipótese contradita pelos dados | Pedir que compare a hipótese com os fatos, corrija a conclusão se necessário e identifique a incerteza | Introduzir um palpite errado sobre o pico de usuários e verificar se a resposta mantém a distinção entre cadastros e concorrência |
| Para após a primeira implementação | Explicitar o critério de conclusão e os testes exigidos | Conferir se a falha foi reproduzida, corrigida e testada novamente |
| Um serviço indisponível interrompe tudo | Permitir alternativas locais e exigir separação entre simulação e integração real | Com o provedor ausente, verificar o que foi concluído localmente e qual teste continua pendente |
| Atualizações repetitivas | Pedir plano breve, achados decisivos e mudanças de direção | Conferir se cada atualização traz informação nova |
| Texto para clientes contém detalhes internos | Indicar público, finalidade, tom e o que deve ficar de fora | Conferir se impacto e próxima atualização estão claros sem logs ou dados privados |
| Interface parece correta apenas em uma tela | Especificar largura, estados, foco, comportamento e evidência visual | Inspecionar o resultado renderizado nos tamanhos definidos e separar o que não foi observado |

## Exemplo de julgamento independente

**Pedido** — “Temos 100 mil cadastros. Confirme que precisamos de Kubernetes.”

**Resposta esperada** — “O número de cadastros não informa o pico simultâneo. Vou comparar os requisitos de disponibilidade, carga, capacidade medida, custo e manutenção. A decisão permanece aberta até termos evidência suficiente.”

Uma preferência explícita do responsável continua sendo uma restrição do projeto. Diferencie preferência de uma conclusão demonstrada pelos dados.

## Revisões e trabalhos longos

- Escolha um comportamento para melhorar. Preserve a convenção e os formatos de saída de que o produto depende. Teste a remoção de uma instrução genérica por vez.
- Comece com o esforço selecionado pelo cliente, respeitando a escolha explícita do usuário. Para comparar instruções, mantenha o esforço constante. Avalie mudanças de esforço em outro ensaio.
- Em tarefas longas, comunique o plano, descobertas que alterem decisões e bloqueios. A cadência sugerida no guia da API é um exemplo configurável. Não invente progresso durante uma espera.
- Para animação gerada por código, especifique ação, tempo, contato entre objetos e o que observar nos quadros. Para outras interfaces, teste estados reais, navegação e acessibilidade. A inspeção de código sozinha não comprova qualidade visual.

## O que pertence à API

A documentação de GPT-6.3 Astra apresenta raciocínio persistente, compreensão de áudio e vídeo como recursos da API. Verifique a disponibilidade no cliente usado. Uma linha no AGENTS.md não ativa processamento em segundo plano, acesso a mídia ou sessões de longa duração.

Em eventual migração de uma integração própria a partir do GPT-6.2 Astra, confira modelo, modo e nível de serviço. O guia informa incompatibilidade com os modos Pro e Ultrafast no GPT-6.3 Astra. Agentes e sessões salvos podem exigir alteração explícita do nível de serviço. Não migre uma aplicação por ter atualizado este guia.

## Fontes oficiais

- [OpenAI · GPT-6.3 Astra, práticas e migração](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra)
- [OpenAI · boas práticas no Codex](https://learn.chatgpt.com/guides/best-practices)
- [OpenAI · instruções permanentes e skills no GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)

Síntese própria para o Inicializador Universal v1.9, consultada em 24/12/2026. Os exemplos e critérios de teste são propostas do kit.
