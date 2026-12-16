# Módulo `frontend` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Node.js (`>= 20`) e npm instalados, com dependências de `frontend/package.json` (`react ^19`, `react-router-dom ^7.2`, `@tanstack/react-query ^5.66`, `axios ^1.7.9`, `tailwindcss ^3.4`, `lucide-react`, `@breezystack/lamejs`, `typescript ^5.7.3`, `vite ^6.1`). 🟢
- [ ] Backend Django disponível em `http://127.0.0.1:8001` (dev Vite proxy `/api` e `/media`) ou `backend:8001` / `shm_prod_backend:8001` (Nginx). 🟢
- [ ] Variável `VITE_GOOGLE_CLIENT_ID` configurada em `frontend/.env` para habilitar Google OAuth2 / One-Tap (`frontend/.env.example:7`). 🟢
- [ ] Diretrizes visuais e tokens de `DESIGN.md` e `PRODUCT.md` alinhados (`ADR-022`). 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Configurar build Vite, TypeScript, Tailwind CSS, Nginx e Bootstrap (`main.tsx`, `ErrorBoundary`)**
  - Origem no legado: `frontend/package.json:1-33`, `frontend/vite.config.ts:1-27`, `frontend/nginx.conf:1-67`, `frontend/index.html:1-13`, `frontend/tailwind.config.js:1-22`, `frontend/postcss.config.js:1-6`, `frontend/tsconfig.json:1-24`, `frontend/src/vite-env.d.ts:1-10`, `frontend/src/index.css:1-101`, `frontend/src/main.tsx:1-26`, `frontend/src/components/ui/ErrorBoundary.tsx:1-56`
  - Critério de pronto: `npm run build` (`tsc && vite build`) compila sem erros; `QueryClient` configurado (`staleTime: 2min`, `retry: 1`, `refetchOnWindowFocus: false`); `ErrorBoundary` captura erros globais; proxy `/api` e `/media` ativo.
  - Confiança: 🟢

- [ ] **T-02 — Implementar contratos de tipagem TypeScript e `getUserRoleBadgeInfo`**
  - Origem no legado: `frontend/src/types/index.ts:1-663`
  - Critério de pronto: Interfaces tipadas para todos os domínios (`User`, `Cliente`, `Contrato`, `Pedido`, `Ciclo`, `Tarefa`, `Comentario`, `ConfiguracaoNotificacao`, `ForensicAuditLog`, `AuditDailySeal`, `Agendamento`, `BrandingPublico`, `ConfiguracaoBrandingAdmin`) e helper `getUserRoleBadgeInfo` funcionais.
  - Confiança: 🟢

- [ ] **T-03 — Implementar cliente Axios `api`, interceptor single-flight JWT e `clientService` (14 namespaces)**
  - Origem no legado: `frontend/src/api/client.ts:1-475`
  - Critério de pronto: `normalizeArray`, injeção de `Bearer`, remoção de `Content-Type` para `FormData`, `refreshTokenPromise` deduplicado em `401` e todos os métodos de `auth`, `contratos`, `clientes`/`usuarios`, `pedidos`, `ciclos`, `tarefas`, `comunicacao`, `notificacoes`, `configuracoesNotificacoes`, `saldo`, `auditoria`, `schedule`, `branding` e `system` operacionais.
  - Confiança: 🟢

- [ ] **T-04 — Implementar contextos globais (`AuthContext`, `ThemeContext`, `ToastContext`) e componentes UI base**
  - Origem no legado: `frontend/src/contexts/AuthContext.tsx:1-82`, `ThemeContext.tsx:1-102`, `ToastContext.tsx:1-113`, `frontend/src/components/ui/ConfirmModal.tsx:1-204`, `ScrollToTopButton.tsx:1-60`, `ThemeToggle.tsx:1-105`
  - Critério de pronto: Hidratação de `/auth/me/`, flags RBAC derivadas (`isEmpresa`, `isEmpresaGerente`, `isCliente`, `canApprove`), tema Light/Dark persistido em `shm_theme`, toasts com `aria-live="polite"` e auto-dismiss de `3000ms`, e `ConfirmModal` padronizado.
  - Confiança: 🟢

