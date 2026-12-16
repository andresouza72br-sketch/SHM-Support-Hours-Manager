# Módulo `frontend` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `frontend` (`frontend/`) implementa a Single Page Application (**SPA**) `shm-frontend` (`v2.6.0`, `frontend/package.json:1-33`) do **SHM — Support Hours Manager**, construída em **React 19**, **TypeScript 5.7**, **Vite 6.1**, **React Router DOM 7.2**, **TanStack Query 5.66**, **Axios 1.7**, **Tailwind CSS 3.4** (`darkMode: 'class'`), **Lucide React** e **`@breezystack/lamejs`** (`ADR-022`, `PRODUCT.md`, `DESIGN.md`). 🟢  
A SPA consome os 11 apps Django de `/api/v1/` por meio de uma camada centralizada (`clientService` em `frontend/src/api/client.ts:108-475`) com renovação automática *single-flight* de tokens JWT, organiza 22 páginas divididas entre rotas protegidas operacionais, rotas administrativas (`/admin/*`) e portais públicos sem JWT (Magic Links de ciclo, aceite de contrato, aprovação de cliente, confirmação de destinatário CC e documentação forense), suporta alternância de tema Light/Dark persistida, gravação e codificação MP3 client-side no navegador, autopreenchimento de endereço via ViaCEP, download verificado de extratos PDF (`X-SHA256-Checksum`) e auditoria visual de Hash Chaining RFC 8785. 🟢

## Responsabilidades
- **Bootstrap, resiliência e árvore de contextos globais** (`frontend/src/main.tsx:1-26`, `frontend/src/App.tsx:47-103`, `ErrorBoundary.tsx:13-56`, `ThemeContext.tsx:16-102`, `ToastContext.tsx:22-113`, `AuthContext.tsx:19-82`): inicializar `QueryClient` (`staleTime: 2min`, `retry: 1`, `refetchOnWindowFocus: false`), capturar exceções de renderização via `ErrorBoundary`, gerenciar tema Light/Dark (`shm_theme`), fila de notificações Toast (`3000ms` com barra regressiva) e sessão JWT com flags RBAC (`isEmpresa`, `isEmpresaGerente`, `isCliente`, `canApprove`). 🟢
- **Roteamento protegido, administrativo e público** (`frontend/src/App.tsx:33-98`): aplicar `ProtectedRoute` e `PublicOnlyRoute`, prover redirecionamentos de compatibilidade de URLs legadas e restringir telas gerenciais (`/admin/configuracoes/notificacoes`, `/admin/configuracoes/calendar`, `/admin/configuracoes/branding`, `/admin/auditoria/hash-chaining`) ao perfil `isGerenteEmpresa`. 🟢
- **Cliente HTTP unificado e renovação JWT single-flight** (`frontend/src/api/client.ts:28-475`): injetar `Bearer <shm_access_token>`, remover `Content-Type` em payloads `FormData`, normalizar listas paginadas/puras (`normalizeArray`), compartilhar `refreshTokenPromise` sob respostas HTTP `401` concorrentes e agrupar 14 namespaces de API (`auth`, `contratos`, `clientes` + `clientes.usuarios`, `pedidos`, `ciclos`, `tarefas`, `comunicacao`, `notificacoes`, `configuracoesNotificacoes`, `saldo`, `auditoria`, `schedule`, `branding`, `system`). 🟢
- **Autenticação tradicional e Google OAuth2 Dual-Mode** (`LoginPage.tsx:8-142`, `GoogleLoginButton.tsx:16-225`): autenticar por usuário/senha ou Google Identity Services (popup `oauth2.initTokenClient` e One-Tap `accounts.id`) e direcionar `EMPRESA_*`/`is_staff` para `/admin/dashboard` e usuários de cliente para `/dashboard`. 🟢
- **Shell global, branding dinâmico e central de notificações** (`AppLayout.tsx:1-65`, `Header.tsx:1-715`, `SidebarContratos.tsx:1-364`): exibir identidade visual dinâmica (`branding.getPublico`), selo de versão/release (`system.status`), filtro lateral/query de contrato (`?contrato=<id>`) e polling de notificações a cada `10000ms`. 🟢
- **Painel Kanban, modal sobreposto de novo pedido e gravador MP3** (`DashboardPage.tsx:12-112`, `KanbanBoard.tsx:13-229`, `NovoPedidoModal.tsx:21-625`, `NovoPedidoPage.tsx:8-10`, `GravadorAudio.tsx:12-409`, `utils/mp3Encoder.ts:6-108`): renderizar 6 colunas com drag-to-scroll horizontal (limiar `>4px`) e polling `5000ms`, abrir `NovoPedidoModal` sobreposto (`ADR-022`), validar até 10 anexos (`<= 25 MB`) e gravar/transcodificar áudio para `.mp3` no cliente. 🟢
- **Operação completa de pedidos, ciclos, tarefas e comentários** (`DetalhePedidoPage.tsx:1-563`, `AnalisePedidoPage.tsx:1-784`, `ExecucaoCicloPage.tsx:1-350`, `CicloCarousel.tsx:1-1772`): conduzir decomposição em ciclos, vínculo de anexos, apresentação de orçamento, apontamento de tarefas, threads de comentários em árvore (polling `4000ms`, até 3 anexos de `25 MB`, reações, conversão em tarefa), aceite com `justificativa_excedente`, avaliação 1–5★ (`StarRating`/`AvaliacaoModal`) e monitoramento de sync Drive (`10000ms`). 🟢
- **Gestão de clientes, contratos, saldo e Extrato Oficial PDF** (`ClientesPage.tsx`, `NovoClienteModal.tsx`, `ClienteUsuariosModal.tsx`, `RemoverClienteModal.tsx`, `ContratosPage.tsx`, `NovoContratoModal.tsx`, `DocumentosContratoModal.tsx`, `RemoverDocumentoContratoModal.tsx`, `CancelarContratoModal.tsx`, `EnviarExtratoModal.tsx`, `GerenteClienteEmailsModal.tsx`, `MigracaoSaldoModal.tsx`, `ExtratoContratoPage.tsx`): operar cadastro PF/PJ com consulta ViaCEP, CRUD de usuários do cliente, upload/verificação SHA-256 de documentos, migração de saldo, download de Extrato PDF verificando `X-SHA256-Checksum` e envio por e-mail. 🟢
- **Auditoria forense, documentações interativas e verificador pericial** (`LogHashChainingPage.tsx`, `TimelineAuditoriaContrato.tsx`, `DocumentacaoAuditoriaPage.tsx`, `DocumentacaoStoragePage.tsx`, componentes `documentacao/*` e `documentacao-storage/*`, `utils/verificador_script.ts`): exibir painel de integridade e selos diários RFC 8785, disparar auditoria diária manual, renderizar documentação técnica com TOC sincronizado e exportar `verificador_independente.py`. 🟢
- **Agendamentos Google Meet, configurações administrativas e portais públicos** (`SchedulePage.tsx`, `ModalAgendamento.tsx`, `ProximaReuniaoWidget.tsx`, `ManualGoogleCalendarModal.tsx`, `PerfilPage.tsx`, `ConfiguracoesSistemaPage.tsx`, `ConfiguracoesBrandingPage.tsx`, `ConfiguracoesNotificacoesPage.tsx`, `MagicLinkPage.tsx`, `AceiteContratoPage.tsx`, `AceiteClientePage.tsx`, `ConfirmarNotificacaoPage.tsx`): operar agenda mensal/Meet (polling `30000ms`), diagnóstico Google Calendar, personalização de branding (`ConfiguracaoBranding`), matriz de notificações e fluxos públicos por token sem login JWT. 🟢

