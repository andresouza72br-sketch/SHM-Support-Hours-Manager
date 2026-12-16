# Módulo `frontend` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Mapa de Rotas SPA (`frontend/src/App.tsx:53-98`)
Roteamento gerenciado pelo `BrowserRouter` (`react-router-dom` v7). Rotas protegidas utilizam `ProtectedRoute` (exige `user` em `AuthContext`, senão redireciona para `/login`); rotas exclusivas de login usam `PublicOnlyRoute` (redireciona usuário logado para `/dashboard`). 🟢

| Caminho | Componente / Redirect | Guard de Acesso | Observação |
|---------|-----------------------|-----------------|------------|
| `/` | `<Navigate to="/dashboard" replace />` | — | Entrada padrão (`App.tsx:54`) 🟢 |
| `/login` | `LoginPage` | `PublicOnlyRoute` | Login credenciais + Google OAuth2 (`App.tsx:55`) 🟢 |
| `/dashboard` | `DashboardPage` | `ProtectedRoute` | Kanban 6 colunas; aceita `?contrato`, `?novo=true`, `?novo_pedido=true` (`App.tsx:56`) 🟢 |
| `/pedidos/novo` | `NovoPedidoPage` → `/dashboard?novo=true` | `ProtectedRoute` | Redirect legado preservado (`App.tsx:57`, `NovoPedidoPage.tsx:8-10`) 🟢 |
| `/pedidos/:id` | `DetalhePedidoPage` | `ProtectedRoute` | Detalhes do pedido, storage Drive e `CicloCarousel` (`App.tsx:58`) 🟢 |
| `/contratos` | `ContratosPage` | `ProtectedRoute` | Lista/gestão de contratos (`App.tsx:59`) 🟢 |
| `/contratos/:id/extrato` | `ExtratoContratoPage` | `ProtectedRoute` | Extrato financeiro/horas, PDF oficial e timeline forense (`App.tsx:60`) 🟢 |
| `/clientes` | `ClientesPage` | `ProtectedRoute` | Lista de clientes / minha empresa (`App.tsx:61`) 🟢 |
| `/schedule` | `SchedulePage` | `ProtectedRoute` | Calendário mensal, Próximas vs. Histórico e Meet (`App.tsx:62`) 🟢 |
| `/perfil` | `PerfilPage` | `ProtectedRoute` | Dados do usuário e inscrição no Google Calendar (`App.tsx:63`) 🟢 |
| `/admin/schedule` | `<Navigate to="/schedule" replace />` | — | Alias de compatibilidade (`App.tsx:64`) 🟢 |
| `/admin/dashboard` | `AdminDashboardPage` | `ProtectedRoute` | Painel operacional da prestadora (`App.tsx:65`) 🟢 |
| `/admin/contratos` | `ContratosPage` | `ProtectedRoute` | Visão admin de contratos (`App.tsx:66`) 🟢 |
| `/admin/clientes` | `ClientesPage` | `ProtectedRoute` | Visão admin de clientes (`App.tsx:67`) 🟢 |
| `/admin/pedidos/:id/analise` | `AnalisePedidoPage` | `ProtectedRoute` | Decomposição em ciclos e orçamento (`App.tsx:75`) 🟢 |
| `/admin/ciclos/:id/execucao` | `ExecucaoCicloPage` | `ProtectedRoute` | Apontamento de tarefas e solicitação de aceite (`App.tsx:76`) 🟢 |
| `/admin/configuracoes/notificacoes` | `ConfiguracoesNotificacoesPage` | `ProtectedRoute` + `isGerenteEmpresa` | Matriz de canais/papéis (`App.tsx:68`, `ConfiguracoesNotificacoesPage.tsx:42-46`) 🟢 |
| `/admin/configuracoes/calendar` | `ConfiguracoesSistemaPage` | `ProtectedRoute` + `isGerenteEmpresa` | Diagnóstico Google Calendar (`App.tsx:69`, `ConfiguracoesSistemaPage.tsx:32-90`) 🟢 |
| `/admin/configuracoes/sistema` | `<Navigate to="/admin/configuracoes/calendar" replace />` | — | Alias legado (`App.tsx:70`) 🟢 |
| `/admin/configuracoes/branding` | `ConfiguracoesBrandingPage` | `ProtectedRoute` + `isGerenteEmpresa` | Singleton de branding (`App.tsx:71`, `ConfiguracoesBrandingPage.tsx:48-171`) 🟢 |
| `/admin/branding` | `<Navigate to="/admin/configuracoes/branding" replace />` | — | Alias (`App.tsx:72`) 🟢 |
| `/admin/auditoria/hash-chaining` | `LogHashChainingPage` | `ProtectedRoute` + `isGerenteEmpresa` | Painel de integridade e selos diários (`App.tsx:73`, `LogHashChainingPage.tsx:39-121`) 🟢 |
| `/admin/log-hash-chaining` | `<Navigate to="/admin/auditoria/hash-chaining" replace />` | — | Alias (`App.tsx:74`) 🟢 |
| `/documentacao/auditoria-forense` | `DocumentacaoAuditoriaPage` | `ProtectedRoute` | Documentação técnica + download do verificador (`App.tsx:85`) 🟢 |
| `/documentacao/auditoria` | `<Navigate to="/documentacao/auditoria-forense" replace />` | — | Alias (`App.tsx:86`) 🟢 |
| `/publico/auditoria-forense` | `DocumentacaoAuditoriaPage` (`isPublicView={true}`) | Pública | Visão pericial sem autenticação (`App.tsx:87`) 🟢 |
| `/documentacao/storage` | `DocumentacaoStoragePage` (`defaultAba="geral"`) | `ProtectedRoute` | Documentação Storage Híbrido (`App.tsx:90`) 🟢 |
| `/documentacao/drive` | `<Navigate to="/documentacao/storage" replace />` | — | Alias (`App.tsx:91`) 🟢 |
| `/admin/documentacao/storage` | `DocumentacaoStoragePage` (`defaultAba="admin"`) | `ProtectedRoute` | Abre diretamente na aba administrativa (`App.tsx:92`) 🟢 |
| `/admin/storage` | `<Navigate to="/admin/documentacao/storage" replace />` | — | Alias (`App.tsx:93`) 🟢 |
| `/aceite-contrato/:token`, `/publico/contrato/:token` | `AceiteContratoPage` | Pública | Formalização pública de aceite de contrato (`App.tsx:77-78`) 🟢 |
| `/aceite-cliente/:token`, `/publico/cliente/:token` | `AceiteClientePage` | Pública | Aprovação pública de cadastro do cliente (`App.tsx:79-80`) 🟢 |
| `/confirmar-notificacao/:token`, `/publico/notificacao/:token` | `ConfirmarNotificacaoPage` | Pública | Confirmação/recusa de destinatário CC (`App.tsx:81-82`) 🟢 |
| `/magic-link/:token`, `/publico/ciclo/:token` | `MagicLinkPage` | Pública | Aprovação, aceite (com excedente) e avaliação do ciclo (`App.tsx:95-96`) 🟢 |
| `*` | `<Navigate to="/dashboard" replace />` | — | Fallback de rota desconhecida (`App.tsx:97`) 🟢 |

