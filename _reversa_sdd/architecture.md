# Arquitetura Geral do Sistema — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Visão Arquitetural e Topologia Lógica

O **SHM — Support Hours Manager (v2.6.0)** adota a arquitetura de **Monólito Modular Django 5 + DRF** no backend (`backend/apps/`) combinado a uma **Single Page Application (SPA) React 19 + TypeScript** desacoplada no frontend (`frontend/src/`), ambos servidos em produção por **Nginx** na mesma origem como proxy reverso unificado (`🟢 CONFIRMADO`).

Toda a documentação arquitetural complementar de nível detalhado está distribuída nos artefatos transversais abaixo:
- **C4 Nível 1 (Contexto):** [c4-context.md](file:///home/andre/Work/active/shm/_reversa_sdd/c4-context.md)
- **C4 Nível 2 (Containers):** [c4-containers.md](file:///home/andre/Work/active/shm/_reversa_sdd/c4-containers.md)
- **C4 Nível 3 (Componentes — 12 módulos):** [c4-components.md](file:///home/andre/Work/active/shm/_reversa_sdd/c4-components.md)
- **ERD Completo (35 tabelas + M2M):** [erd-complete.md](file:///home/andre/Work/active/shm/_reversa_sdd/erd-complete.md)
- **Infraestrutura e Deployment:** [deployment.md](file:///home/andre/Work/active/shm/_reversa_sdd/deployment.md)
- **Matriz de Impacto (Spec Impact Matrix):** [spec-impact-matrix.md](file:///home/andre/Work/active/shm/_reversa_sdd/traceability/spec-impact-matrix.md)

```mermaid
flowchart LR
    Browser["Browser / SPA React 19<br/>(TypeScript, TanStack Query, Axios)"] -->|"HTTPS / Mesma Origem"| Nginx["Nginx 1.27-alpine<br/>Static SPA + Proxy /api /admin"]
    Nginx -->|"HTTP :8001"| DRF["Gunicorn + Django 5 + DRF<br/>(11 Apps Modulares)"]
    Nginx -->|"/static & /media :ro"| Storage[("Volumes VPS<br/>Media, Static, Backups")]
    DRF --> DB[("PostgreSQL / SQLite IMMEDIATE<br/>35 Tabelas shm_*")]
    DRF -->|"Local-First"| Storage
    DRF -->|"Threads on_commit"| GDrive["Google Drive API v3"]
    DRF -->|"OAuth2 / Calendar v3"| GCloud["Google OAuth2 & Calendar/Meet"]
    DRF -->|"SMTP"| SMTP["SMTP / Mailpit (Dev)"]
```

---

## 2. Padrões de Projeto e Diretrizes Arquiteturais

1. **Service Layer Pattern Estrito (`🟢 CONFIRMADO`):** Regras de negócio, geração de números/protocolos (`CT-YYYY-NNNN`, `OSYYYYMMNNNN`) e orquestrações transacionais residem nas classes `*Service` (`AuthService`, `ClienteService`, `ContratoService`, `ForensicAuditService`, `ExtratoPdfService`, `PedidoService`, `CicloService`, `TarefaService`, `SaldoService`, `ComentarioService`, `NotificacaoService`, `NotificacaoConfigService`, `ScheduleService`, `GoogleCalendarService`, `GoogleDriveStorageService`).
2. **Isolamento ACID, Locks Pessimistas e Ordenação Anti-Deadlock (`🟢 CONFIRMADO` — ADR-002, ADR-007, ADR-018):**
   - Operações financeiras em `SaldoService` (`consumir`, `transferir`, `reabastecer`, `migrar_saldo_contratos_vencidos`, `compensar_debito_contrato_anterior`) usam `@transaction.atomic` com `select_for_update()`.
   - Transferências entre dois contratos ordenam os IDs via `_obter_par_contratos_com_lock_ordenado` para eliminar deadlocks.
   - Em SQLite, `settings.py` configura `transaction_mode: "IMMEDIATE"` e `timeout: 30`.
3. **Decomposição em Ciclos e Débito Exclusivo no Aceite (`🟢 CONFIRMADO` — ADR-001, ADR-008):**
   - `Pedido` funciona como agrupador Kanban; o esforço técnico é executado em `Ciclo` + `Tarefa`.
   - O saldo contratual **só é debitado** no aceite formal (`CicloService.aceitar_ciclo`), respeitando trava de tolerância de `+30%` sobre `horas_estimadas` (exige justificativa e auditoria N1 se exceder).
4. **Trilha Forense Imutável com Hash Chaining RFC 8785 e Selo Diário (`🟢 CONFIRMADO` — ADR-011, ADR-012, ADR-014, ADR-019):**
   - `ForensicAuditService` serializa payloads com canonicalização JSON RFC 8785 (`backend/apps/core/canonical_json.py`), encadeando `previous_hash` → `current_hash` por `particao` e `sequencia` monotônica.
   - `AuditDailySeal` sela diariamente cada partição (`selo_digest`).
   - Imutabilidade garantida por bloqueio no ORM + trigger PostgreSQL `trg_forensic_audit_immutable` (`BEFORE UPDATE OR DELETE`), além de verificação offline via script Python 3 distribuído na UI (`verificador_script.ts`).
5. **Motor Dual-Engine de Extrato Oficial em PDF + Branding Singleton (`🟢 CONFIRMADO` — ADR-016, ADR-017):**
   - `ExtratoPdfService` renderiza PDFs vetoriais via **WeasyPrint** (HTML + CSS Paged Media `@page`) com fallback automático para **ReportLab Platypus**.
   - `ConfiguracaoBranding` (singleton `id=1`, cache `3600s`, upload máx. `5 MB` validado por Pillow) injeta logotipo, CNPJ, contatos e rubrica digitalizada nos relatórios e na UI da SPA.
6. **Storage Híbrido Local-First com Espelhamento Google Drive (`🟢 CONFIRMADO` — ADR-015, ADR-019):**
   - Anexos de pedidos, comentários e extratos são gravados em `MEDIA_ROOT` com cálculo streaming de `hash_sha256` e enfileirados em `RegistroSincronizacaoDrive`.
   - Após `transaction.on_commit`, threads assíncronas enviam para a pasta do cliente no Google Drive (`role: reader` compartilhada com `email_google_drive`).
7. **Central Declarativa de Notificações e Supressão do Autor (`🟢 CONFIRMADO` — ADR-009, ADR-010, ADR-014):**
   - `NotificacaoConfigService` mantém 35 códigos de eventos em 7 categorias (`autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos`, `schedule`).
   - Invariante universal in-app (RN-08): o autor logado nunca recebe alerta no próprio sininho. Para e-mails, aplica-se a flag configurável `nao_enviar_autor` (RN-09).
8. **Autenticação Tri-Modal & Magic Links sem Atrito (`🟢 CONFIRMADO` — ADR-003, ADR-005, ADR-006, ADR-021):**
   - Autenticação via JWT (`SimpleJWT`: access `60m`, refresh `7d` com rotação e blacklist), Google OAuth2 (restrito a usuários ativos pré-cadastrados) e Magic Login (`15m`).
   - Fluxos externos de cliente/contrato/ciclo operam via tokens UUID single-use com captura de IP e User-Agent.

---

## 3. Mapa de Integrações Externas e APIs

### 3.1 APIs Produzidas pelo SHM (`backend/config/urls.py`) 🟢 CONFIRMADO

| Prefixo / Rota | Tipo | Autenticação / Acesso | Finalidade |
|---|---|---|---|
| `/api/v1/status/` | REST JSON | `AllowAny` | Health check e metadados da release `2.6.0` |
| `/api/schema/` & `/api/docs/` | OpenAPI 3 / Swagger UI | `drf-spectacular` | Contrato OpenAPI gerado automaticamente |
| `/api/v1/auth/` | REST JSON | `AllowAny` (login/refresh/OAuth/magic) + `IsAuthenticated` (`/me/`, `/users/`) | Identidade, tokens JWT e gestão de usuários |
| `/api/v1/clientes/` | REST JSON | JWT + RBAC (`AllowAny` apenas em `/aceite/{token}/`) | Gestão cadastral PF/PJ, colaboradores, Drive ACL |
| `/api/v1/contratos/` | REST JSON + PDF Blob | JWT + RBAC (`AllowAny` em `/aceite/{token}/`, `/confirmar-email/`, `/recusar-email/`) | Contratos, docs SHA-256, opt-in e-mail, extratos PDF |
| `/api/v1/auditoria/` | REST JSON | `IsEmpresaAdmin` | Painel de integridade, selos diários e execução manual |
| `/api/v1/pedidos/` | REST JSON + Multipart | JWT + Tenant (`cliente_id`) | OS `OSYYYYMMNNNN`, Kanban, anexos híbridos |
| `/api/v1/ciclos/` | REST JSON | JWT + RBAC (`AllowAny` em `/publico/{token}/`) | Orçamentos, execução, aceite, avaliação `1–5★` |
| `/api/v1/tarefas/` | REST JSON | JWT + `IsEmpresaUser` (escrita) | Apontamentos de horas reais |
| `/api/v1/saldo/` | REST JSON | JWT (`IsEmpresaAdmin` para mutações) | Extrato ledger, transferência, reabastecimento, migração |
| `/api/v1/comunicacao/` | REST JSON + Multipart | JWT + Tenant / `IsAuthorOrReadOnly` | Threads em árvore, reações, anexos/áudio, conversão em tarefa |
| `/api/v1/notificacoes/` | REST JSON | JWT + `is_empresa` (configurações) | Sininho in-app, timeline, matriz 35 eventos |
| `/api/v1/schedule/` | REST JSON | JWT + Tenant / `IsEmpresaAdmin` (config) | Agendamentos, Google Meet, diagnóstico Calendar |
| `/api/v1/branding/` & `/api/v1/admin/branding/` | REST JSON + Multipart | `AllowAny` (público) / `IsEmpresaAdmin` (admin) | Identidade corporativa singleton (`id=1`) |
| `/admin/` | HTML (Django Admin) | Sessão Django Staff/Superuser | Administração técnica de registros |

### 3.2 APIs e Serviços Externos Consumidos (`🟢 CONFIRMADO`)

| Serviço | Cliente / Arquivo | Protocolo & Credencial | Fallback / Resiliência |
|---|---|---|---|
| **Google OAuth2** | `backend/apps/accounts/services.py` (`google-auth`) | HTTPS / ID Token (`GOOGLE_CLIENT_ID`) | Rejeita login se `GOOGLE_CLIENT_ID` ausente, token inválido ou usuário inexistente/inativo. |
| **Google Calendar & Meet API v3** | `backend/apps/schedule/google_service.py` (`requests` + `google-auth`) | HTTPS REST JSON / Service Account (`google_credentials.json`) | Opera em **modo simulação** (`mock_evt_<id>`) na ausência de credenciais; diagnóstico via `/schedule/config/testar-conexao/`. |
| **Google Drive API v3** | `backend/apps/core/storage/google_drive_service.py` | HTTPS REST / Service Account ou OAuth2 (`autorizar_google_drive`) | Modo **Local-First**: falha de rede não bloqueia upload; registro fica em `erro` na tabela `shm_registro_sincronizacao_drive` para retry. |
| **SMTP / Mailpit** | `django.core.mail` (`backend/config/settings.py`) | SMTP (`EMAIL_HOST`, `EMAIL_PORT`, TLS/SSL) | Em `IS_TESTING` troca para `locmem.EmailBackend`; em dev usa Mailpit (`:1025` / `:8025`) ou `dev_mail_server.py`. |

---

## 4. Segurança e Modelo Multi-Tenant

O modelo de acesso detalhado em [permissions.md](file:///home/andre/Work/active/shm/_reversa_sdd/permissions.md) combina:
- **Padrão Global DRF:** `IsAuthenticated` (`JWTAuthentication` + `SessionAuthentication`).
- **4 Papéis RBAC (`UserRole`):** `EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `CLIENTE_GERENTE`, `CLIENTE_ANALISTA` (além de `is_superuser`/`is_staff`).
- **Isolamento por Tenant:** aplicado via `get_queryset` na maioria dos ViewSets (`ClienteViewSet`, `ContratoViewSet`, `PedidoViewSet`, `SaldoViewSet`, `ComentarioViewSet`, `AgendamentoViewSet`, `NotificationViewSet`), porém **com lacunas críticas identificadas** na seção 5 abaixo.
- **Hardening de Produção (`settings.py`):** bloqueia boot quando `DEBUG=False` com `SECRET_KEY` insegura/padrão ou `ALLOWED_HOSTS` contendo `*`.

---

## 5. Catálogo Consolidado de Dívidas Técnicas, Riscos e Lacunas

| ID | Severidade | Categoria | Descrição Baseada em Evidência | Origem | Confiança |
|---|---|---|---|---|---|
| **DT-01** | **Crítica** | Segurança / Multi-Tenant | Ausência de filtro de tenant (`cliente_id`) em `get_queryset` em `CicloViewSet` (`ciclos/views.py:16`), `TarefaViewSet` (`tarefas/views.py:10`), `TimelineViewSet` (`notificacoes/views.py:25-34`) e `UserListCreateView` (`GET /api/v1/auth/users/`, `accounts/views.py:34`), permitindo acesso cross-tenant via chamada direta à API. | `permissions.md` (Seção 4) | 🟢 CONFIRMADO |
| **DT-02** | **Alta** | Segurança / RBAC | Precedência implícita de `and` antes de `or` sem parênteses em `IsEmpresaUser.has_permission` (`core/permissions.py:12-15`) e permissividade de `EMPRESA_TECNICO` em endpoints documentados como administrativos (`ConfiguracaoNotificacaoViewSet` e `ClienteViewSet._check_cliente_gerente_access`). | `permissions.md` (Seção 4) | 🟢 CONFIRMADO |
| **DT-03** | **Alta** | Operação / Infraestrutura | `docker-compose.prod.yml` monta `./data/db.sqlite3` com 3 workers Gunicorn em vez de PostgreSQL, embora o trigger físico de imutabilidade forense (`trg_forensic_audit_immutable`) exista apenas para PostgreSQL. | `docker-compose.prod.yml`, `data-dictionary.md`, `soul.md` | 🟢 CONFIRMADO |
| **DT-04** | **Alta** | Operação / Automação | Ausência de serviço scheduler/cron containerizado em `docker-compose.prod.yml` para os 4 management commands periódicos (`enviar_extratos_mensais`, `verificar_expiracao_contratos`, `processar_lembretes_schedule`, `sincronizar_storage_drive`), além de ausência de pipeline CI/CD (`.github/workflows/`). | `domain.md` (Seção 5), `inventory.md`, `docker-compose.prod.yml` — *Spec alvo: serviço periódico dedicado com tarefa agendada única (`questions.md#pergunta-18.1`, 2026-12-16); CI/CD permanece sem decisão.* | 🟢 CONFIRMADO / 🟡 INFERIDO |
| **DT-05** | **Média** | Bug Frontend (Logs) | Chamadas `GET /api/v1/contratos/?client=[object Object]&queryKey[]=contratos&signal=[object AbortSignal]` registradas em `.logs/backend.err.log`, indicando passagem direta de método API como `queryFn` no TanStack Query sem wrapper arrow function. | `domain.md` (Seção 4.1) | 🟢 CONFIRMADO / 🟡 INFERIDO |
| **DT-06** | **Média** | Qualidade / Testes | Frontend sem test runner automatizado (Vitest/Jest/Playwright) em `frontend/package.json`; cobertura limitada a `2` arquivos TypeScript de asserção manual (`NovoPedidoModal.test.ts`, `verificador_script.test.ts`). | `inventory.md`, `dependencies.md` | 🟢 CONFIRMADO |
| **DT-07** | **Média** | Domínio / Regras | Divergência entre `Q-01` em `questions.md` (exigiria aditivo prévio acima de +30%) e `RN-03` implementada (`CicloService.validar_tolerancia_horas` permite aceite com `justificativa_excedente` + auditoria N1). *`questions.md#pergunta-12.1` permanece sem resposta (2026-12-16).* | `domain.md` (Seção 5) | 🔴 LACUNA |
| **DT-08** | **Baixa** | Domínio / Schedule | Enums `StatusAgendamento` (`em_andamento`, `realizado`) e `StatusPresenca` (`confirmado`, `recusado`) declarados nos models de `schedule` sem rotinas automáticas ou endpoints de RSVP implementados. *Spec alvo: implementar rotinas/endpoints próprios (`questions.md#pergunta-17.2`, 2026-12-16).* | `domain.md` (Seção 5), `state-machines.md` | 🟢 CONFIRMADO |
| **DT-09** | **Baixa** | Infraestrutura / Config | Manutenção duplicada de regras de proxy reverso e rotas entre `frontend/nginx.conf`, `nginx.prod.conf` e `frontend/vite.config.ts`. | `adrs/020-*.md`, `nginx.prod.conf`, `frontend/nginx.conf` | 🟢 CONFIRMADO |

---

## 6. Índice de Decisões Arquiteturais (ADRs)

As 22 decisões arquiteturais retroativas extraídas pelo Detetive estão documentadas em `_reversa_sdd/adrs/`:

| ADR | Título Resumido | Tema Principal |
|---|---|---|
| `001` | [001-decomposicao-em-ciclos-e-debito-no-aceite.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/001-decomposicao-em-ciclos-e-debito-no-aceite.md) | Decomposição de Pedido em Ciclos e débito exclusivo no aceite |
| `002` | [002-ledger-imutavel-historico-saldo.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/002-ledger-imutavel-historico-saldo.md) | Ledger imutável `HistoricoSaldo` |
| `003` | [003-magic-links-publicos-sem-atrito.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/003-magic-links-publicos-sem-atrito.md) | Magic Links públicos UUID single-use |
| `004` | [004-integridade-criptografica-sha256-em-documentos.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/004-integridade-criptografica-sha256-em-documentos.md) | Integridade SHA-256 em documentos contratuais |
| `005` | [005-aprovacao-cadastral-de-clientes-por-magic-link.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/005-aprovacao-cadastral-de-clientes-por-magic-link.md) | Aceite cadastral de cliente via Magic Link |
| `006` | [006-avaliacao-de-satisfacao-pos-aceite.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/006-avaliacao-de-satisfacao-pos-aceite.md) | Avaliação `1–5★` pós-aceite |
| `007` | [007-compensacao-de-debitos-e-resgate-atomico-de-saldo.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/007-compensacao-de-debitos-e-resgate-atomico-de-saldo.md) | Compensação de débito e migração atômica com lock ordenado |
| `008` | [008-trava-tolerancia-ciclos.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/008-trava-tolerancia-ciclos.md) | Trava de tolerância `+30%` em ciclos |
| `009` | [009-central-declarativa-notificacoes.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/009-central-declarativa-notificacoes.md) | Central declarativa de 35 notificações |
| `010` | [010-supressao-notificacoes-autor.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/010-supressao-notificacoes-autor.md) | Invariante do sininho e supressão configurável do autor |
| `011` | [011-trilha-auditoria-forense-hash-chaining-rfc8785.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/011-trilha-auditoria-forense-hash-chaining-rfc8785.md) | Trilha forense com Hash Chaining RFC 8785 |
| `012` | [012-documentacao-pericial-autocontida-indice-flutuante.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/012-documentacao-pericial-autocontida-indice-flutuante.md) | Documentação pericial autocontida e verificador offline |
| `013` | [013-agendamento-reunioes-google-meet-e-auditoria.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/013-agendamento-reunioes-google-meet-e-auditoria.md) | Agendamento de reuniões e integração Google Meet |
| `014` | [014-desacoplamento-painel-hash-chaining-e-governanca-notificacoes.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/014-desacoplamento-painel-hash-chaining-e-governanca-notificacoes.md) | Painel dedicado Hash Chaining e governança de notificações |
| `015` | [015-storage-hibrido-vps-google-drive.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/015-storage-hibrido-vps-google-drive.md) | Storage híbrido VPS + Google Drive |
| `016` | [016-extrato-contrato-dual-engine-pdf-e-raio-x.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/016-extrato-contrato-dual-engine-pdf-e-raio-x.md) | Extrato PDF dual-engine (WeasyPrint / ReportLab) |
| `017` | [017-branding-corporativo-singleton-e-validacao-5mb.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/017-branding-corporativo-singleton-e-validacao-5mb.md) | Branding corporativo singleton e validação `5 MB` |
| `018` | [018-sqlite-immediate-e-dual-database.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/018-sqlite-immediate-e-dual-database.md) | SQLite `IMMEDIATE` e suporte dual-database |
| `019` | [019-oauth-google-drive-rotacao-permissoes-e-governanca-cloud.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/019-oauth-google-drive-rotacao-permissoes-e-governanca-cloud.md) | OAuth Drive e rotação de permissões por cliente |
| `020` | [020-topologia-docker-compose-nginx-proxy-reverso.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/020-topologia-docker-compose-nginx-proxy-reverso.md) | Topologia Docker Compose e Nginx proxy reverso |
| `021` | [021-hardening-seguranca-producao-e-oauth2.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/021-hardening-seguranca-producao-e-oauth2.md) | Hardening `DEBUG=False`, `SECRET_KEY`, `ALLOWED_HOSTS` |
| `022` | [022-modal-novo-pedido-kanban-e-design-system.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/022-modal-novo-pedido-kanban-e-design-system.md) | Modal Novo Pedido no Kanban e `ConfirmModal` |