## Regras de Negócio
- **RN-FRONT-01 — Árvore de Provedores, Persistência Local e Hidratação de Sessão:** `main.tsx:8-25` envolve a aplicação em `ErrorBoundary` e `QueryClientProvider` (`staleTime: 120000ms`, `retry: 1`, `refetchOnWindowFocus: false`). `App.tsx:48-52` encadeia `ThemeProvider → BrowserRouter → ToastProvider → AuthProvider`. No mount, `AuthProvider` (`AuthContext.tsx:23-37`) lê `localStorage["shm_access_token"]` e consulta `GET /api/v1/auth/me/`; em falha, limpa `shm_access_token` e `shm_refresh_token`. `ThemeContext.tsx:14-43` persiste `shm_theme` (`light` | `dark`) aplicando a classe `.dark` e `style.colorScheme` em `document.documentElement`. 🟢
- **RN-FRONT-02 — Renovação JWT Single-Flight e Uploads Multipart:** O interceptor de requisição (`api/client.ts:42-51`) anexa `Authorization: Bearer <shm_access_token>` e remove `Content-Type` quando `config.data instanceof FormData`. Sob resposta `401` (quando `!originalRequest._retry` e URL não contém `/auth/token/`), o interceptor de resposta (`api/client.ts:55-106`) reutiliza uma única promise compartilhada `refreshTokenPromise` para chamar `POST /api/v1/auth/token/refresh/`, grava o novo `access` (e `refresh` se rotacionado) e reenvia todas as requisições enfileiradas; na ausência de refresh token ou falha, remove ambos os tokens do `localStorage`. 🟢
- **RN-FRONT-03 — Guards de Rota, Redirecionamento Pós-Login e Restrição Gerencial:** `ProtectedRoute` (`App.tsx:33-38`) redireciona usuários não autenticados para `/login`; `PublicOnlyRoute` (`App.tsx:40-45`) redireciona usuários logados para `/dashboard`; rota `*` redireciona para `/dashboard`. Em `LoginPage.tsx:22-23, 39-40`, usuários com `role === 'EMPRESA_ADMIN'`, `'EMPRESA_TECNICO'` ou `is_staff` são levados para `/admin/dashboard`, e os demais para `/dashboard`. Páginas gerenciais (`ConfiguracoesBrandingPage`, `ConfiguracoesSistemaPage`, `ConfiguracoesNotificacoesPage`, `LogHashChainingPage`) verificam `isGerenteEmpresa` (`isEmpresaGerente || user?.role === 'EMPRESA_ADMIN' || user?.is_superuser`) e redirecionam para `/dashboard`. 🟢
- **RN-FRONT-04 — Autenticação Google OAuth2 Dual-Mode:** `GoogleLoginButton.tsx:20-130` exige `import.meta.env.VITE_GOOGLE_CLIENT_ID`, carrega `https://accounts.google.com/gsi/client` (`#google-gsi-script`) e inicializa simultaneamente o popup OAuth2 (`oauth2.initTokenClient` com escopo `'openid email profile'`) e o Google One-Tap (`accounts.id.initialize` + `prompt()`), enviando o `access_token` ou ID `credential` ao mesmo método `loginGoogle()` (`POST /api/v1/auth/google/`). 🟢
- **RN-FRONT-05 — Kanban 6 Colunas, Drag-to-Scroll e Sincronização de Query Params:** `KanbanBoard.tsx:13-73` fixa 6 colunas (`aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`) e implementa arraste horizontal por mouse que marca `hasMovedRef.current = true` apenas quando `Math.abs(walk) > 4` para evitar navegação acidental ao clicar em cards. `DashboardPage.tsx:15-57` sincroniza `?contrato=<id>`, detecta `?novo=true` ou `?novo_pedido=true` para abrir `NovoPedidoModal` removendo a query com `replace: true`, e executa polling `pedidos.kanban` a cada `5000ms`. `/pedidos/novo` redireciona para `/dashboard?novo=true` (`NovoPedidoPage.tsx:8-10`). 🟢
- **RN-FRONT-06 — Abertura de Novo Pedido em Modal Sobreposto (`ADR-022`):** `NovoPedidoModal.tsx:21-33, 183-280` trava o scroll do `document.body` enquanto aberto, intercepta fechamento/tecla `Escape` exibindo confirmação de descarte quando `hasDirtyFields` é verdadeiro, aceita até `MAX_ARQUIVOS_PEDIDO = 10` anexos com limite `MAX_TAMANHO_BYTES = 25 MB` cada, aplica `EXTENSOES_PERMITIDAS` (25 extensões) e `EXTENSOES_PROIBIDAS` (12 extensões), gera prévia `<audio>` via `URL.createObjectURL` e invalida `['kanban']` e `['contratos']` após criação. 🟢
- **RN-FRONT-07 — Gravação de Áudio no Navegador e Codificação MP3:** `GravadorAudio.tsx:16-160` captura microfone via `getUserMedia` (`echoCancellation`, `noiseSuppression`, `autoGainControl`), mede volume em tempo real (`AudioContext` + `AnalyserNode`, `fftSize=64`, `requestAnimationFrame`), grava chunks a cada `100ms` até `maxDuracaoSegundos = 600` (10 minutos) selecionando codec por prioridade (`audio/webm;codecs=opus` → `audio/webm` → `audio/ogg;codecs=opus` → `audio/mp4`) e aciona `createMp3FileFromBlob()` (`mp3Encoder.ts:19-108`), que decodifica o áudio e codifica frames de `1152` amostras em `128 kbps` via `Mp3Encoder` (`@breezystack/lamejs`), com fallback para encapsular o Blob original como `audio/mp3` se a decodificação falhar. 🟢
- **RN-FRONT-08 — Ciclo de Vida em Carrossel, Comentários em Árvore e Aceite com Excedente:** `CicloCarousel.tsx:36-62, 906, 1548-1562` realiza polling de comentários a cada `4000ms`, permite até `MAX_ARQUIVOS_COMENTARIO = 3` anexos por comentário (`<= 25 MB`, mesmas 25 extensões permitidas / 12 proibidas), suporta respostas em árvore (`parent`), reações (`reagir`), conversão de comentário em tarefa (`converterEmTarefa`), aprovação/rejeição de orçamento, aceite com campo obrigatório/opcional de `justificativa_excedente` quando há horas excedentes, avaliação `1–5★` (`StarRating`/`AvaliacaoModal`) e reenvio de Magic Link. 🟢
- **RN-FRONT-09 — Extrato Oficial PDF, Checksum SHA-256, Documentos e Saldo:** `ExtratoContratoPage.tsx:58-123` consulta `contratos.extrato` a cada `6000ms`, baixa o PDF oficial (`downloadExtratoPdf` com `responseType: 'blob'`), extrai nome do arquivo de `Content-Disposition` e exibe no Toast os 16 primeiros caracteres de `X-SHA256-Checksum` (`api/client.ts:201-213`). A tela e seus modais oferecem upload/download/remoção auditada/verificação SHA-256 de documentos (`DocumentosContratoModal`), gestão de destinatários CC (`GerenteClienteEmailsModal`), envio de extrato por e-mail (`EnviarExtratoModal`), migração/compensação de saldo (`MigracaoSaldoModal`) e trilha forense (`TimelineAuditoriaContrato`). 🟢
- **RN-FRONT-10 — Autopreenchimento de Endereço via ViaCEP:** `NovoClienteModal.tsx:200` consulta diretamente do navegador a API pública `https://viacep.com.br/ws/${limpo}/json/` ao preencher um CEP válido de 8 dígitos para popular logradouro, bairro, cidade e UF no cadastro PF/PJ. 🟢
- **RN-FRONT-11 — Painel Hash Chaining, Documentação Pericial e Script Independente:** `LogHashChainingPage.tsx:36-587` (restrita a `isGerenteEmpresa`) exibe o status global de integridade (`auditoria.painelIntegridade`), filtra selos diários (`todas`, `contratos`, `clientes`, `global`) por tipo e texto e permite acionar auditoria manual (`executarAuditoriaDiaria`). `DocumentacaoAuditoriaPage.tsx` e `DocumentacaoStoragePage.tsx` sincronizam TOC lateral com scroll da janela e disponibilizam download de `verificador_independente.py` (`verificador_script.ts:8-203`), cujo algoritmo deve ser alinhado a `backend/apps/core/canonical_json.py` (*defeito a corrigir — `EC-FRONT-01`, `questions.md#pergunta-11e`*). 🟢
- **RN-FRONT-12 — Agendamentos, Presets de Reunião e Google Calendar:** `SchedulePage.tsx:120, 259-310` faz polling a cada `30000ms` e alterna entre calendário mensal e abas Próximas vs. Histórico. `ModalAgendamento.tsx:70-180` disponibiliza 5 presets (`alinhamento`, `orcamento`, `homologacao`, `suporte_emergencial`, `avulso`) que geram título e pauta dinâmica preservando edições manuais, com duração padrão de `45` minutos. `ConfiguracoesSistemaPage.tsx` permite atualizar `calendar_id`, testar conexão Google API (`testarConexaoGoogle`) e consultar `ManualGoogleCalendarModal`. 🟢
- **RN-FRONT-13 — Branding Dinâmico e Governança de Notificações:** `Header.tsx:35-39` consome `branding.getPublico()` (`staleTime: 5min`) para renderizar logotipo, `nome_fantasia`, `slogan` e `telefone_suporte`. `ConfiguracoesBrandingPage.tsx:25-147` aplica máscaras `formatCNPJ`/`formatPhone`, envia `FormData` com flags `remover_logotipo`/`remover_assinatura` para `branding.updateAdmin()` e invalida `['branding-publico']`. `ConfiguracoesNotificacoesPage.tsx` gerencia matriz de eventos/canais/papéis, e-mails adicionais, reset de padrões e disparo de teste. 🟢
- **RN-FRONT-14 — Portais Públicos sem JWT e Hardening Validado (`EC-FRONT-01` a `EC-FRONT-09`):** As rotas públicas (`/magic-link/:token`, `/aceite-contrato/:token`, `/aceite-cliente/:token`, `/confirmar-notificacao/:token`, `/publico/auditoria-forense`) operam fora de `ProtectedRoute` sem JWT (`App.tsx:77-96`). **Spec alvo validada (`questions.md#pergunta-11d/e/f, 19.2`, 2026-12-16):** corrigir *Rules of Hooks* em `ConfiguracoesNotificacoesPage.tsx`, alinhar `SCRIPT_PYTHON_VERIFICADOR` a `canonical_json.py` e corrigir conflito `/admin/` + `/media/` no Nginx; adicionar guard explícito nas rotas `/admin/dashboard`, `/admin/pedidos/:id/analise` e `/admin/ciclos/:id/execucao`; limpar `AuthContext` e redirecionar para `/login` em falha do refresh JWT; sincronizar `EXTENSOES_PROIBIDAS` (`app`, `pif`); corrigir `ThemeContext` para acompanhar `prefers-color-scheme`; e adotar `vitest` + modularização dos 5 componentes > 1.200 linhas. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-FRONT-01 | Prover shell React 19 + TypeScript + Tailwind (`darkMode: 'class'`) com `ErrorBoundary`, `QueryClientProvider`, `ThemeProvider`, `ToastProvider` e `AuthProvider` | Must | Aplicação monta `#root`, persiste `shm_theme`, exibe toasts de `3000ms` e hidrata usuário autenticado no mount (`main.tsx:8-25`, `App.tsx:47-103`) 🟢 |
| RF-FRONT-02 | Implementar cliente Axios `api` com `baseURL: '/api/v1'`, injeção de JWT, remoção de `Content-Type` em `FormData`, renovação single-flight em `401` e 14 namespaces em `clientService` | Must | Múltiplas respostas `401` simultâneas disparam apenas 1 chamada a `/auth/token/refresh/` e repetem as requisições pendentes (`api/client.ts:28-106`) 🟢 |
| RF-FRONT-03 | Controlar acesso por rotas (`ProtectedRoute`, `PublicOnlyRoute`, `isGerenteEmpresa`) cobrindo rotas operacionais, `/admin/*` e portais públicos | Must | Anônimo em rota protegida vai para `/login`; autenticado em `/login` vai para `/dashboard`; não-gerente em `/admin/configuracoes/*` ou `/admin/auditoria/*` vai para `/dashboard` (`App.tsx:33-98`) 🟢 |
| RF-FRONT-04 | Autenticar usuários via credenciais (`/auth/token/`) e Google OAuth2 Dual-Mode (popup + One-Tap → `/auth/google/`), redirecionando por perfil | Must | `EMPRESA_ADMIN`, `EMPRESA_TECNICO` e `is_staff` navegam para `/admin/dashboard`; usuários de cliente navegam para `/dashboard` (`LoginPage.tsx:16-45`, `GoogleLoginButton.tsx:16-225`) 🟢 |
| RF-FRONT-05 | Exibir `Header` com branding dinâmico (`/branding/`), badge de release (`/status/`), filtro de contrato sincronizado na URL e polling de notificações (`10000ms`) | Must | Logotipo/nome seguem `branding-publico`, notificações não lidas atualizam automaticamente e permitem marcar uma/todas como lidas (`Header.tsx:35-190`) 🟢 |
| RF-FRONT-06 | Renderizar `KanbanBoard` de 6 colunas com drag-to-scroll horizontal (limiar `>4px`), polling `5000ms` e filtro `?contrato=<id>` | Must | Arraste `>4px` desloca horizontalmente sem abrir o card; clique normal navega para `/pedidos/:id` (`DashboardPage.tsx:53-57`, `KanbanBoard.tsx:13-73`) 🟢 |
| RF-FRONT-07 | Criar pedidos via `NovoPedidoModal` sobreposto (`ADR-022`) com trava de scroll, dirty check, até 10 anexos (`<= 25 MB`) e integração com `GravadorAudio` MP3 | Must | Modal abre por botão ou `?novo=true` (e redirect `/pedidos/novo`), bloqueia anexos proibidos/>25 MB e codifica gravações de até `600s` em `.mp3` (`128 kbps`) (`NovoPedidoModal.tsx`, `GravadorAudio.tsx`, `mp3Encoder.ts`) 🟢 |
| RF-FRONT-08 | Gerenciar ciclo de vida de pedidos e ciclos (`DetalhePedidoPage`, `AnalisePedidoPage`, `ExecucaoCicloPage`, `CicloCarousel`) com polling, threads de comentários, reações, tarefas e avaliação 1–5★ | Must | Técnico cria ciclos e aponta tarefas; cliente/empresa trocam comentários com até 3 anexos (`4000ms`), aprovam/rejeitam orçamento, aceitam (com `justificativa_excedente`) e avaliam (`CicloCarousel.tsx`) 🟢 |
| RF-FRONT-09 | Prover CRUD de clientes PF/PJ (`NovoClienteModal` + ViaCEP), gestão de usuários (`ClienteUsuariosModal`), exclusão auditada (`RemoverClienteModal`) e sincronização manual de pasta Drive | Must | CEP válido preenche endereço via ViaCEP; gerente/admin cria/edita/inativa usuários do cliente e aciona `sincronizar_drive` (`ClientesPage.tsx`, `NovoClienteModal.tsx:200`) 🟢 |
| RF-FRONT-10 | Prover gestão de contratos (`ContratosPage`, `NovoContratoModal`, `CancelarContratoModal`), documentos SHA-256 (`DocumentosContratoModal`, `RemoverDocumentoContratoModal`), migração de saldo (`MigracaoSaldoModal`) e envio/gestão de e-mails | Must | Admin cria/renova/cancela/conclui contratos, verifica integridade SHA-256 de documentos, migra saldo elegível e gerencia destinatários CC (`ExtratoContratoPage.tsx`, `components/contratos/*`) 🟢 |
| RF-FRONT-11 | Exibir `ExtratoContratoPage` (polling `6000ms`), download de Extrato Oficial PDF com prefixo de `X-SHA256-Checksum`, envio por e-mail (`EnviarExtratoModal`) e `TimelineAuditoriaContrato` | Must | Download gera arquivo via Blob com nome do header `Content-Disposition` e Toast exibindo `hash.slice(0, 16)` (`ExtratoContratoPage.tsx:96-123`) 🟢 |
| RF-FRONT-12 | Prover painel gerencial de Hash Chaining (`LogHashChainingPage`) e páginas de documentação interativa (`DocumentacaoAuditoriaPage`, `DocumentacaoStoragePage`) com download de `verificador_independente.py` | Should | Gerente visualiza integridade das partições, filtra selos diários, dispara auditoria manual e baixa o script Python (`LogHashChainingPage.tsx`, `verificador_script.ts`) 🟢 |
| RF-FRONT-13 | Operar agenda de reuniões (`SchedulePage` polling `30000ms`, `ProximaReuniaoWidget`, `ModalAgendamento` com 5 presets e duração `45 min`) e diagnóstico Google Calendar (`ConfiguracoesSistemaPage`, `ManualGoogleCalendarModal`, `PerfilPage`) | Should | Usuário cria/edita/cancela reuniões com presets e participantes; gerente testa conexão Google API e configura `calendar_id` (`SchedulePage.tsx`, `ModalAgendamento.tsx`, `ConfiguracoesSistemaPage.tsx`) 🟢 |
| RF-FRONT-14 | Administrar identidade visual (`ConfiguracoesBrandingPage`) com máscaras CNPJ/telefone, upload/remoção de logotipo e assinatura, e matriz de notificações (`ConfiguracoesNotificacoesPage`) | Should | Alteração de branding atualiza singleton e invalida `['branding-publico']`; matriz alterna canais/papéis, reseta padrões e dispara testes (`ConfiguracoesBrandingPage.tsx`, `ConfiguracoesNotificacoesPage.tsx`) 🟢 |
| RF-FRONT-15 | Disponibilizar portais públicos sem autenticação JWT para aprovação/aceite/avaliação de ciclo (`MagicLinkPage`), aceite de contrato (`AceiteContratoPage`), aprovação de cliente (`AceiteClientePage`) e confirmação de CC (`ConfirmarNotificacaoPage`) | Must | Portais carregam dados via token público e submetem ações de aprovação, aceite, recusa ou avaliação sem exigência de login (`App.tsx:77-96`) 🟢 |
| RF-FRONT-16 | Fornecer fallback de build e roteamento SPA (`vite.config.ts`, `frontend/nginx.conf`, `nginx.prod.conf`) | Must | Em dev, Vite faz proxy de `/api` e `/media` para `127.0.0.1:8001`; em produção, Nginx serve dist estático com fallback `/index.html` (`vite.config.ts:16-25`, `nginx.prod.conf:16-64`) 🟢 |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Injeção automática de Bearer JWT em `/api/v1`, limpeza de tokens em falha de refresh e exclusão de chamadas `/auth/token/` do retry automático | `frontend/src/api/client.ts:42-106` | 🟢 |
| Segurança | Restrição gerencial em páginas sensíveis (`isGerenteEmpresa` + `Navigate to="/dashboard"`) e whitelist/blacklist client-side de anexos até `25 MB` | `LogHashChainingPage.tsx:119-121`, `ConfiguracoesBrandingPage.tsx:169-171`, `ConfiguracoesSistemaPage.tsx:88-90`, `NovoPedidoModal.tsx:21-33` | 🟢 |
| Performance / Rede | Cache TanStack Query (`staleTime: 2min`, `retry: 1`, `refetchOnWindowFocus: false`), single-flight JWT refresh e polling escalonado (`4s` comentários, `5s` kanban/pedidos, `6s` extrato, `10s` notificações/storage, `30s` schedule) | `main.tsx:8-16`, `api/client.ts:53-92`, `CicloCarousel.tsx:906`, `DashboardPage.tsx:56`, `ExtratoContratoPage.tsx:62`, `Header.tsx:178`, `SchedulePage.tsx:120` | 🟢 |
| Performance / Mídia | Codificação MP3 em blocos de `1152` amostras (`128 kbps`), limite de duração `600s` no gravador e liberação de `MediaStream`, `AudioContext`, `requestAnimationFrame` e `URL.createObjectURL` no unmount | `mp3Encoder.ts:19-61`, `GravadorAudio.tsx:16, 34-97`, `NovoPedidoModal.tsx:62-75` | 🟢 |
| Resiliência / UX | `ErrorBoundary` global com reload seguro, `ConfirmModal` padronizado (`ADR-022`), bloqueio de scroll e confirmação de descarte em modais com `hasDirtyFields`, e fallback MP3 para Blob original | `ErrorBoundary.tsx:13-56`, `ConfirmModal.tsx`, `NovoPedidoModal.tsx:183-233`, `mp3Encoder.ts:90-97` | 🟢 |
| Acessibilidade / Design | Suporte Light/Dark sem flash com `useTransition` e `colorScheme`, região `aria-live="polite"` nos Toasts, tokens documentados em `DESIGN.md` e revisão de contraste (`ADR-022`) | `ThemeContext.tsx:31-80`, `ToastContext.tsx:54-57`, `DESIGN.md`, `adrs/022-*.md` | 🟢 |
| Empacotamento / Proxy | Compressão Gzip no Nginx, cache imutável de 1 ano para assets com hash, `client_max_body_size 50M` e `proxy_read_timeout 120s` (em `nginx.prod.conf`) | `frontend/nginx.conf:5-20, 30`, `nginx.prod.conf:5-40` | 🟢 |