### Símbolos, Contextos, Utilitários e Componentes Principais

| Símbolo | Assinatura / Tipo | Comportamento | Origem |
|---------|-------------------|---------------|--------|
| `queryClient` | `QueryClient` | `refetchOnWindowFocus: false`, `staleTime: 120000ms`, `retry: 1` | `main.tsx:8-16` 🟢 |
| `api` / `clientService` | `AxiosInstance` + 14 namespaces | Injeta Bearer JWT, normaliza listas, executa refresh single-flight em `401` | `api/client.ts:28-475` 🟢 |
| `AuthProvider` / `useAuth` | Contexto React | Hidrata `/auth/me/`, expõe `login`, `loginGoogle`, `logout`, `isEmpresa`, `isEmpresaGerente`, `isCliente`, `canApprove` | `contexts/AuthContext.tsx:19-82` 🟢 |
| `ThemeProvider` / `useTheme` | Contexto React | Controla `light`/`dark`, `localStorage["shm_theme"]`, classe `.dark` e `useTransition` | `contexts/ThemeContext.tsx:16-102` 🟢 |
| `ToastProvider` / `useToast` | Contexto React | Fila flutuante (`success`, `error`, `info`), `aria-live="polite"`, auto-dismiss `3000ms` | `contexts/ToastContext.tsx:22-113` 🟢 |
| `getUserRoleBadgeInfo` | `(user) -> UserRoleBadgeInfo` | Normaliza papel para `{ org: 'Empresa'\|'Cliente', roleType: 'Gerente'\|'Analista', fullLabel }` | `types/index.ts:28-76` 🟢 |
| `encodeAudioBufferToMp3` / `createMp3FileFromBlob` | `(blob, prefixo) -> Promise<File>` | Converte `Float32Array`→`Int16Array` e codifica MP3 `128 kbps` (1152 amostras) via LameJS com fallback | `utils/mp3Encoder.ts:6-108` 🟢 |
| `downloadScriptVerificador` | `() -> void` | Gera `Blob` de `SCRIPT_PYTHON_VERIFICADOR` e baixa `verificador_independente.py` | `utils/verificador_script.ts:8-203` 🟢 |
| `ErrorBoundary` | `React.Component` | Captura erros da árvore React e oferece reload seguro | `components/ui/ErrorBoundary.tsx:13-56` 🟢 |
| `ConfirmModal` | Modal genérico | Diálogo padronizado de confirmação com variantes e suporte a justificativa (`ADR-022`) | `components/ui/ConfirmModal.tsx:1-204` 🟢 |
| `GoogleLoginButton` | Componente Auth | Carrega GSI client e opera OAuth2 popup + One-Tap via `VITE_GOOGLE_CLIENT_ID` | `components/auth/GoogleLoginButton.tsx:16-225` 🟢 |
| `AppLayout` / `Header` / `SidebarContratos` | Layout shell | Branding dinâmico, badge `/status/`, filtro de contrato e polling de notificações (`10s`) | `components/layout/*.tsx` 🟢 |
| `KanbanBoard` | Board 6 colunas | Soma horas realizadas/estimadas e implementa drag-to-scroll com limiar `>4px` | `components/kanban/KanbanBoard.tsx:13-229` 🟢 |
| `NovoPedidoModal` / `GravadorAudio` | Modal + Gravador | Abertura sobreposta no Kanban, dirty check, até 10 anexos `<= 25 MB` e gravação MP3 até `600s` | `NovoPedidoModal.tsx:21-625`, `GravadorAudio.tsx:12-409` 🟢 |
| `CicloCarousel` | Componente de Ciclo | Carrossel de ciclos, threads em árvore (`4s`), até 3 anexos/comentário, `justificativa_excedente` e `AvaliacaoModal` | `components/ciclos/CicloCarousel.tsx:1-1772` 🟢 |
| `ModalAgendamento` | Modal de Schedule | 5 presets dinâmicos (`PRESETS_REUNIAO`), duração padrão `45 min`, participantes por aba | `components/schedule/ModalAgendamento.tsx:70-1589` 🟢 |
| `TimelineAuditoriaContrato` | Timeline Forense | Lista trilha RFC 8785 por contrato e executa verificação matemática inline | `components/contratos/TimelineAuditoriaContrato.tsx:1-637` 🟢 |

