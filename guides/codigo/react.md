# React bem construído

Conferido em 01/01/2027, para React 19.3. Segurança fica no [guia de segurança](../securecode/react.md) e visual no [guia de telas](../UX-UI.md).

Exemplo executado e testado: [painel em React](../../examples/painel-react/README.md).

## Comece certo

- Produto novo com várias páginas, login ou busca no servidor: use um [framework](https://react.dev/learn/creating-a-react-app), como Next.js ou React Router. Painel interno ou peça dentro de outro sistema: Vite basta. Create React App foi [aposentado](https://react.dev/blog/2025/02/14/sunsetting-create-react-app).
- Ligue `strict` no TypeScript, `StrictMode` e as regras [`recommended`](https://react.dev/reference/eslint-plugin-react-hooks) de `eslint-plugin-react-hooks`, que já incluem as do Compiler.
- Ligue o [React Compiler](https://react.dev/learn/react-compiler/introduction) em projeto novo. Ele faz o papel de `useMemo`, `useCallback` e `memo`. No Vite, use [`reactCompilerPreset`](https://react.dev/learn/react-compiler/installation). A opção `compiler: true` do plugin ainda é [experimental](https://github.com/vitejs/vite-plugin-react/tree/main/packages/plugin-react).
- Fixe versões, guarde o arquivo de trava e instale com `npm ci --ignore-scripts`. Para pacote novo, espere alguns dias com `npm install --before=AAAA-MM-DD`.

## Separe em três camadas

1. **Regra:** funções puras em arquivo sem React. Conta, filtro, ordem e decisão. Testa-se sem tela.
2. **Entrada e saída:** um contrato com o servidor, que confere o formato da resposta. Tipo do TypeScript some em execução.
3. **Tela:** componentes que recebem dado pronto e avisam o que a pessoa fez.

Separe componente quando ele tem nome claro, estado próprio ou uso repetido. Não por tamanho. Organize pasta por assunto do produto, não por tipo de arquivo.

## Estado

Guarde o mínimo. Antes de criar um `useState`, pergunte:

| A informação | Onde fica |
|---|---|
| Dá para calcular do que já existe | [Calcule no desenho](https://react.dev/learn/you-might-not-need-an-effect) |
| Filtro, aba, página, item aberto | No endereço, sem texto pessoal ou de busca livre |
| Veio do servidor | Cache do framework ou de biblioteca de busca, não cópia em estado global |
| Só um componente usa | `useState` nele |
| Dois componentes usam | No pai comum mais próximo |
| Muitos níveis usam e muda pouco | Contexto |

- Situações que se excluem viram [um campo só](https://react.dev/learn/choosing-the-state-structure), como `{ tipo: 'erro', texto }`. Três booleanos permitem carregando e erro ao mesmo tempo.
- Não copie prop para estado. Para recomeçar o componente com outro registro, [troque a `key`](https://react.dev/learn/preserving-and-resetting-state).
- `key` é o identificador do dado. [Índice](https://react.dev/learn/rendering-lists) quebra foco e texto digitado quando a lista muda.
- Atualização que depende da anterior usa função: `setLista((atual) => ...)`.

## Efeito é a última opção

`useEffect` serve para [falar com algo fora do React](https://react.dev/learn/you-might-not-need-an-effect): foco, temporizador, conexão, biblioteca de mapa.

- Calcular dado: no desenho. Reagir a clique: no clique. Ajustar estado quando outra coisa muda: quase sempre é estado demais.
- Todo efeito que liga algo devolve a função que desliga.
- Não cale o aviso de dependência. Se o efeito precisa do valor atual sem reagir a ele, use [`useEffectEvent`](https://react.dev/reference/react/useEffectEvent).

## Buscar e gravar

- Busque no servidor ou no roteador quando houver. Filho que só busca depois do pai cria fila de espera.
- `use(promessa)` com `Suspense` mostra o carregando. A promessa [precisa vir de fora do desenho](https://react.dev/reference/react/use) ou de um cache. Criada no `useState`, o `StrictMode` a cria duas vezes e deixa um erro sem dono. O teste do exemplo pegou isso.
- Erro de desenho cai num [Error Boundary](https://react.dev/reference/react/Component#catching-rendering-errors-with-an-error-boundary), que ainda é classe. Erro em clique se trata no próprio clique.
- Para gravar, use transição. [`useOptimistic`](https://react.dev/reference/react/useOptimistic) mostra o resultado na hora e volta sozinho se falhar. Depois do `await`, [entre de novo em `startTransition`](https://react.dev/reference/react/useTransition).
- Ao receber a resposta, atualize só o item gravado, com o que o servidor devolveu. Trocar a lista inteira perde o clique em outro item.
- Gravações do mesmo item entram em fila. Sem ela, [a resposta velha pode vencer a nova](https://react.dev/reference/react/useTransition#my-state-updates-in-transitions-are-out-of-order).
- Toda busca e gravação tem prazo. Uma gravação presa segura a volta atrás das outras. Mostre o aviso fora da transição.
- Recusa do servidor e falta de resposta são casos diferentes. Sem resposta, a gravação pode ter acontecido: diga que não deu para confirmar.
- Recusa de um item não some porque outro deu certo.
- Formulário: [`useActionState`](https://react.dev/reference/react/useActionState) entrega resultado e espera. O botão desligado é conforto. A recusa é do servidor.
- Mostre o texto do erro só se ele foi escrito para a pessoa. O resto vira aviso neutro e vai para o registro, também por [`onCaughtError` e `onUncaughtError`](https://react.dev/reference/react-dom/client/createRoot#parameters).

## Tela e foco

- Se a ação remove o botão em foco, leve o foco ao resultado. Melhor ainda é manter o botão e trocar o texto.
- No JSX, quebra de linha some. Entre o texto e o complemento oculto ponha `{' '}`, ou o leitor de tela diz "Priorizarcarro".
- Campo digitado não pode ser atualizado dentro de transição. Para aliviar lista pesada, use [`useDeferredValue`](https://react.dev/reference/react/useDeferredValue).
- [`<ViewTransition>`](https://react.dev/reference/react/ViewTransition) é estável desde a 19.3 e [`<Activity>`](https://react.dev/reference/react/Activity) esconde sem perder o estado. Use se ajudarem a entender a mudança.
- Lista com milhares de linhas: pagine ou desenhe só a parte visível.
- Otimize depois de medir com o Profiler, em build de produção.

## Não faça

- `any`, `as` para calar o compilador, ou `!` fora de teste.
- Componente declarado dentro de outro. Ele perde o estado a cada desenho.
- `cond && <X />` com número à esquerda: zero aparece na tela. Use `n > 0 &&`.
- Biblioteca de estado global, de formulário ou de data antes de sentir falta.
- Ler o relógio, sortear ou gravar durante o desenho.

## Teste

- Regra com teste de unidade. Tela com Testing Library, buscando por papel e nome, como a pessoa encontra.
- Cubra sempre: caminho principal, recusa do servidor com volta atrás, respostas fora de ordem em itens diferentes e no mesmo item, gravação presa, erro e nova tentativa, foco quando o botão some, texto hostil e lista vazia.
- Passe o [axe](https://github.com/dequelabs/axe-core) em cada estado. Ele acha parte dos problemas e não mede contraste no jsdom.
- jsdom não tem layout. Largura, contraste e foco visível se conferem no navegador.

## Antes de entregar

- [ ] `tsc`, lint, testes e build sem erro nem aviso
- [ ] Nenhum estado que dá para calcular
- [ ] Nenhum efeito sem sistema externo
- [ ] Carregando, vazio, erro, recusa e sucesso vistos no navegador
- [ ] Console limpo, teclado completo e 320px sem rolagem lateral
