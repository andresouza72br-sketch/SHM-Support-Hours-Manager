# Fluxograma Geral — Módulo `frontend`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`)

```mermaid
flowchart TD
    A["Bootstrap main.tsx (ErrorBoundary + QueryClientProvider)"] --> B["Providers App.tsx (Theme -> Router -> Toast -> Auth)"]
    B --> C{"Rota Acessada"}
    C -->|"Rotas Públicas"| D["LoginPage / MagicLinkPage / Aceites / Docs Públicas"]
    C -->|"ProtectedRoute sem user"| E["Redirect para /login"]
    C -->|"ProtectedRoute com user"| F["AppLayout + Header (Branding + Status + Polling Notificações 10s)"]
    F --> G["Operação Geral: Dashboard Kanban, Pedidos, Ciclos, Contratos, Clientes, Schedule"]
    F --> H{"Páginas /admin/configuracoes/* e /admin/auditoria/*"}
    H -->|"isGerenteEmpresa = true"| I["Branding, Calendar, Notificações, Consolidação Hash Chaining"]
    H -->|"isGerenteEmpresa = false"| J["Redirect para /dashboard"]
    G --> K["clientService (Axios /api/v1 + Single-Flight JWT Refresh)"]
    I --> K
```
