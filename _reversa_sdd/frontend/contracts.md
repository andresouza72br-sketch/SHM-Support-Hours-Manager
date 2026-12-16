# Módulo `frontend` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais do Cliente HTTP (`frontend/src/api/client.ts`)
- **Instância Axios (`api`, `L28-33`):** `baseURL: '/api/v1'`, header padrão `'Content-Type': 'application/json'`. 🟢
- **Normalização de Paginação (`normalizeArray<T>`, `L36-40`):** Aceita arrays puros `T[]` ou objetos paginados DRF `{ count, results: T[] }`, retornando sempre `T[]`. 🟢
- **Request Interceptor (`L42-51`):**
  - Lê `localStorage.getItem('shm_access_token')` e injeta `Authorization: Bearer <token>`. 🟢
  - Se `config.data instanceof FormData`, executa `delete config.headers['Content-Type']` para o browser definir o `boundary` multipart. 🟢
- **Response Interceptor Single-Flight (`L53-106`):**
  - Em `401 Unauthorized` (com `!originalRequest._retry` e `!originalRequest.url?.includes('/auth/token/')`), compartilha `refreshTokenPromise` chamando `POST /api/v1/auth/token/refresh/` com `{ refresh: shm_refresh_token }`. 🟢
  - Atualiza `shm_access_token` (e `shm_refresh_token` se rotacionado) e reexecuta `api(originalRequest)`. Se faltar refresh token ou ocorrer erro, remove ambos os tokens do `localStorage`. 🟢
- **Downloads Binários (`L167-180, 201-213`):** Usam `responseType: 'blob'`; `downloadExtratoPdf` extrai `filename` do header `content-disposition` (fallback `Extrato-Contrato-${id}.pdf`) e retorna `hash` do header `x-sha256-checksum`. 🟢

---

## 2. Catálogo de Contratos Consumidos (`clientService`, `client.ts:108-475`)

### 2.1 `clientService.auth` (`L109-116`)
| Método | Verbo e Rota (`/api/v1/...`) | Entrada | Saída |
|--------|-----------------------------|---------|-------|
| `login` | `POST /auth/token/` | `{ username: string; password: string }` | `{ access: string; refresh: string }` 🟢 |
| `loginGoogle` | `POST /auth/google/` | `{ credential: string }` | `{ access: string; refresh: string; user: any }` 🟢 |
| `me` | `GET /auth/me/` | — | `User` (`any`) 🟢 |
| `users` | `GET /auth/users/` | — | `User[]` (via `normalizeArray`) 🟢 |

