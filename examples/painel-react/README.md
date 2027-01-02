# Painel em React

O mesmo [painel de garagem](../painel/index.html) feito com React 19.3, TypeScript e Vite. Dados fictícios. As lições estão no [guia de React](../../guides/codigo/react.md).

```bash
npm ci --ignore-scripts
npm run dev
npm run lint
npm test
npm run build
```

Para ver os estados, acrescente `?estado=` ao endereço com `carregando`, `vazio`, `erro` ou `recusa`.

| Arquivo | Papel |
|---|---|
| `src/regras.ts` | Conta e decisão, sem React |
| `src/api.ts` | Contrato e conferência da resposta do servidor |
| `src/apiFicticia.ts` | Servidor de mentira. Troque por `fetch` no produto |
| `src/App.tsx` | Busca, gravação, erro e foco |
| `src/Saldos.tsx`, `Prioridades.tsx`, `Carros.tsx` | Tela |
| `src/*.test.*` | Regra, abuso, foco, recusa e acessibilidade |

Para outro produto, reaproveite a estrutura. Troque o visual conforme o [guia de telas](../../guides/UX-UI.md).
