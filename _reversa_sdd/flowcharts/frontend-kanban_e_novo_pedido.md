# Fluxograma — Dashboard Kanban e Abertura de Novo Pedido

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`DashboardPage.tsx:12-112`, `KanbanBoard.tsx:13-229`, `NovoPedidoModal.tsx:21-625`, `NovoPedidoPage.tsx:8-10`)

```mermaid
flowchart TD
    A["Acesso /dashboard ou /pedidos/novo"] --> B{"Query ?novo=true ou ?novo_pedido=true?"}
    B -->|"Sim"| C["Abre NovoPedidoModal e limpa query param com replace: true"]
    B -->|"Não"| D["Carrega Kanban via pedidos.kanban(?contrato) com polling 5s"]
    D --> E["KanbanBoard: 6 colunas (aberto até concluido)"]
    E --> F{"Interação no Board"}
    F -->|"Arraste horizontal > 4px"| G["hasMovedRef=true -> scroll horizontal sem abrir card"]
    F -->|"Clique no Card"| H["Navega para /pedidos/:id"]
    F -->|"Botão Agendar no Card"| I["Abre ModalAgendamento com contexto do Pedido/Contrato"]
    F -->|"Botão Novo Pedido"| C
    C --> J["Preenche contrato, assunto, descrição e prioridade"]
    J --> K["Anexa arquivos (até 10, max 25 MB, whitelist 25 / blacklist 12) ou GravadorAudio MP3"]
    K --> L["Submit FormData -> POST /api/v1/pedidos/"]
    L --> M["Invalida queries ['kanban'] e ['contratos'], exibe Toast e fecha modal"]
```