### 2.2 `clientService.contratos` (`L117-233`)
| Método | Verbo e Rota (`/api/v1/...`) | Entrada | Saída |
|--------|-----------------------------|---------|-------|
| `list` | `GET /contratos/` | `params?: Record<string, any>` | `Contrato[]` 🟢 |
| `get` | `GET /contratos/${id}/` | `id: number` | `Contrato` 🟢 |
| `create` | `POST /contratos/` | `Partial<Contrato> \| FormData` | `Contrato` 🟢 |
| `update` | `PATCH /contratos/${id}/` | `id: number`, `Partial<Contrato> \| FormData` | `Contrato` 🟢 |
| `cancelar` | `POST /contratos/${id}/cancelar/` | `id: number`, `{ justificativa: string }` | `{ detail: string; contrato: Contrato }` 🟢 |
| `concluir` | `POST /contratos/${id}/concluir/` | `id: number` | `{ detail: string; contrato: Contrato }` 🟢 |
| `uploadDocumento` | `POST /contratos/${id}/upload_documento/` | `FormData` (`arquivo: File`, `tipo_documento: string`) | `any` 🟢 |
| `deleteDocumento` | `POST /contratos/${id}/documentos/${docId}/` | `{ justificativa, motivo: justificativa }` | `{ detail, documento_nome?, documento_hash?, justificativa? }` 🟢 |
| `verificarDocumento` | `GET /contratos/${contratoId}/documentos/${docId}/verificar/` | `contratoId: number`, `docId: number` | `{ doc_id, nome_original, integro, hash_registrado, hash_calculado, algoritmo, tamanho_bytes, mensagem, verificado_em }` 🟢 |
| `downloadDocumento` | `GET /contratos/${id}/documentos/${docId}/download/` | `id`, `docId`, `nomeOriginal` (`blob`) | Dispara download local no browser (`void`) 🟢 |
| `atualizarEmails` | `POST /contratos/${id}/atualizar_emails/` | `{ emails_notificacao: any[] }` | `any` 🟢 |
| `reenviarConviteEmail` | `POST /contratos/${id}/reenviar_convite_email/` | `{ email?: string; destinatario_id?: number }` | `{ detail: string; destinatario: any }` 🟢 |
| `obterConviteEmail` | `GET /contratos/confirmar_email/${token}/` | `token: string` | `any` (público) 🟢 |
| `confirmarEmail` | `POST /contratos/confirmar_email/${token}/` | `token: string` | `any` (público) 🟢 |
| `recusarEmail` | `POST /contratos/recusar_email/${token}/` | `token: string` | `any` (público) 🟢 |
| `obterAceite` | `GET /contratos/aceite/${token}/` | `token: string` | `any` (público) 🟢 |
| `concederAceite` | `POST /contratos/aceite/${token}/` | `token: string` | `any` (público) 🟢 |
| `reenviarAceite` | `POST /contratos/${id}/reenviar_aceite/` | `id: number` | `{ detail, token, expira_em }` 🟢 |
| `auditarRelatorio` | `POST /contratos/${id}/auditar_relatorio/` | `id: number` | `{ detail, log_id, timestamp }` 🟢 |
| `auditoria` | `GET /contratos/${id}/auditoria/` | `id: number` | `any[]` 🟢 |
| `extrato` | `GET /contratos/${id}/extrato/` | `id: number` | Payload completo do extrato 🟢 |
| `downloadExtratoPdf` | `GET /contratos/${id}/extrato_pdf/` | `id: number` (`blob`) | `{ blob: Blob; filename: string; hash: string }` 🟢 |
| `destinatariosExtrato` | `GET /contratos/${id}/destinatarios_extrato/` | `id: number` | `{ gestor, destinatarios, total_elegiveis }` 🟢 |
| `enviarExtratoEmail` | `POST /contratos/${id}/enviar_extrato_email/` | `{ destinatarios?: string[]; mensagem_adicional?: string }` | `{ sucesso, mensagem, extrato_id, hash_sha256, destinatarios_enviados, audit_log_id }` 🟢 |
| `trilhaForense` | `GET /contratos/${id}/trilha_forense/` | `params?: { nivel?, page?, page_size? }` | `ForensicAuditLog[]` 🟢 |
| `verificarIntegridade` | `GET /contratos/${id}/verificar_integridade/` | `id: number` | `AuditIntegrityVerification` 🟢 |

### 2.3 `clientService.clientes` e `clientService.clientes.usuarios` (`L234-313`)
| Método | Verbo e Rota (`/api/v1/...`) | Entrada | Saída |
|--------|-----------------------------|---------|-------|
| `list` | `GET /clientes/` | `params?: Record<string, any>` | `Cliente[]` 🟢 |
| `get` | `GET /clientes/${id}/` | `id: number` | `Cliente` 🟢 |
| `create` | `POST /clientes/` | `Partial<Cliente> \| FormData` | `Cliente` 🟢 |
| `update` | `PATCH /clientes/${id}/` | `Partial<Cliente> \| FormData` | `Cliente` 🟢 |
| `delete` | `DELETE /clientes/${id}/` | `{ data: { justificativa } }` | `{ detail, cliente_nome?, justificativa? }` 🟢 |
| `excluir` | `POST /clientes/${id}/excluir/` | `{ justificativa: string }` | `{ detail, cliente_nome?, justificativa? }` 🟢 |
| `atualizarPerfil` | `POST /clientes/${id}/atualizar_perfil/` | `FormData \| Record<string, any>` | `any` 🟢 |
| `obterAceite` | `GET /clientes/aprovacao/${token}/` | `token: string` | `any` (público) 🟢 |
| `concederAceite` | `POST /clientes/aprovacao/${token}/` | `token: string` | `any` (público) 🟢 |
| `reenviarAprovacao` | `POST /clientes/${id}/reenviar_aprovacao/` | `id: number` | `{ detail, token, expira_em, email_enviado }` 🟢 |
| `sincronizarDrive` | `POST /clientes/${id}/sincronizar_drive/` | `id: number` | `{ sucesso, gdrive_folder_id, gdrive_folder_url, email_compartilhado, mensagem }` 🟢 |
| `usuarios.list` | `GET /clientes/${clienteId}/usuarios/` | `clienteId: number` | `ClienteUser[]` 🟢 |
| `usuarios.create` | `POST /clientes/${clienteId}/usuarios/` | `{ email, first_name, last_name?, role, telefone? }` | `{ detail, user: ClienteUser, token?, email_enviado }` 🟢 |
| `usuarios.update` | `PATCH /clientes/${clienteId}/usuarios/${userId}/` | `Partial<ClienteUser>` | `{ detail, user: ClienteUser }` 🟢 |
| `usuarios.delete` | `DELETE /clientes/${clienteId}/usuarios/${userId}/` | `clienteId`, `userId` | `{ detail: string }` 🟢 |
| `usuarios.reenviarConvite` | `POST /clientes/${clienteId}/usuarios/${userId}/reenviar_convite/` | `clienteId`, `userId` | `{ detail, token?, email_enviado }` 🟢 |
| `usuarios.alternarStatus` | `POST /clientes/${clienteId}/usuarios/${userId}/alternar_status/` | `clienteId`, `userId` | `{ detail, is_active: boolean, user: ClienteUser }` 🟢 |