### Polling Declarativo (`refetchInterval` no TanStack Query)

| QueryKey | Intervalo | Origem | Propósito |
|----------|-----------|--------|-----------|
| `['comentarios', ...]` | `4000ms` | `CicloCarousel.tsx:906` | Atualização contínua da thread de comunicação do ciclo 🟢 |
| `['kanban', contratoSelecionado]` | `5000ms` | `DashboardPage.tsx:56` | Atualização quase em tempo real das 6 colunas do Kanban 🟢 |
| `['contratos']` / `['admin_pedidos']` | `5000ms` | `AdminDashboardPage.tsx:300, 314` | Atualização do painel gerencial da prestadora 🟢 |
| `['pedido', id]` | `5000ms` | `DetalhePedidoPage.tsx:169` | Atualização do pedido e ciclos no detalhe 🟢 |
| `['extrato', id]` | `6000ms` | `ExtratoContratoPage.tsx:62` | Atualização de horas, saldo e trilha do extrato 🟢 |
| `['notificacoes']` | `10000ms` | `Header.tsx:178` | Contador de notificações in-app no cabeçalho global 🟢 |
| `['storage_status', id]` | `10000ms` | `DetalhePedidoPage.tsx:176` | Status de espelhamento assíncrono no Google Drive 🟢 |
| `['schedule_agendamentos', ...]` | `30000ms` | `SchedulePage.tsx:120` | Atualização da agenda mensal e lista de reuniões 🟢 |

