# Mapeamento do Legado — Módulo `frontend`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `frontend/package.json` | 1–33 | Dependências React 19, Router 7, TanStack Query 5, Axios, Tailwind 3.4, `@breezystack/lamejs`, scripts `dev`/`build`/`preview` |
| `frontend/vite.config.ts` | 1–27 | Alias `@` → `./src`, servidor Vite `:5173`, proxy `/api` e `/media` → `http://127.0.0.1:8001` |
| `frontend/nginx.conf` | 1–67 | Proxy reverso `/api/`, `/media/`, `/admin/`, `/static/` → `backend:8001` + fallback SPA `/` |
| `frontend/index.html` | 1–13 | HTML raiz `lang="pt-BR"`, montagem `#root` e script `/src/main.tsx` |
| `frontend/.env.example` | 1–7 | Definição de `VITE_GOOGLE_CLIENT_ID` |
| `frontend/tailwind.config.js` | 1–22 | Configuração Tailwind CSS (darkMode class, content paths) |
| `frontend/postcss.config.js` | 1–6 | Plugins PostCSS (`tailwindcss`, `autoprefixer`) |
| `frontend/tsconfig.json` | 1–24 | Configuração TypeScript strict e JSX `react-jsx` |
| `frontend/src/vite-env.d.ts` | 1–10 | Declarações de ambiente Vite |
| `frontend/src/index.css` | 1–101 | Estilos globais Tailwind, scrollbars e animação `@keyframes toastCountdown` |
| `frontend/src/main.tsx` | 1–26 | Bootstrap React, `ErrorBoundary`, `QueryClientProvider` (`staleTime: 2min`, `retry: 1`) |
| `frontend/src/App.tsx` | 1–104 | `ThemeProvider`, `BrowserRouter`, `ToastProvider`, `AuthProvider`, `ProtectedRoute` (L33–38), `PublicOnlyRoute` (L40–45), `App` (L47–103) |
| `frontend/src/api/client.ts` | 1–475 | `api` (L28–33), `normalizeArray` (L36–40), interceptors JWT single-flight (L42–106), `clientService` com 14 namespaces (L108–475) |
| `frontend/src/types/index.ts` | 1–663 | `UserRole`, `User`, `getUserRoleBadgeInfo` (L28–76), `Cliente`, `Contrato`, `Pedido`, `Ciclo`, `Tarefa`, `Comentario`, `ConfiguracaoNotificacao`, `ForensicAuditLog`, `AuditDailySeal`, `Agendamento`, `BrandingPublico`, `ConfiguracaoBrandingAdmin` |
| `frontend/src/contexts/AuthContext.tsx` | 1–82 | `AuthProvider` (L19–74), `useAuth` (L76–82), flags `isEmpresa`, `isEmpresaGerente`, `isCliente`, `canApprove` |
| `frontend/src/contexts/ThemeContext.tsx` | 1–102 | `getInitialTheme` (L16–29), `ThemeProvider` (L31–94), `useTheme` (L96–102) |
| `frontend/src/contexts/ToastContext.tsx` | 1–113 | `ToastProvider` (L22–105), `useToast` (L107–113) |
| `frontend/src/utils/mp3Encoder.ts` | 1–108 | `convertFloat32ToInt16` (L6–14), `encodeAudioBufferToMp3` (L19–61), `convertBlobToMp3` (L67–85), `createMp3FileFromBlob` (L90–108) |
| `frontend/src/utils/verificador_script.ts` | 1–203 | `SCRIPT_PYTHON_VERIFICADOR` (L8–188), `downloadScriptVerificador` (L193–203) |
| `frontend/src/components/auth/GoogleLoginButton.tsx` | 1–225 | `GoogleLoginButton` (L16–224): GSI `oauth2.initTokenClient` + One-Tap `accounts.id` |
| `frontend/src/components/ui/ConfirmModal.tsx` | 1–204 | `ConfirmModal` (modal reutilizável de confirmação por variante) |
| `frontend/src/components/ui/ErrorBoundary.tsx` | 1–56 | `ErrorBoundary` (L13–56): captura global de erros React com botão de reload |
| `frontend/src/components/ui/ScrollToTopButton.tsx` | 1–60 | `ScrollToTopButton` (botão flutuante de retorno ao topo) |
| `frontend/src/components/ui/ThemeToggle.tsx` | 1–105 | `ThemeToggle` (botão de alternância Light/Dark) |
| `frontend/src/components/layout/AppLayout.tsx` | 1–65 | `AppLayout` (shell principal com `Header`, `SidebarContratos` opcional e área de conteúdo) |
| `frontend/src/components/layout/Header.tsx` | 1–715 | `Header`: branding dinâmico (`branding.getPublico`), status (`system.status`), polling de notificações (`10000ms`), menu administrativo |
| `frontend/src/components/layout/SidebarContratos.tsx` | 1–364 | `SidebarContratos` (lista de contratos e filtro lateral no dashboard/schedule) |
| `frontend/src/components/kanban/KanbanBoard.tsx` | 1–229 | `COLUNAS` (L13–20), `KanbanBoard` (L22–228) com drag-to-scroll horizontal (limiar `>4px`) |
| `frontend/src/components/pedidos/GravadorAudio.tsx` | 1–409 | `GravadorAudio` (L12–409): `getUserMedia`, `AnalyserNode`, `MediaRecorder` (`100ms`), limite `600s` |
| `frontend/src/components/pedidos/NovoPedidoModal.tsx` | 1–625 | `ItemArquivoAnexo` (L55–135), `NovoPedidoModal` (L144–625): limite 10 anexos / 25 MB, dirty check, gravação MP3 |
| `frontend/src/components/ciclos/CicloCarousel.tsx` | 1–1772 | `validarArquivo` (L50–62), `StarRating` (L126), `AvaliacaoModal` (L181), `CommentItem` (L276), `CicloCarousel` (L839–1772) |
| `frontend/src/components/clientes/NovoClienteModal.tsx` | 1–1365 | `NovoClienteModal` (L40–1365): cadastro PF/PJ, integração ViaCEP (`L200`), upload de logo |
| `frontend/src/components/clientes/ClienteUsuariosModal.tsx` | 1–627 | `ClienteUsuariosModal` (CRUD, convite e toggle de usuários do cliente) |
| `frontend/src/components/clientes/RemoverClienteModal.tsx` | 1–303 | `RemoverClienteModal` (exclusão auditada com justificativa) |
| `frontend/src/components/contratos/NovoContratoModal.tsx` | 1–1217 | `NovoContratoModal` (criação/edição de contrato, aditivo/renovação, saldo devedor/elegível e upload) |
| `frontend/src/components/contratos/DocumentosContratoModal.tsx` | 1–464 | `DocumentosContratoModal` (upload, download e verificação SHA-256 de documentos) |
| `frontend/src/components/contratos/RemoverDocumentoContratoModal.tsx` | 1–202 | `RemoverDocumentoContratoModal` (remoção auditada de documento contratual) |
| `frontend/src/components/contratos/CancelarContratoModal.tsx` | 1–140 | `CancelarContratoModal` (cancelamento com justificativa) |
| `frontend/src/components/contratos/EnviarExtratoModal.tsx` | 1–287 | `EnviarExtratoModal` (seleção de destinatários e disparo de extrato PDF por e-mail) |
| `frontend/src/components/contratos/GerenteClienteEmailsModal.tsx` | 1–390 | `GerenteClienteEmailsModal` (gestão e reenvio de convites de e-mails CC do contrato) |
| `frontend/src/components/contratos/MigracaoSaldoModal.tsx` | 1–405 | `MigracaoSaldoModal` (migração de saldo entre contratos elegíveis do cliente) |
| `frontend/src/components/contratos/TimelineAuditoriaContrato.tsx` | 1–637 | `TimelineAuditoriaContrato` (trilha forense por contrato e verificação matemática inline) |
| `frontend/src/components/dashboard/ProximaReuniaoWidget.tsx` | 1–242 | `ProximaReuniaoWidget` (widget da próxima reunião com acesso rápido ao Meet e agendamento) |
| `frontend/src/components/schedule/ModalAgendamento.tsx` | 1–1589 | `PRESETS_REUNIAO` (L70–140), `ModalAgendamento` (L142–1589) |
| `frontend/src/components/schedule/ManualGoogleCalendarModal.tsx` | 1–549 | `ManualGoogleCalendarModal` (guia passo a passo de configuração da Service Account) |
| `frontend/src/components/documentacao/DocumentacaoSidebarTOC.tsx` | 1–194 | `TOPICOS_DOCUMENTACAO`, `DocumentacaoSidebarTOC` |
| `frontend/src/components/documentacao/DocumentacaoConteudoGeral.tsx` | 1–293 | `DocumentacaoConteudoGeral` |
| `frontend/src/components/documentacao/DocumentacaoConteudoPericial.tsx` | 1–271 | `DocumentacaoConteudoPericial` |
| `frontend/src/components/documentacao-storage/DocumentacaoStorageTOC.tsx` | 1–261 | `TOPICOS_STORAGE`, `DocumentacaoStorageTOC` |
| `frontend/src/components/documentacao-storage/DocumentacaoStoragePratico.tsx` | 1–479 | `DocumentacaoStoragePratico` |
| `frontend/src/components/documentacao-storage/DocumentacaoStorageTecnico.tsx` | 1–423 | `DocumentacaoStorageTecnico` |
| `frontend/src/pages/LoginPage.tsx` | 1–142 | `LoginPage` (L8–142): autenticação por credenciais + Google OAuth2 |
| `frontend/src/pages/DashboardPage.tsx` | 1–112 | `DashboardPage` (L12–112): Kanban (`5000ms`), `?contrato`, `?novo=true`, `ProximaReuniaoWidget` |
| `frontend/src/pages/NovoPedidoPage.tsx` | 1–10 | `NovoPedidoPage` (L8–10): redirect `/dashboard?novo=true` |
| `frontend/src/pages/DetalhePedidoPage.tsx` | 1–563 | `DetalhePedidoPage` (polling pedido `5000ms`, storage `10000ms`, `CicloCarousel`, sync Drive) |
| `frontend/src/pages/AnalisePedidoPage.tsx` | 1–784 | `AnalisePedidoPage` (criação de ciclos, referência de anexos e apresentação de orçamento) |
| `frontend/src/pages/ExecucaoCicloPage.tsx` | 1–350 | `ExecucaoCicloPage` (gestão de tarefas e solicitação de aceite) |
| `frontend/src/pages/AdminDashboardPage.tsx` | 1–830 | `AdminDashboardPage` (painel administrativo de pedidos/contratos, polling `5000ms`) |
| `frontend/src/pages/ClientesPage.tsx` | 1–597 | `ClientesPage` (listagem, filtros, aprovação/usuários/exclusão de clientes) |
| `frontend/src/pages/ContratosPage.tsx` | 1–617 | `ContratosPage` (listagem, criação, conclusão, reenvio de aceite e acesso ao extrato) |
| `frontend/src/pages/ExtratoContratoPage.tsx` | 1–923 | `ExtratoContratoPage` (polling `6000ms`, PDF oficial com SHA-256, upload logo, modais e timeline forense) |
| `frontend/src/pages/SchedulePage.tsx` | 1–1281 | `SchedulePage` (polling `30000ms`, calendário mensal, Próximas vs Histórico, edição/cancelamento) |
| `frontend/src/pages/PerfilPage.tsx` | 1–243 | `PerfilPage` (dados do usuário autenticado e inscrição no Google Calendar corporativo) |
| `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx` | 1–578 | `ConfiguracoesNotificacoesPage` (guard `isGerenteEmpresa`, matriz de canais/papéis, reset e disparo teste) |
| `frontend/src/pages/ConfiguracoesSistemaPage.tsx` | 1–352 | `ConfiguracoesSistemaPage` (guard `isGerenteEmpresa`, diagnóstico Calendar, `calendar_id` e teste Google API) |
| `frontend/src/pages/ConfiguracoesBrandingPage.tsx` | 1–705 | `ConfiguracoesBrandingPage` (guard `isGerenteEmpresa`, máscaras CNPJ/telefone, upload logo/assinatura) |
| `frontend/src/pages/LogHashChainingPage.tsx` | 1–587 | `LogHashChainingPage` (guard `isGerenteEmpresa`, painel de integridade, selos diários e auditoria manual) |
| `frontend/src/pages/DocumentacaoAuditoriaPage.tsx` | 1–247 | `DocumentacaoAuditoriaPage` (visão protegida/pública da auditoria forense + download `verificador_independente.py`) |
| `frontend/src/pages/DocumentacaoStoragePage.tsx` | 1–238 | `DocumentacaoStoragePage` (documentação prática e técnica do Storage Híbrido + scroll para aba `admin`) |
| `frontend/src/pages/MagicLinkPage.tsx` | 1–383 | `MagicLinkPage` (aprovação, aceite com justificativa de excedente e avaliação via token público) |
| `frontend/src/pages/AceiteContratoPage.tsx` | 1–391 | `AceiteContratoPage` (formalização pública de aceite contratual por token) |
| `frontend/src/pages/AceiteClientePage.tsx` | 1–475 | `AceiteClientePage` (aprovação pública do cadastro de cliente por token) |
| `frontend/src/pages/ConfirmarNotificacaoPage.tsx` | 1–335 | `ConfirmarNotificacaoPage` (confirmação/recusa pública de destinatário CC de contrato) |
| `frontend/src/__tests__/NovoPedidoModal.test.ts` | 1–14 | `assertNovoPedidoModalContrato` (L7–14) |
| `frontend/src/__tests__/verificador_script.test.ts` | 1–33 | `assertVerificadorScriptValido` (L7–33) |