### 2.4 `clientService.pedidos`, `ciclos` e `tarefas` (`L314-375`)
| Namespace / Método | Verbo e Rota (`/api/v1/...`) | Entrada | Saída |
|--------------------|-----------------------------|---------|-------|
| `pedidos.list` | `GET /pedidos/` | `params?: Record<string, any>` | `Pedido[]` 🟢 |
| `pedidos.kanban` | `GET /pedidos/kanban/` | `params: { contrato?: number }` | `Record<string, Pedido[]>` 🟢 |
| `pedidos.get` | `GET /pedidos/${id}/` | `id: number` | `Pedido` 🟢 |
| `pedidos.create` | `POST /pedidos/` | `FormData \| Partial<Pedido>` | `Pedido` 🟢 |
| `pedidos.adicionarAnexos` | `POST /pedidos/${pedidoId}/adicionar_anexos/` | `FormData` | `AnexoPedido[]` 🟢 |
| `pedidos.statusStorage` | `GET /pedidos/${pedidoId}/status_storage/` | `pedidoId: number` | `{ status_geral, pasta_drive_url, total_anexos, arquivos }` 🟢 |
| `pedidos.sincronizarStorage` | `POST /pedidos/${pedidoId}/sincronizar_storage/` | `pedidoId: number` | `{ status_geral, pasta_drive_url, total_anexos, arquivos }` 🟢 |
| `ciclos.get` | `GET /ciclos/${id}/` | `id: number` | `Ciclo` 🟢 |
| `ciclos.create` | `POST /ciclos/` | `{ pedido, tipo, contexto, operador, horas_estimadas?, anexos_pedido_ids? }` | `Ciclo` 🟢 |
| `ciclos.update` | `PATCH /ciclos/${id}/` | `Partial<Ciclo>` | `Ciclo` 🟢 |
| `ciclos.referenciarAnexo` | `POST /ciclos/${cicloId}/referenciar_anexo/` | `{ anexo_id: number }` | `{ detail, ciclo_id, anexo_id, total_referenciados }` 🟢 |
| `ciclos.desvincularAnexo` | `POST /ciclos/${cicloId}/desvincular_anexo/` | `{ anexo_id: number }` | `{ detail, ciclo_id, anexo_id }` 🟢 |
| `ciclos.apresentarOrcamento` | `POST /ciclos/${id}/apresentar_orcamento/` | `{ horas_estimadas: number }` | `Ciclo` 🟢 |
| `ciclos.aprovar` | `POST /ciclos/${id}/aprovar/` | `id: number` | `Ciclo` 🟢 |
| `ciclos.rejeitar` | `POST /ciclos/${id}/rejeitar/` | `{ justificativa: string }` | `Ciclo` 🟢 |
| `ciclos.iniciarExecucao` | `POST /ciclos/${id}/iniciar_execucao/` | `id: number` | `Ciclo` 🟢 |
| `ciclos.solicitarAceite` | `POST /ciclos/${id}/solicitar_aceite/` | `id: number` | `Ciclo` 🟢 |
| `ciclos.aceitar` | `POST /ciclos/${id}/aceitar/` | `{ justificativa_excedente?: string }` | `Ciclo` 🟢 |
| `ciclos.recusar` | `POST /ciclos/${id}/recusar/` | `{ justificativa: string }` | `Ciclo` 🟢 |
| `ciclos.avaliar` | `POST /ciclos/${id}/avaliar/` | `{ nota: number; comentario?: string }` | `any` 🟢 |
| `ciclos.reenviarMagicLink` | `POST /ciclos/${id}/reenviar_magic_link/` | `id: number` | `{ detail, magic_link_token, expira_em, ciclo }` 🟢 |
| `ciclos.getMagicLink` | `GET /ciclos/publico/${token}/` | `token: string` | Dados públicos do ciclo 🟢 |
| `ciclos.postMagicLink` | `POST /ciclos/publico/${token}/` | `{ acao, justificativa?, justificativa_excedente?, nota?, comentario? }` | Resultado público da ação 🟢 |
| `tarefas.create` | `POST /tarefas/` | `Partial<Tarefa>` | `Tarefa` 🟢 |
| `tarefas.update` | `PATCH /tarefas/${id}/` | `Partial<Tarefa>` | `Tarefa` 🟢 |
| `tarefas.delete` | `DELETE /tarefas/${id}/` | `id: number` | `any` 🟢 |