## Fluxo Principal

### Fluxo 1 — Bootstrap, Autenticação e Renovação JWT Single-Flight
1. `main.tsx:18-25` renderiza `<ErrorBoundary>` → `<QueryClientProvider>` → `<App />`. `App.tsx:48-52` inicializa `ThemeProvider`, `BrowserRouter`, `ToastProvider` e `AuthProvider`. 🟢
2. No mount, `AuthProvider` (`AuthContext.tsx:23-37`) verifica `localStorage["shm_access_token"]` e chama `clientService.auth.me()` para hidratar `user` e derivar `isEmpresa`, `isEmpresaGerente`, `isCliente` e `canApprove`. 🟢
3. Na `LoginPage` (`LoginPage.tsx:16-45`), o usuário autentica por credenciais (`POST /api/v1/auth/token/`) ou via `GoogleLoginButton` (`POST /api/v1/auth/google/` com `access_token` popup ou `credential` One-Tap). Perfis `EMPRESA_ADMIN`, `EMPRESA_TECNICO` e `is_staff` são redirecionados para `/admin/dashboard`; demais usuários para `/dashboard`. 🟢
4. Durante a navegação, quando múltiplas requisições falham com HTTP `401` (e não são `/auth/token/`), `api.interceptors.response` (`api/client.ts:55-106`) cria uma única `refreshTokenPromise` chamando `POST /api/v1/auth/token/refresh/`, persiste os novos tokens em `localStorage` e reexecuta todas as chamadas pendentes. 🟢

### Fluxo 2 — Dashboard Kanban, Novo Pedido em Modal e Gravador MP3
1. `DashboardPage.tsx:15-57` lê `?contrato` e `?novo=true`/`?novo_pedido=true` da URL; se houver flag de novo pedido, abre `NovoPedidoModal` e limpa os parâmetros com `replace: true`. 🟢
2. `KanbanBoard.tsx:31-73` exibe 6 colunas de status com totalizadores de horas e intercepta eventos de mouse para permitir scroll horizontal quando o deslocamento ultrapassa `4px` (`hasMovedRef`), preservando o clique normal para navegar a `/pedidos/:id`. 🟢
3. Dentro de `NovoPedidoModal.tsx:144-625`, o usuário seleciona contrato, prioridade, assunto, descrição e pode anexar até `10` arquivos (`<= 25 MB` cada) ou gravar áudio pelo `GravadorAudio`. 🟢
4. `GravadorAudio.tsx:99-160` captura microfone via `getUserMedia`, anima medidor de volume via `AnalyserNode` (`fftSize=64`), coleta chunks a cada `100ms` (limite `600s`) e converte o áudio via `mp3Encoder.ts` (`1152` amostras, `128 kbps`, nome `gravacao_pedido_YYYY-MM-DD_HH-mm-ss.mp3`). O envio multipart invalida `['kanban']` e `['contratos']`. 🟢

### Fluxo 3 — Análise, Execução de Ciclos, Comentários e Portais Públicos
1. Técnicos/admins utilizam `AnalisePedidoPage.tsx` para decompor um pedido em ciclos, vincular/desvincular anexos do pedido (`referenciarAnexo`/`desvincularAnexo`) e apresentar orçamento (`apresentarOrcamento`). 🟢
2. Em `ExecucaoCicloPage.tsx`, a equipe gerencia tarefas (`tarefas.create`/`update`/`delete`) e solicita aceite (`solicitarAceite`). 🟢
3. Em `DetalhePedidoPage.tsx` e `CicloCarousel.tsx`, empresa e cliente navegam pelos ciclos, trocam mensagens em árvore (`comunicacao.create` com até 3 anexos de `25 MB`, `reagir`, `converterEmTarefa`), acompanham status do Google Drive (`statusStorage`/`sincronizarStorage`) e formalizam aceite (incluindo `justificativa_excedente` quando aplicável) e avaliação `1–5★`. 🟢
4. Quando o cliente gerente atua por e-mail sem login, as páginas `MagicLinkPage`, `AceiteContratoPage`, `AceiteClientePage` e `ConfirmarNotificacaoPage` consomem os endpoints públicos por token de rota. 🟢