- [ ] **T-05 — Implementar roteamento SPA (`App.tsx`) e Layout Shell (`AppLayout`, `Header`, `SidebarContratos`)**
  - Origem no legado: `frontend/src/App.tsx:1-104`, `frontend/src/components/layout/AppLayout.tsx:1-65`, `Header.tsx:1-715`, `SidebarContratos.tsx:1-364`
  - Critério de pronto: Todas as rotas protegidas, `/admin/*`, redirects legados e portais públicos mapeados; `Header` consome `branding.getPublico()`, `system.status()` e faz polling de notificações a cada `10000ms`; `SidebarContratos` sincroniza `?contrato=<id>`.
  - Confiança: 🟢

- [ ] **T-06 — Implementar autenticação tradicional e Google OAuth2 Dual-Mode**
  - Origem no legado: `frontend/src/pages/LoginPage.tsx:1-142`, `frontend/src/components/auth/GoogleLoginButton.tsx:1-225`
  - Critério de pronto: Login por usuário/senha e Google GSI (popup `initTokenClient` + One-Tap `accounts.id`) redirecionando `EMPRESA_*`/`is_staff` para `/admin/dashboard` e clientes para `/dashboard`.
  - Confiança: 🟢

- [ ] **T-07 — Implementar Dashboard Kanban 6 colunas, `NovoPedidoModal`, `GravadorAudio` e `mp3Encoder`**
  - Origem no legado: `frontend/src/pages/DashboardPage.tsx:1-112`, `NovoPedidoPage.tsx:1-10`, `components/kanban/KanbanBoard.tsx:1-229`, `components/pedidos/NovoPedidoModal.tsx:1-625`, `GravadorAudio.tsx:1-409`, `utils/mp3Encoder.ts:1-108`
  - Critério de pronto: Kanban com polling `5000ms` e drag-to-scroll (`>4px`); `NovoPedidoModal` sobreposto (`ADR-022`) com trava de scroll, dirty check, até 10 anexos (`<= 25 MB`) e `GravadorAudio` gravando até `600s` com codificação MP3 `128 kbps` (e fallback).
  - Confiança: 🟢

- [ ] **T-08 — Implementar fluxo de Detalhe, Análise, Execução e `CicloCarousel`**
  - Origem no legado: `frontend/src/pages/DetalhePedidoPage.tsx:1-563`, `AnalisePedidoPage.tsx:1-784`, `ExecucaoCicloPage.tsx:1-350`, `components/ciclos/CicloCarousel.tsx:1-1772`
  - Critério de pronto: Decomposição em ciclos, vínculo de anexos, apontamento de tarefas, threads de comentários em árvore (`4000ms`, até 3 anexos `<= 25 MB`), reações, conversão em tarefa, `justificativa_excedente` no aceite, avaliação 1–5★ e monitoramento de storage Drive (`10000ms`).
  - Confiança: 🟢

- [ ] **T-09 — Implementar Painel Administrativo e Gestão de Clientes (ViaCEP, Usuários e Exclusão Auditada)**
  - Origem no legado: `frontend/src/pages/AdminDashboardPage.tsx:1-830`, `ClientesPage.tsx:1-597`, `components/clientes/NovoClienteModal.tsx:1-1365`, `ClienteUsuariosModal.tsx:1-627`, `RemoverClienteModal.tsx:1-303`
  - Critério de pronto: Painel admin com polling `5000ms`; cadastro PF/PJ com consulta ViaCEP; CRUD/convite/toggle de usuários do cliente; exclusão auditada com justificativa; sincronização manual de pasta Drive.
  - Confiança: 🟢

- [ ] **T-10 — Implementar Gestão de Contratos, Documentos SHA-256, Migração de Saldo e Extrato Oficial PDF**
  - Origem no legado: `frontend/src/pages/ContratosPage.tsx:1-617`, `ExtratoContratoPage.tsx:1-923`, `components/contratos/{NovoContratoModal,DocumentosContratoModal,RemoverDocumentoContratoModal,CancelarContratoModal,EnviarExtratoModal,GerenteClienteEmailsModal,MigracaoSaldoModal}.tsx`
  - Critério de pronto: CRUD/renovação/cancelamento/conclusão de contratos; upload/download/remoção/verificação SHA-256 de documentos; migração de saldo; `ExtratoContratoPage` com polling `6000ms`, download PDF exibindo `X-SHA256-Checksum` e envio por e-mail.
  - Confiança: 🟢