> Inferido a partir do código. Validar parâmetros de polling concorrente e separação de rotas `/admin/` no Nginx com a equipe de operações.

## Critérios de Aceitação

```gherkin
# Cenário 1: Renovação JWT single-flight sob múltiplas requisições 401 (caminho feliz e falha)
Dado que o usuário possui shm_access_token expirado e shm_refresh_token válido no localStorage
Quando três chamadas simultâneas via clientService recebem HTTP 401 Unauthorized
Então o interceptor Axios dispara apenas uma requisição POST /api/v1/auth/token/refresh/ compartilhando refreshTokenPromise
E atualiza shm_access_token e reenvia as três requisições originais com o novo Bearer token
Quando shm_refresh_token está ausente ou a renovação falha
Então shm_access_token e shm_refresh_token são removidos do localStorage e as promises são rejeitadas

# Cenário 2: Controle de acesso pós-login e páginas gerenciais (caminho feliz e negação)
Dado um usuário autenticado com role EMPRESA_TECNICO
Quando realiza login na LoginPage
Então é redirecionado para /admin/dashboard
Quando esse mesmo usuário acessa /admin/auditoria/hash-chaining ou /admin/configuracoes/branding
Então o guard isGerenteEmpresa nega o acesso e redireciona para /dashboard via <Navigate replace />

# Cenário 3: Autenticação Google OAuth2 Dual-Mode (caminho feliz e falha)
Dado que VITE_GOOGLE_CLIENT_ID está configurado e o usuário clica no GoogleLoginButton
Quando o fluxo oauth2.initTokenClient ou One-Tap retorna token válido
Então clientService.auth.loginGoogle envia o token para POST /api/v1/auth/google/ e hidrata o AuthContext
Quando VITE_GOOGLE_CLIENT_ID não está definido
Então o botão exibe mensagem de erro informando a ausência da variável de ambiente

# Cenário 4: Kanban drag-to-scroll e abertura de NovoPedidoModal via URL (caminho feliz)
Dado o usuário autenticado acessando /dashboard?contrato=12&novo=true
Quando a DashboardPage monta
Então NovoPedidoModal abre pré-selecionando o contrato 12 e remove ?novo=true da URL com replace: true
Quando o usuário arrasta horizontalmente o KanbanBoard por mais de 4px sobre um card
Então o board realiza scroll horizontal sem disparar navegação para /pedidos/:id

# Cenário 5: Validação de anexos e dirty check no NovoPedidoModal (falha e proteção UX)
Dado NovoPedidoModal aberto com assunto ou descrição preenchidos (hasDirtyFields = true)
Quando o usuário tenta anexar um arquivo .exe ou > 25 MB, ou exceder 10 arquivos
Então o modal bloqueia o anexo e exibe mensagem de erro via Toast
Quando o usuário pressiona Escape ou clica em fechar com campos preenchidos
Então o modal solicita confirmação antes de descartar os dados do formulário

# Cenário 6: Gravação de áudio no navegador e codificação MP3 (caminho feliz e fallback)
Dado o usuário clicando em gravar no GravadorAudio com permissão de microfone concedida
Quando grava até 600 segundos e finaliza a captura
Então createMp3FileFromBlob decodifica o áudio e codifica via LameJS em 128 kbps gerando gravacao_pedido_YYYY-MM-DD_HH-mm-ss.mp3
Quando AudioContext.decodeAudioData falha no navegador
Então o utilitário aplica fallback encapsulando o Blob original em File com MIME audio/mp3 sem perder a gravação

# Cenário 7: Aceite de ciclo com justificativa de excedente e threads em CicloCarousel (caminho feliz e falha)
Dado um ciclo no estado aguardando_aceite cujo total de horas realizadas excede as horas estimadas
Quando o cliente gerente submete o aceite no CicloCarousel (ou MagicLinkPage)
Então o payload envia justificativa_excedente para POST /api/v1/ciclos/:id/aceitar/
Quando o usuário tenta anexar 4 arquivos em um único comentário
Então validarArquivo / limite MAX_ARQUIVOS_COMENTARIO = 3 bloqueia o excesso

# Cenário 8: Download de Extrato Oficial PDF com verificação visual de checksum (caminho feliz)
Dado um usuário visualizando /contratos/:id/extrato
Quando clica para baixar o Extrato Oficial em PDF
Então downloadExtratoPdf lê responseType 'blob', extrai filename de Content-Disposition e exibe os 16 primeiros caracteres do header X-SHA256-Checksum no Toast de sucesso

# Cenário 9: Autopreenchimento de endereço via ViaCEP no cadastro de cliente (caminho feliz)
Dado o modal NovoClienteModal aberto para cadastro PF ou PJ
Quando o usuário informa um CEP válido de 8 dígitos
Então o modal consulta https://viacep.com.br/ws/{cep}/json/ e preenche automaticamente os campos de endereço retornados

# Cenário 10: Portal público de Magic Link sem token JWT (caminho feliz e alternância de tema)
Dado um cliente não autenticado acessando /magic-link/:token
Quando a MagicLinkPage carrega os dados públicos via GET /api/v1/ciclos/publico/:token/
Então exibe os detalhes do orçamento/entrega sem exigir login JWT e permite aprovar, aceitar ou avaliar (1–5 estrelas)
Quando o usuário aciona ThemeToggle na tela pública ou autenticada
Então ThemeContext alterna a classe .dark em document.documentElement e persiste em localStorage["shm_theme"]
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| Bootstrap, Contextos (`Auth`, `Theme`, `Toast`), `App.tsx` e `api/client.ts` | Must | Infraestrutura obrigatória compartilhada por todas as 22 páginas e 32+ componentes |
| Login (`LoginPage`, `GoogleLoginButton`) e Shell (`AppLayout`, `Header`, `SidebarContratos`) | Must | Porta de entrada autenticada, branding institucional e polling global de notificações |
| Fluxo core de chamados (`DashboardPage`, `KanbanBoard`, `NovoPedidoModal`, `DetalhePedidoPage`, `AnalisePedidoPage`, `ExecucaoCicloPage`, `CicloCarousel`) | Must | Operação diária principal de suporte, orçamentação, execução e aceite de ciclos |
| Portais públicos sem JWT (`MagicLinkPage`, `AceiteContratoPage`, `AceiteClientePage`, `ConfirmarNotificacaoPage`) | Must | Fluxo externo sem atrito para aprovação de orçamentos, aceites e cadastros por e-mail |
| Gestão de Clientes, Contratos, Saldo e Extrato Oficial PDF (`ClientesPage`, `ContratosPage`, `ExtratoContratoPage` e modais) | Must | Gestão comercial, documental (SHA-256) e financeira do sistema |
| `GravadorAudio` + `mp3Encoder` e `ModalAgendamento` + `SchedulePage` | Should | Recursos de produtividade integrados ao atendimento e ao Google Calendar/Meet |
| Painéis de Auditoria, Branding e Notificações (`LogHashChainingPage`, `ConfiguracoesBrandingPage`, `ConfiguracoesNotificacoesPage`, `ConfiguracoesSistemaPage`) | Should | Administração gerencial e governança pericial/visual da operação |
| Documentações interativas e script offline (`DocumentacaoAuditoriaPage`, `DocumentacaoStoragePage`, `verificador_script.ts`) | Could | Documentação embutida na SPA e artefato auxiliar para auditoria externa |

> Prioridade inferida pelo fluxo principal em `PRODUCT.md`, centralidade de importação na SPA e dependências cruzadas com o backend.

## Rastreabilidade de Código

> Todos os 75 arquivos inventariados em `_reversa_sdd/frontend/legacy-mapping.md:6-82`. 🟢

| Grupo | Arquivos no Legado | Cobertura |
|-------|--------------------|-----------|
| Configuração, Build e Proxy (`7`) | `frontend/package.json`, `frontend/vite.config.ts`, `frontend/nginx.conf`, `frontend/index.html`, `frontend/.env.example`, `frontend/tailwind.config.js`, `frontend/postcss.config.js`, `frontend/tsconfig.json`, `frontend/src/vite-env.d.ts`, `frontend/src/index.css` *(10 arquivos)* | 🟢 |
| Bootstrap, Rotas, API e Tipos (`4`) | `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`, `frontend/src/types/index.ts` | 🟢 |
| Contextos e Utilitários (`5`) | `frontend/src/contexts/AuthContext.tsx`, `ThemeContext.tsx`, `ToastContext.tsx`, `frontend/src/utils/mp3Encoder.ts`, `verificador_script.ts` | 🟢 |
| Auth, UI Base e Layout (`8`) | `components/auth/GoogleLoginButton.tsx`, `components/ui/{ConfirmModal,ErrorBoundary,ScrollToTopButton,ThemeToggle}.tsx`, `components/layout/{AppLayout,Header,SidebarContratos}.tsx` | 🟢 |
| Kanban, Pedidos e Ciclos (`4`) | `components/kanban/KanbanBoard.tsx`, `components/pedidos/{GravadorAudio,NovoPedidoModal}.tsx`, `components/ciclos/CicloCarousel.tsx` | 🟢 |
| Clientes e Contratos (`11`) | `components/clientes/{NovoClienteModal,ClienteUsuariosModal,RemoverClienteModal}.tsx`, `components/contratos/{NovoContratoModal,DocumentosContratoModal,RemoverDocumentoContratoModal,CancelarContratoModal,EnviarExtratoModal,GerenteClienteEmailsModal,MigracaoSaldoModal,TimelineAuditoriaContrato}.tsx` | 🟢 |
| Dashboard, Schedule e Docs (`9`) | `components/dashboard/ProximaReuniaoWidget.tsx`, `components/schedule/{ModalAgendamento,ManualGoogleCalendarModal}.tsx`, `components/documentacao/{DocumentacaoSidebarTOC,DocumentacaoConteudoGeral,DocumentacaoConteudoPericial}.tsx`, `components/documentacao-storage/{DocumentacaoStorageTOC,DocumentacaoStoragePratico,DocumentacaoStorageTecnico}.tsx` | 🟢 |
| Páginas Autenticadas e Admin (`17`) | `pages/{LoginPage,DashboardPage,NovoPedidoPage,DetalhePedidoPage,AnalisePedidoPage,ExecucaoCicloPage,AdminDashboardPage,ClientesPage,ContratosPage,ExtratoContratoPage,SchedulePage,PerfilPage,ConfiguracoesNotificacoesPage,ConfiguracoesSistemaPage,ConfiguracoesBrandingPage,LogHashChainingPage,DocumentacaoAuditoriaPage,DocumentacaoStoragePage}.tsx` *(18 páginas incluindo `LoginPage`)* | 🟢 |
| Páginas Públicas por Token (`4`) | `pages/{MagicLinkPage,AceiteContratoPage,AceiteClientePage,ConfirmarNotificacaoPage}.tsx` | 🟢 |
| Asserções de Teste (`2`) | `frontend/src/__tests__/NovoPedidoModal.test.ts`, `frontend/src/__tests__/verificador_script.test.ts` | 🟢 |