### Fluxo 4 — Clientes (ViaCEP), Contratos, Extrato Oficial PDF e Auditoria Forense
1. `ClientesPage.tsx` e `NovoClienteModal.tsx` gerenciam clientes PF/PJ, realizando consulta externa em `https://viacep.com.br/ws/{cep}/json/` (`NovoClienteModal.tsx:200`), além de CRUD de usuários (`ClienteUsuariosModal`) e exclusão auditada (`RemoverClienteModal`). 🟢
2. `ContratosPage.tsx` e `ExtratoContratoPage.tsx` centralizam criação/aditivo/renovação (`NovoContratoModal`), documentos com cálculo/verificação SHA-256 (`DocumentosContratoModal`), migração/compensação de saldo (`MigracaoSaldoModal`), destinatários CC (`GerenteClienteEmailsModal`) e disparo de extrato (`EnviarExtratoModal`). 🟢
3. `downloadExtratoPdf()` (`api/client.ts:201-213`, `ExtratoContratoPage.tsx:96-123`) baixa o PDF via `Blob`, extrai o nome do header `Content-Disposition` e exibe o prefixo de `16` caracteres de `X-SHA256-Checksum`. 🟢
4. `LogHashChainingPage.tsx` e `TimelineAuditoriaContrato.tsx` exibem trilhas forenses, verificam integridade inline e permitem disparar `auditoria.executarAuditoriaDiaria()`; `DocumentacaoAuditoriaPage.tsx` disponibiliza download de `verificador_independente.py`. 🟢

### Fluxo 5 — Schedule/Google Meet, Branding e Notificações
1. `SchedulePage.tsx` alterna calendário mensal e listas Próximas vs. Histórico; `ModalAgendamento.tsx` aplica 5 presets dinâmicos com duração padrão de `45` minutos e seleção de participantes em abas (`cliente`, `empresa`, `contrato`, `outros`). 🟢
2. `ConfiguracoesSistemaPage.tsx` exibe diagnóstico da Service Account, edita `calendar_id` e testa conexão Google API abrindo opcionalmente `ManualGoogleCalendarModal`. 🟢
3. `ConfiguracoesBrandingPage.tsx` aplica máscaras CNPJ/telefone, atualiza `ConfiguracaoBranding` via multipart (com flags `remover_logotipo`/`remover_assinatura`) e invalida `['branding-publico']`; `ConfiguracoesNotificacoesPage.tsx` gerencia matriz de eventos/canais/papéis e dispara testes. 🟢

## Fluxos Alternativos
- **Fallback do codificador MP3 (`mp3Encoder.ts:90-97`):** Se `AudioContext.decodeAudioData` ou `LameJS` falharem, `createMp3FileFromBlob` encapsula o `Blob` original (WebM/Ogg/MP4) em `File` com MIME `audio/mp3` e emite `console.warn`. 🟢
- **Ausência de `VITE_GOOGLE_CLIENT_ID` (`GoogleLoginButton.tsx:20-23, 129-131`):** O script GSI não é carregado e o clique no botão aciona `onError('VITE_GOOGLE_CLIENT_ID não configurado no arquivo .env.')`. 🟢
- **Refresh token ausente ou inválido (`api/client.ts:66-88`):** O interceptor remove `shm_access_token` e `shm_refresh_token` do `localStorage` e rejeita a promise sem tentar renovação infinita. 🟢
- **Redirecionamento de rotas legadas (`App.tsx:64, 70, 72, 74, 86, 91, 93` e `NovoPedidoPage.tsx:8-10`):** URLs antigas redirecionam via `<Navigate replace />` para as rotas canônicas (`/pedidos/novo` → `/dashboard?novo=true`, `/admin/branding` → `/admin/configuracoes/branding`, etc.). 🟢
- **Erro não tratado em renderização React (`ErrorBoundary.tsx:13-56`):** Exibe tela de recuperação amigável permitindo recarregar a página sem tela branca. 🟢

## Dependências

### Módulos Backend Consumidos (`/api/v1/`)
- Consome todos os 11 apps Django do backend (`accounts`, `clientes`, `contratos`, `pedidos`, `ciclos`, `tarefas`, `saldo`, `comunicacao`, `notificacoes`, `schedule`, `core`) além de `/api/v1/status/` (`config/urls.py`). 🟢

### Integrações Externas Diretas do Browser
- **Google Identity Services (`https://accounts.google.com/gsi/client`):** Carregado dinamicamente por `GoogleLoginButton.tsx:104-117` para OAuth2 popup e One-Tap. 🟢
- **ViaCEP (`https://viacep.com.br/ws/{cep}/json/`):** Consultado por `NovoClienteModal.tsx:200` para busca de logradouro/bairro/cidade/UF por CEP. 🟢

