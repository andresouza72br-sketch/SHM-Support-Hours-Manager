# Diagrama C4 — Nível 3: Componentes — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fontes: `.reversa/context/modules.json`, `backend/config/urls.py`, `backend/apps/*`, `frontend/src/*`  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Visão de Componentes

Este documento detalha os componentes internos dos **dois containers principais** da arquitetura do SHM:
1. **Container Backend (Monólito Modular Django 5 + DRF):** particionado em **11 apps de domínio** em `backend/apps/`, estruturados sob o padrão *Service Layer* + *DRF ViewSets/Views*.
2. **Container Frontend (SPA React 19 + TypeScript):** estruturado em roteamento (`App.tsx`), cliente HTTP com interceptor JWT (`api/client.ts`), contextos globais, 22 páginas de domínio/públicas, componentes especializados e utilitários client-side.

---

## 2. Container Backend — Diagrama C4 de Componentes (11 Apps Django) 🟢 CONFIRMADO

```mermaid
flowchart TB
    Nginx["Nginx Reverse Proxy<br/>(/api/v1/*, /api/docs/, /admin/)"] --> Router["config/urls.py + DRF + SimpleJWT"]

    subgraph Backend["Backend Monólito Modular — Django 5 + DRF (backend/apps/)"]
        subgraph CamadaAcesso["Identidade & Controle"]
            Accounts["accounts<br/>AuthService (JWT, Google OAuth2,<br/>Magic Login 15m), User RBAC"]
        end

        subgraph CamadaComercial["Clientes, Contratos & Ledger"]
            Clientes["clientes<br/>ClienteService (PF/PJ, CPF/CNPJ,<br/>Aceite 7d, Drive ACL, AuditLog)"]
            Contratos["contratos<br/>ContratoService, ContratoDocumentoService,<br/>ForensicAuditService (RFC 8785 & Selo),<br/>ExtratoPdfService (WeasyPrint/ReportLab)"]
            Saldo["saldo<br/>SaldoService (Ledger imutável,<br/>locks ordenados anti-deadlock,<br/>migração & compensação)"]
        end

        subgraph CamadaOperacional["Operação de Suporte"]
            Pedidos["pedidos<br/>PedidoService (OSYYYYMMNNNN,<br/>Kanban, anexos máx. 10,<br/>sincronização de status)"]
            Ciclos["ciclos<br/>CicloService (+30% tolerância,<br/>débito no aceite, avaliação 1-5★),<br/>CicloMagicLinkService"]
            Tarefas["tarefas<br/>TarefaService (apontamento horas,<br/>recálculo atômico de ciclos)"]
        end

        subgraph CamadaColab["Comunicação, Notificações & Agenda"]
            Comunicacao["comunicacao<br/>ComentarioService (threads árvore,<br/>reações, conversão em tarefa)"]
            Notificacoes["notificacoes<br/>NotificacaoConfigService (35 eventos),<br/>NotificacaoService (supressão autor,<br/>in-app, timeline, e-mail HTML)"]
            Schedule["schedule<br/>ScheduleService (lembretes 24h/30m/15m),<br/>GoogleCalendarService (Meet / fallback)"]
        end

        subgraph CamadaCore["Infraestrutura Transversal"]
            Core["core<br/>permissions.py, canonical_json.py,<br/>ConfiguracaoBranding (Singleton id=1),<br/>HybridStorage & GoogleDriveStorageService"]
        end
    end

    Router --> Accounts
    Router --> Clientes
    Router --> Contratos
    Router --> Pedidos
    Router --> Ciclos
    Router --> Tarefas
    Router --> Saldo
    Router --> Comunicacao
    Router --> Notificacoes
    Router --> Schedule
    Router --> Core

    Pedidos --> Ciclos
    Tarefas --> Ciclos
    Ciclos --> Pedidos
    Ciclos --> Saldo
    Saldo --> Contratos
    Comunicacao --> Tarefas
    Contratos --> Saldo
    Schedule --> Notificacoes
    Clientes --> Core
    Pedidos --> Core
    Comunicacao --> Core
    Contratos --> Core
    Accounts --> Notificacoes
    Clientes --> Notificacoes
    Contratos --> Notificacoes
    Ciclos --> Notificacoes
    Saldo --> Notificacoes
    Comunicacao --> Notificacoes
```

