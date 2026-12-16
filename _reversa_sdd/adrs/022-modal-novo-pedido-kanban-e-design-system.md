# ADR 022: Modal Sobreposto de Novo Pedido no Kanban, Padronização `ConfirmModal` e Design System Formal

## Status
Aceito e Implementado (`2026-09-04` a `2026-12-15`) 🟢

## Contexto
A interface evoluía com múltiplas páginas operacionais que utilizavam diálogos de confirmação nativos (`window.confirm`) ou caixas inline inconsistentes, além de obrigar o usuário a sair do dashboard Kanban (perdendo contexto visual e filtros de contrato) ao clicar para abrir um novo pedido (`NovoPedidoPage.tsx`). Paralelamente, a interface demandava formalização de tokens visuais e princípios de acessibilidade e produto.

## Decisão
1. Substituir caixas de decisão ad-hoc por componente reutilizável `ConfirmModal` em toda a SPA (`commit 0400abe`).
2. Formalizar especificações de produto e design tokens em `PRODUCT.md` e `DESIGN.md` (commits `bb702a7`, `d92deec`) e aplicar polimento de acessibilidade e contraste no extrato e timeline (`commit 8807a1f`).
3. Refatorar a abertura de novos pedidos para o componente sobreposto `NovoPedidoModal.tsx` diretamente a partir do `DashboardPage.tsx` / `KanbanBoard.tsx`, preservando a seleção de contrato e filtros sincronizados via `searchParams` (`commits e4df6e8`, `6acbb62`, Feature 014).

## Alternativas Consideradas
- **Manter fluxo exclusivamente em rota dedicada `/pedidos/novo` (`NovoPedidoPage.tsx`) (`🟢 CONFIRMADO`):** Descartado por quebrar o fluxo de triagem contínua no Kanban e exigir recarregamento de estado/filtros na volta ao painel.
- **Continuar usando `window.confirm` do navegador para decisões críticas (`🟢 CONFIRMADO`):** Descartado pela falta de padronização visual, ausência de suporte a justificativa estruturada e inconsistência entre navegadores.

## Consequências
- **Positivas:** Criação de pedidos sem perda de contexto do Kanban, diálogos uniformes e acessíveis, e base documentada de Design Tokens (`DESIGN.md`) para futuras evoluções de UI.
- **Trade-offs:** Coexistência temporária entre `NovoPedidoModal.tsx` e a página `NovoPedidoPage.tsx` para acessos diretos por rota, exigindo manutenção compartilhada de regras de formulário.