- [ ] **T-11 — Implementar Auditoria Forense, Documentações Interativas e Script Verificador**
  - Origem no legado: `frontend/src/pages/LogHashChainingPage.tsx:1-587`, `DocumentacaoAuditoriaPage.tsx:1-247`, `DocumentacaoStoragePage.tsx:1-238`, `components/contratos/TimelineAuditoriaContrato.tsx:1-637`, `components/documentacao/*.tsx`, `components/documentacao-storage/*.tsx`, `utils/verificador_script.ts:1-203`
  - Critério de pronto: Painel `LogHashChainingPage` (guard `isGerenteEmpresa`), timeline forense por contrato, páginas de documentação com TOC sincronizado e download de `verificador_independente.py` (corrigindo ou documentando `EC-FRONT-01`).
  - Confiança: 🟢

- [ ] **T-12 — Implementar Agenda/Schedule, `ModalAgendamento` (5 presets), `ProximaReuniaoWidget`, Perfil e Config Google Calendar**
  - Origem no legado: `frontend/src/pages/SchedulePage.tsx:1-1281`, `PerfilPage.tsx:1-243`, `ConfiguracoesSistemaPage.tsx:1-352`, `components/dashboard/ProximaReuniaoWidget.tsx:1-242`, `components/schedule/ModalAgendamento.tsx:1-1589`, `ManualGoogleCalendarModal.tsx:1-549`
  - Critério de pronto: `SchedulePage` com polling `30000ms` e calendário mensal; `ModalAgendamento` com 5 presets e duração padrão `45 min`; diagnóstico e teste de conexão Google Calendar em `ConfiguracoesSistemaPage`.
  - Confiança: 🟢

- [ ] **T-13 — Implementar Configurações Gerenciais de Branding e Notificações**
  - Origem no legado: `frontend/src/pages/ConfiguracoesBrandingPage.tsx:1-705`, `ConfiguracoesNotificacoesPage.tsx:1-578`
  - Critério de pronto: `ConfiguracoesBrandingPage` atualiza branding com máscaras CNPJ/telefone, flags de remoção de mídia e invalidação de `['branding-publico']`; `ConfiguracoesNotificacoesPage` gerencia matriz de eventos/canais/papéis, reset e disparo teste (observando correção de `EC-FRONT-03`).
  - Confiança: 🟢

- [ ] **T-14 — Implementar Portais Públicos sem Autenticação JWT**
  - Origem no legado: `frontend/src/pages/MagicLinkPage.tsx:1-383`, `AceiteContratoPage.tsx:1-391`, `AceiteClientePage.tsx:1-475`, `ConfirmarNotificacaoPage.tsx:1-335`
  - Critério de pronto: Portais públicos de ciclo (aprovar/rejeitar/aceitar com excedente/avaliar 1–5★), aceite de contrato, aprovação de cliente e confirmação/recusa de CC funcionais sem token JWT.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Manter/executar asserções existentes e configurar test runner (`Vitest` + `Testing Library`)**
  - Origem no legado: `frontend/src/__tests__/NovoPedidoModal.test.ts:1-14`, `frontend/src/__tests__/verificador_script.test.ts:1-33`; adoção de `vitest` confirmada na spec alvo (`questions.md#pergunta-19.2`, 2026-12-16) 🟢
- [ ] **TT-02 — Testes unitários do cliente HTTP (`api/client.ts`: single-flight refresh JWT + redirecionamento `/login`, `normalizeArray`, `FormData` headers)**
  - Origem no legado: Sem suíte automatizada legada — testes unitários a criar em `vitest` (`questions.md#pergunta-19.2`) 🟡
- [ ] **TT-03 — Testes unitários de `mp3Encoder.ts`, `getUserRoleBadgeInfo` e validadores compartilhados de anexos (`14` extensões proibidas)**
  - Origem no legado: Sem cobertura legada — testes unitários a criar em `vitest` (`questions.md#pergunta-19.2`) 🟡
- [ ] **TT-04 — Testes de roteamento, guards (`ProtectedRoute`, `PublicOnlyRoute`, `isGerenteEmpresa`, guards `/admin/*`) e login Google/Credenciais**
  - Origem no legado: Sem testes de integração legados — testes a criar em `vitest` (`questions.md#pergunta-19.2`) 🟡