---

## 3. Container Frontend — Diagrama C4 de Componentes (SPA React 19) 🟢 CONFIRMADO

```mermaid
flowchart TB
    User["Usuário Web / Signatário Externo"] --> AppRouter["App.tsx (React Router v7)<br/>Rotas Protegidas vs Públicas"]

    subgraph FrontendSPA["Frontend SPA — React 19 + TypeScript (frontend/src/)"]
        subgraph Contextos["Estado Global & Infra HTTP"]
            AuthCtx["AuthContext<br/>JWT localStorage + RBAC helpers"]
            ThemeCtx["ThemeContext<br/>Light / Dark (.dark)"]
            ToastCtx["ToastContext<br/>Notificações transitórias"]
            QueryClient["TanStack Query v5<br/>Cache 120s + normalizeArray"]
            ApiClient["api/client.ts (Axios)<br/>Bearer Token + Interceptor Refresh JWT"]
        end

        subgraph PaginasInternas["Páginas Protegidas (Operação & Admin)"]
            DashKanban["DashboardPage / KanbanBoard<br/>NovoPedidoModal + GravadorAudio (MP3)"]
            GestaoClientes["ClientesPage / ContratosPage /<br/>ExtratoContratoPage / SaldoPage"]
            ExecCiclos["PedidoDetailPage / CicloCarousel /<br/>Threads & Tarefas"]
            AgendaUI["SchedulePage / ModalAgendamento"]
            AdminPainel["AdminDashboardPage /<br/>LogHashChainingPage /<br/>Configuracoes (Notificacoes, Branding, Sistema)"]
        end

        subgraph PaginasPublicas["Páginas Públicas & Utilitários Offline"]
            MagicUI["Login / MagicLogin / AceiteCliente /<br/>AceiteContrato / ConfirmarEmail / AcaoCiclo"]
            PericiaUI["DocumentacaoPericial /<br/>PublicoAuditoriaForense<br/>verificador_script.ts (Python 3 offline)"]
        end
    end

    AppRouter --> AuthCtx
    AppRouter --> PaginasInternas
    AppRouter --> PaginasPublicas
    PaginasInternas --> QueryClient
    PaginasPublicas --> ApiClient
    QueryClient --> ApiClient
    AuthCtx --> ApiClient
    DashKanban --> ThemeCtx
    PaginasInternas --> ToastCtx
    ApiClient -->|"HTTP JSON / Multipart / Blob PDF"| BackendAPI["Backend API (/api/v1/*)"]
```

---

## 4. Catálogo Detalhado de Responsabilidades dos 12 Módulos