### 2.5 `clientService.comunicacao`, `notificacoes`, `configuracoesNotificacoes`, `saldo`, `auditoria`, `schedule`, `branding` e `system` (`L376-475`)
| Namespace / Método | Verbo e Rota (`/api/v1/...`) | Entrada | Saída |
|--------------------|-----------------------------|---------|-------|
| `comunicacao.list` | `GET /comunicacao/comentarios/?ciclo=${cicloId}` | `cicloId: number` | `Comentario[]` 🟢 |
| `comunicacao.create` | `POST /comunicacao/comentarios/` | `FormData \| { ciclo, texto, parent? }` | `Comentario` 🟢 |
| `comunicacao.update` | `PATCH /comunicacao/comentarios/${id}/` | `{ texto: string }` | `Comentario` 🟢 |
| `comunicacao.delete` | `DELETE /comunicacao/comentarios/${id}/` | `id: string` | `any` 🟢 |
| `comunicacao.removerAnexo` | `POST /comunicacao/comentarios/${comentarioId}/remover_anexo/` | `{ anexo_id: string }` | `{ detail, comentario_id, anexo_id }` 🟢 |
| `comunicacao.reagir` | `POST /comunicacao/comentarios/${id}/reagir/` | `{ tipo: string }` (default `'like'`) | `{ acao, tipo, reacoes_count, user_reacted }` 🟢 |
| `comunicacao.converterEmTarefa` | `POST /comunicacao/comentarios/${id}/converter_em_tarefa/` | `{ descricao, horas_estimadas }` | `any` 🟢 |
| `notificacoes.list` | `GET /notificacoes/notificacoes/` | — | `Notification[]` 🟢 |
| `notificacoes.marcarLida` | `POST /notificacoes/notificacoes/${id}/marcar_lida/` | `id: number` | `any` 🟢 |
| `notificacoes.marcarTodasLidas` | `POST /notificacoes/notificacoes/marcar_todas_lidas/` | — | `any` 🟢 |
| `configuracoesNotificacoes.list` | `GET /notificacoes/configuracoes-notificacoes/` | — | `ConfiguracaoNotificacao[]` 🟢 |
| `configuracoesNotificacoes.update` | `PATCH /notificacoes/configuracoes-notificacoes/${id}/` | `Partial<ConfiguracaoNotificacao>` | `ConfiguracaoNotificacao` 🟢 |
| `configuracoesNotificacoes.resetarPadroes` | `POST /notificacoes/configuracoes-notificacoes/resetar-padroes/` | — | `{ status: string; total: number }` 🟢 |
| `configuracoesNotificacoes.testarDisparo` | `POST /notificacoes/configuracoes-notificacoes/${id}/testar-disparo/` | `id: number` | `{ status, mensagem, destinatario }` 🟢 |
| `saldo.list` | `GET /saldo/` | `params?: Record<string, any>` | `any[]` 🟢 |
| `saldo.contratosElegiveis` | `GET /saldo/contratos_elegiveis/` | `params: { cliente_id, destino_id? }` | `any[]` 🟢 |
| `saldo.contratosDevedores` | `GET /saldo/contratos_devedores/` | `params: { cliente_id }` | `any[]` 🟢 |
| `saldo.migrar` | `POST /saldo/migrar/` | `{ contrato_origem, contrato_destino, quantidade?, motivo? }` | `any` 🟢 |
| `saldo.compensarDebito` | `POST /saldo/compensar_debito/` | `{ contrato_origem, contrato_destino, quantidade, motivo? }` | `any` 🟢 |
| `saldo.transferir` | `POST /saldo/transferir/` | `{ contrato_origem, contrato_destino, quantidade, motivo }` | `any` 🟢 |
| `saldo.reabastecer` | `POST /saldo/reabastecer/` | `{ contrato, quantidade, motivo }` | `any` 🟢 |
| `auditoria.painelIntegridade` | `GET /auditoria/painel_integridade/` | — | `AuditPanelIntegrity` 🟢 |
| `auditoria.listarSelosDiarios` | `GET /auditoria/selos_diarios/` | `params: { particao?, limite? }` | `AuditDailySeal[]` 🟢 |
| `auditoria.executarAuditoriaDiaria` | `POST /auditoria/executar_diaria/` | — | `ExecucaoAuditoriaResult` 🟢 |
| `schedule.list` | `GET /schedule/agendamentos/` | `params?: Record<string, any>` | `Agendamento[]` 🟢 |
| `schedule.get` | `GET /schedule/agendamentos/${id}/` | `id: number \| string` | `Agendamento` 🟢 |
| `schedule.create` | `POST /schedule/agendamentos/` | `CriarAgendamentoPayload` | `Agendamento` 🟢 |
| `schedule.update` | `PATCH /schedule/agendamentos/${id}/` | `Partial<CriarAgendamentoPayload>` | `Agendamento` 🟢 |
| `schedule.cancelar` | `POST /schedule/agendamentos/${id}/cancelar/` | `{ motivo: string }` | `Agendamento` 🟢 |
| `schedule.proxima` | `GET /schedule/agendamentos/proxima/` | — | `Agendamento \| null` 🟢 |
| `schedule.obterConfiguracao` | `GET /schedule/configuracao/diagnostico/` | — | `ConfiguracaoScheduleDiagnostico` 🟢 |
| `schedule.atualizarConfiguracao` | `PATCH /schedule/configuracao/diagnostico/` | `{ calendar_id: string }` | `ConfiguracaoScheduleDiagnostico` 🟢 |
| `schedule.testarConexaoGoogle` | `POST /schedule/configuracao/testar-conexao/` | — | `TesteConexaoGoogleResult` 🟢 |
| `branding.getPublico` | `GET /branding/` | — | `BrandingPublico` 🟢 |
| `branding.getAdmin` | `GET /admin/branding/` | — | `ConfiguracaoBrandingAdmin` 🟢 |
| `branding.updateAdmin` | `PATCH /admin/branding/` | `FormData \| Partial<ConfiguracaoBrandingAdmin>` | `ConfiguracaoBrandingAdmin` 🟢 |
| `system.status` | `GET /status/` | — | `{ status, service, version, release, ... }` 🟢 |