### Dependências NPM Principais (`frontend/package.json:11-31`)
- **Runtime:** `react` (`^19.0.0`), `react-dom` (`^19.0.0`), `react-router-dom` (`^7.2.0`), `@tanstack/react-query` (`^5.66.0`), `axios` (`^1.7.9`), `lucide-react` (`^0.475.0`), `@breezystack/lamejs` (`^1.2.7`), `clsx` (`^2.1.1`), `tailwind-merge` (`^3.0.1`). 🟢
- **Build/Tooling:** `vite` (`^6.1.0`), `@vitejs/plugin-react` (`^4.3.4`), `typescript` (`^5.7.3`), `tailwindcss` (`^3.4.17`), `postcss` (`^8.5.2`), `autoprefixer` (`^10.4.20`). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Abertura de novo pedido em modal sobreposto ao Kanban (`NovoPedidoModal`) com confirmação de descarte e trava de scroll (`ADR-022`) | `DashboardPage.tsx:22-30, 84-88`, `NovoPedidoModal.tsx:183-233`, `NovoPedidoPage.tsx:8-10` | 🟢 |
| Padronização de confirmações via `ConfirmModal` substituindo `window.confirm` (`ADR-022`) | `components/ui/ConfirmModal.tsx:1-204`, `ConfiguracoesNotificacoesPage.tsx:13` | 🟢 |
| Renovação JWT *single-flight* via `refreshTokenPromise` compartilhada no módulo Axios | `frontend/src/api/client.ts:53-106` | 🟢 |
| Transcodificação client-side para MP3 (`128 kbps`) com `@breezystack/lamejs` antes do upload | `components/pedidos/GravadorAudio.tsx`, `utils/mp3Encoder.ts:19-108` | 🟢 |
| Atualização quase em tempo real por polling declarativo (`refetchInterval` no TanStack Query) em vez de WebSockets | `CicloCarousel.tsx:906`, `DashboardPage.tsx:56`, `ExtratoContratoPage.tsx:62`, `Header.tsx:178`, `SchedulePage.tsx:120` | 🟢 |
| Dark mode baseado em classe CSS (`.dark` em `<html>`) com `useTransition` e persistência em `localStorage` | `tailwind.config.js`, `contexts/ThemeContext.tsx:31-80` | 🟢 |
| Formalização de design tokens e diretrizes visuais em `DESIGN.md` e `PRODUCT.md` (`ADR-022`) | `DESIGN.md`, `PRODUCT.md`, `_reversa_sdd/adrs/022-*.md` | 🟢 |

## Estado Interno
- **Persistência no `localStorage`:**
  - `shm_access_token`: JWT Access Token (`AuthContext.tsx:24,41,50,58`, `api/client.ts:43,68,78,85`). 🟢
  - `shm_refresh_token`: JWT Refresh Token (`AuthContext.tsx:42,51,59`, `api/client.ts:66,69,80,86`). 🟢
  - `shm_theme`: `'light' | 'dark'` (`ThemeContext.tsx:14,18,46`). 🟢
- **Estado de módulo Singleton:** `refreshTokenPromise: Promise<string> | null` em `api/client.ts:53` para deduplicar refresh de token concorrente. 🟢
- **Cache TanStack Query (`QueryClient`):** `staleTime: 2min` global; exceções explícitas `['branding-publico']` (`staleTime: 5min` em `Header.tsx:38`) e `['system-status']` (`staleTime: 10min` em `Header.tsx:162`); além das chaves invalidadas por mutações (`['kanban']`, `['contratos']`, `['extrato', id]`, `['notificacoes']`, `['schedule_proxima']`, `['schedule_agendamentos']`, `['branding-publico']`, `['configuracoes-notificacoes']`). 🟢
- **Recursos efêmeros de browser:** Object URLs (`URL.createObjectURL`/`revokeObjectURL` em `NovoPedidoModal`, `ExtratoContratoPage`, `api/client.ts`, `verificador_script.ts`), `MediaStream`/`AudioContext`/`MediaRecorder` em `GravadorAudio`, e pilha de toasts com timers `3000ms` em `ToastContext`. 🟢