| # | Módulo | Caminho | Principais Serviços / Arquivos | Responsabilidades Centrais | Dependências Diretas | Confiança |
|---|---|---|---|---|---|---|
| 1 | `accounts` | `backend/apps/accounts/` | `AuthService`, `User`, `PasswordlessLoginToken` | Autenticação JWT, Google OAuth2 estrito, Magic Login (`15m`), modelo `User` com 4 papéis RBAC. | `clientes`, `notificacoes`, `core` | 🟢 CONFIRMADO |
| 2 | `clientes` | `backend/apps/clientes/` | `ClienteService`, `Cliente`, `ClienteAceiteLink`, `ClienteAuditLog` | Cadastro PF/PJ, validação CPF/CNPJ, aceite cadastral (`7d`), gestão de colaboradores, exclusão com justificativa >= 10 chars, troca de `email_google_drive`. | `accounts`, `core`, `contratos`, `notificacoes` | 🟢 CONFIRMADO |
| 3 | `contratos` | `backend/apps/contratos/` | `ContratoService`, `ContratoDocumentoService`, `ForensicAuditService`, `ExtratoPdfService` | Contratos/aditivos `CT-YYYY-NNNN`, carência, docs SHA-256 (máx. 5 / 25 MB), opt-in e-mail (`15d`), trilha forense RFC 8785, selo diário e extrato PDF dual-engine. | `accounts`, `clientes`, `core`, `ciclos`, `pedidos`, `saldo`, `notificacoes` | 🟢 CONFIRMADO |
| 4 | `pedidos` | `backend/apps/pedidos/` | `PedidoService`, `Pedido`, `AnexoPedido` | Ordens de serviço `OSYYYYMMNNNN`, painel Kanban, limite de 10 anexos, espelhamento Drive via signals e derivação de status pelos ciclos. | `clientes`, `contratos`, `ciclos`, `core`, `notificacoes`, `accounts` | 🟢 CONFIRMADO |
| 5 | `ciclos` | `backend/apps/ciclos/` | `CicloService`, `CicloMagicLinkService`, `Ciclo`, `CicloMagicLink`, `AvaliacaoCiclo` | Decomposição do pedido em ciclos orçados, trava de tolerância `+30%`, débito no aceite, avaliação `1–5★`, Magic Links single-use (`7d`/`90d`). | `pedidos`, `tarefas`, `saldo`, `contratos`, `notificacoes`, `accounts`, `core` | 🟢 CONFIRMADO |
| 6 | `tarefas` | `backend/apps/tarefas/` | `TarefaService`, `Tarefa` | Apontamento de horas previstas/realizadas/canceladas e recálculo atômico de `ciclo.horas_realizadas`. | `ciclos`, `core`, `accounts` | 🟢 CONFIRMADO |
| 7 | `saldo` | `backend/apps/saldo/` | `SaldoService`, `HistoricoSaldo`, `TransferenciaSaldo`, `Reabastecimento` | Ledger contábil imutável, consumo no aceite, transferência, reabastecimento, migração de saldo de contrato vencido e compensação de débito com lock ordenado. | `contratos`, `notificacoes`, `pedidos`, `ciclos`, `accounts`, `core` | 🟢 CONFIRMADO |
| 8 | `comunicacao` | `backend/apps/comunicacao/` | `ComentarioService`, `Comentario`, `AnexoComentario`, `ReacaoComentario` | Comentários em árvore (`parent`), anexos híbridos com SHA-256 (incl. MP3), reações toggle e conversão de comentário em tarefa. | `ciclos`, `tarefas`, `notificacoes`, `accounts`, `core` | 🟢 CONFIRMADO |
| 9 | `notificacoes` | `backend/apps/notificacoes/` | `NotificacaoConfigService`, `NotificacaoService`, `email_templates.py` | Central declarativa de 35 eventos em 7 categorias, invariante in-app sem auto-alerta, supressão configurável de e-mail para o autor, timeline e e-mails HTML. | `accounts`, `pedidos`, `ciclos`, `contratos`, `schedule`, `core` | 🟢 CONFIRMADO |
| 10 | `schedule` | `backend/apps/schedule/` | `ScheduleService`, `GoogleCalendarService`, `ConfiguracaoSchedule` | Agendamento de reuniões vinculadas a cliente/pedido/ciclo/tarefa, integração Google Calendar/Meet (ou simulação offline), lembretes `24h`/`30m`/`15m`. | `accounts`, `clientes`, `pedidos`, `ciclos`, `tarefas`, `notificacoes`, `contratos`, `core` | 🟢 CONFIRMADO |
| 11 | `core` | `backend/apps/core/` | `permissions.py`, `canonical_json.py`, `storage/*`, `ConfiguracaoBranding` | Permissões DRF, JSON canônico RFC 8785, storage híbrido local-first + Google Drive (`RegistroSincronizacaoDrive`), branding corporativo singleton (`id=1`), exception handler. | `accounts`, `clientes`, `pedidos`, `comunicacao`, `contratos` | 🟢 CONFIRMADO |
| 12 | `frontend` | `frontend/src/` | `App.tsx`, `api/client.ts`, `contexts/*`, 22 páginas, `mp3Encoder.ts`, `verificador_script.ts` | SPA React 19 completa, interceptor de refresh JWT, Kanban com modal de novo pedido e gravador MP3 client-side, dashboard admin, auditoria Hash Chaining e script pericial Python 3 offline. | Consome os 11 módulos backend via `/api/v1/*` | 🟢 CONFIRMADO |