---

## 3. Contratos de Contextos React, Tipos e Utilitários

- **`AuthContextType` (`contexts/AuthContext.tsx:5-15`):** `{ user: User | null, loading: boolean, login(credentials): Promise<User>, loginGoogle(credential): Promise<User>, logout(): void, isEmpresa: boolean, isEmpresaGerente: boolean, isCliente: boolean, canApprove: boolean }`. Hook `useAuth()` lança `Error` fora de `AuthProvider`. 🟢
- **`ThemeContextType` (`contexts/ThemeContext.tsx:5-10`):** `{ theme: 'light' | 'dark', isDark: boolean, toggleTheme(): void, setTheme(theme): void }`. Hook `useTheme()` lança `Error` fora de `ThemeProvider`. 🟢
- **`ToastContextValue` (`contexts/ToastContext.tsx:13-18`):** `{ showToast(message, type?, title?), success(message, title?), error(message, title?), info(message, title?) }`. Hook `useToast()` lança `Error` fora de `ToastProvider`. 🟢
- **`getUserRoleBadgeInfo` (`types/index.ts:28-76`):** Recebe objeto `User` parcial ou `string | null` e retorna `{ org: 'Cliente' | 'Empresa', roleType: 'Gerente' | 'Analista', fullLabel: string }`. 🟢
- **`mp3Encoder.ts` (`utils/mp3Encoder.ts:19-108`):**
  - `encodeAudioBufferToMp3(audioBuffer: AudioBuffer, kbps = 128): Blob` (`audio/mp3`, blocos `1152`). 🟢
  - `convertBlobToMp3(blob: Blob, kbps = 128): Promise<Blob>`. 🟢
  - `createMp3FileFromBlob(blob: Blob, prefixo = 'gravacao_pedido'): Promise<File>` (nome `{prefixo}_YYYY-MM-DD_HH-mm-ss.mp3`, fallback com `Blob` original se falhar decodificação). 🟢