- [ ] **TT-05 — Testes de componentes críticos: `KanbanBoard` (drag > 4px), `NovoPedidoModal` (dirty check, 10 anexos) e `CicloCarousel` (excedente, threads)**
  - Origem no legado: Apenas `assertNovoPedidoModalContrato()` no legado — testes de componente a criar em `vitest` (`questions.md#pergunta-19.2`) 🟡
- [ ] **TT-06 — Testes de fluxos financeiros e periciais: `ExtratoContratoPage` (PDF checksum), `LogHashChainingPage` e `verificador_script.ts` alinhado ao backend**
  - Origem no legado: Parcial (`verificador_script.test.ts` valida assinatura de funções do script divergente) 🟡
- [ ] **TT-07 — Testes E2E (Playwright) dos Portais Públicos (`MagicLinkPage`, `AceiteContratoPage`, `AceiteClientePage`, `ConfirmarNotificacaoPage`)**
  - Origem no legado: Sem suíte E2E configurada no repositório (recomendação futura em `gaps.md`) 🟡

## Ordem Sugerida
1. **`T-01` (Setup/Bootstrap), `T-02` (Tipos) e `T-03` (Cliente Axios + `clientService`):** Base obrigatória importada por toda a SPA.
2. **`T-04` (Contextos e UI base) e `T-05` (Rotas + `AppLayout`/`Header`/`SidebarContratos`):** Estrutura de navegação, sessão e feedback visual.
3. **`T-06` (Login), `T-07` (Kanban + `NovoPedidoModal` + MP3) e `T-08` (Pedidos/Ciclos/`CicloCarousel`):** Fluxo operacional principal ponta a ponta.
4. **`T-09` (Clientes), `T-10` (Contratos/Extrato/Saldo) e `T-14` (Portais Públicos):** Fluxos comerciais, financeiros e externos por Magic Link.
5. **`T-11` (Auditoria/Docs), `T-12` (Schedule/Meet) e `T-13` (Branding/Notificações) + `TT-01`..`TT-07`:** Painéis administrativos, recursos auxiliares e cobertura de testes.

## Defeitos a Corrigir e Requisitos-Alvo Validados (🟢)
- **Defeito a corrigir — `SCRIPT_PYTHON_VERIFICADOR` (`EC-FRONT-01`, `questions.md#pergunta-11e`, 2026-12-16):** Alinhar `verificador_script.ts` com `backend/apps/core/canonical_json.py`. 🟢
- **Defeito a corrigir — Nginx (`EC-FRONT-02`, `questions.md#pergunta-11f`, 2026-12-16):** Resolver conflito de `location /admin/` e precedência regex sobre `/media/` em `frontend/nginx.conf`. 🟢
- **Defeito a corrigir — *Rules of Hooks* e guards `/admin/*` (`EC-FRONT-03`, `questions.md#pergunta-11d, 19.2`, 2026-12-16):** Corrigir hooks condicionais em `ConfiguracoesNotificacoesPage.tsx` e adicionar guard explícito contra usuários de cliente nas rotas `/admin/dashboard`, `/admin/pedidos/:id/analise` e `/admin/ciclos/:id/execucao`. 🟢
- **Sessão zumbi no refresh JWT (`EC-FRONT-04`, `questions.md#pergunta-19.2`, 2026-12-16):** Ao falhar o refresh JWT, limpar o `AuthContext` e redirecionar para `/login`. 🟢
- **Blacklist de extensões (`EC-FRONT-05`, `questions.md#pergunta-19.2`, 2026-12-16):** Sincronizar `EXTENSOES_PROIBIDAS` (adicionar `app`, `pif` totalizando 14) e extrair validador único compartilhado entre `NovoPedidoModal.tsx` e `CicloCarousel.tsx`. 🟢
- **`ThemeContext` e `vitest` + modularização (`EC-FRONT-06`, `EC-FRONT-08`, `questions.md#pergunta-19.2`, 2026-12-16):** Corrigir `ThemeContext` para acompanhar `prefers-color-scheme`, adotar `vitest` no `package.json` e modularizar os 5 componentes > 1.200 linhas. 🟢