- **`verificador_script.ts` (`utils/verificador_script.ts:8-203`):**
  - `SCRIPT_PYTHON_VERIFICADOR`: string com script Python 3 autocontido (`#!/usr/bin/env python3`, `GENESIS_BLOCK_HASH`, `canonicalize_rfc8785`, `calcular_hash_evento`, `validar_trilha_forense`) — *defeito a corrigir alinhando com `backend/apps/core/canonical_json.py` (`EC-FRONT-01`, `questions.md#pergunta-11e`)*. 🟢
  - `downloadScriptVerificador(): void`: cria `Blob` (`text/x-python;charset=utf-8`) e dispara download `verificador_independente.py`. 🟢

---

## 4. Contratos de Integração Externa Client-Side
- **Google Identity Services (`https://accounts.google.com/gsi/client`, `GoogleLoginButton.tsx:20-130`):**
  - Requer `import.meta.env.VITE_GOOGLE_CLIENT_ID` (`frontend/.env.example:7`). 🟢
  - Fluxo OAuth2 Popup: `window.google.accounts.oauth2.initTokenClient({ client_id, scope: 'openid email profile', callback })` + `.requestAccessToken({ prompt: 'select_account' })` → envia `response.access_token`. 🟢
  - Fluxo One-Tap: `window.google.accounts.id.initialize({ client_id, callback, auto_select: false, cancel_on_tap_outside: true })` + `.prompt()` → envia `response.credential`. 🟢
- **ViaCEP (`NovoClienteModal.tsx:200`):**
  - `GET https://viacep.com.br/ws/${limpo}/json/` via `fetch()` nativo do browser (8 dígitos numéricos); consome `logradouro`, `bairro`, `localidade`, `uf`, `erro`. 🟢

---

## 5. Contratos de Build, Desenvolvimento e Proxy HTTP
- **Scripts NPM (`frontend/package.json:6-10`):** `dev` (`vite`), `build` (`tsc && vite build`), `preview` (`vite preview`). *(Não há script `test` configurado).* 🟢
- **Vite Dev Server (`frontend/vite.config.ts:5-26`):** Alias `@` → `./src`; escuta `0.0.0.0:5173` (`allowedHosts: true`); proxy `/api` e `/media` → `http://127.0.0.1:8001` (`changeOrigin: true`). 🟢
- **Nginx Container (`frontend/nginx.conf:1-67` e `nginx.prod.conf:1-64`):**
  - `frontend/nginx.conf`: proxy `/api/`, `/media/`, `/admin/`, `/static/` → `http://backend:8001`, fallback SPA `/`. 🟢
  - `nginx.prod.conf`: `client_max_body_size 50M`, `/static/` (`^~`, alias `/usr/share/nginx/staticfiles/`), `/media/` (`^~`, alias `/usr/share/nginx/media/`), `/api/` e `/admin/` → `http://shm_prod_backend:8001`, fallback SPA `/`. *(Conflito `/admin/` e precedência `/media/` em `frontend/nginx.conf` registrados como defeito a corrigir em `EC-FRONT-02`, `questions.md#pergunta-11f`.)* 🟢
