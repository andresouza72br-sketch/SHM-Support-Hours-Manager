# Matriz de Permissões e Controle de Acesso (RBAC / ACL) — SHM 2.6

> Gerado pelo **Reversa Detective** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fonte: `backend/apps/core/permissions.py`, `backend/apps/*/views.py`, `backend/apps/accounts/models.py` e `frontend/src/App.tsx`  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Catálogo de Papéis e Primitivas de Autorização

### 1.1 Papéis (`UserRole` — `backend/apps/accounts/models.py`) 🟢 CONFIRMADO

| Código (`role`) | Rótulo de Exibição | Propriedades Helper (`User`) | Escopo de Tenant |
|---|---|---|---|
| `EMPRESA_ADMIN` | Empresa — Gerente | `is_empresa=True`, `is_cliente=False`, `can_approve=False` | Global (todos os clientes/contratos) |
| `EMPRESA_TECNICO` | Empresa — Analista | `is_empresa=True`, `is_cliente=False`, `can_approve=False` | Global (todos os clientes/contratos) |
| `CLIENTE_GERENTE` | Cliente — Gerente | `is_empresa=False`, `is_cliente=True`, `can_approve=True` | Restrito a `user.cliente_id` |
| `CLIENTE_ANALISTA` | Cliente — Analista | `is_empresa=False`, `is_cliente=True`, `can_approve=False` | Restrito a `user.cliente_id` |

> **Flags Django adicionais:** `is_superuser` e `is_staff` concedem bypass em diversas classes de permissão (ver seção 4).

### 1.2 Classes de Permissão DRF (`backend/apps/core/permissions.py`) 🟢 CONFIRMADO

- **Padrão global DRF (`backend/config/settings.py:190-192`):** `IsAuthenticated` (exige token JWT válido ou sessão autenticada, salvo override explícito com `AllowAny`).
- **`IsEmpresaAdmin`:** Exige usuário autenticado com `role == "EMPRESA_ADMIN"` ou `is_superuser` ou `is_staff`.
- **`IsEmpresaUser`:** Verifica `(request.user and request.user.is_authenticated and (request.user.role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO") or request.user.is_superuser or request.user.is_staff))` *(spec alvo *fail-closed* corrigindo precedência `and`/`or` e incluindo `is_superuser`; validado em `_reversa_sdd/questions.md#pergunta-5`, 2026-12-16)*.
- **`IsClienteGerente`:** `has_permission` exige `role == "CLIENTE_GERENTE"` ou `is_superuser`; `has_object_permission` valida `user.cliente_id == pedido.cliente_id` (ou `obj.cliente_id`) e deve retornar `False` (*fail-closed*) quando não houver `pedido`/`cliente_id` *(validado em `questions.md#pergunta-5`, 2026-12-16)*.
- **`IsClienteUser`:** Exige usuário autenticado com `role in ("CLIENTE_GERENTE", "CLIENTE_ANALISTA")`.
- **`IsAuthorOrReadOnly` (`comunicacao/views.py:10-20`):** `SAFE_METHODS` permitidos para qualquer autenticado no queryset; mutações (`PATCH`, `PUT`, `DELETE`, `remover_anexo`) exigem `obj.autor_id == request.user.id` **ou** `EMPRESA_ADMIN` (moderação permitida na spec alvo; `questions.md#pergunta-6`, 2026-12-16).

---

## 2. Matriz Completa de Permissões por Módulo e Endpoint

Legenda: ✅ Permitido (total ou próprio tenant) | 👁️ Somente leitura | 🔒 Somente próprio (`autor` / `organizador` / `gestor_email`) | ❌ Negado (`403`/`401`) | 🌐 Público (`AllowAny`)

| Módulo | Endpoint / Ação | Público (`AllowAny`) | `EMPRESA_ADMIN` | `EMPRESA_TECNICO` | `CLIENTE_GERENTE` | `CLIENTE_ANALISTA` | Regra / Evidência no Código |
|---|---|---:|:---:|:---:|:---:|:---:|---|
| **Core / Status** | `GET /api/v1/status/` | 🌐 | ✅ | ✅ | ✅ | ✅ | `status_view` (`config/urls.py`) |
| **Core / Branding** | `GET /api/v1/branding/` | 🌐 | ✅ | ✅ | ✅ | ✅ | `BrandingPublicoView` (`AllowAny`) |
| **Core / Branding** | `GET/PUT/PATCH/POST /api/v1/admin/branding/` | ❌ | ✅ | ❌ | ❌ | ❌ | `BrandingAdminView` (`IsEmpresaAdmin`) |
| **Accounts** | `POST /auth/token/`, `/token/refresh/`, `/google/`, `/magic-link/*` | 🌐 | ✅ | ✅ | ✅ | ✅ | `AllowAny` (`accounts/urls.py`, `views.py`) |
| **Accounts** | `GET /api/v1/auth/me/` | ❌ | ✅ | ✅ | ✅ | ✅ | `IsAuthenticated` (`MeView`) |
| **Accounts** | `GET /api/v1/auth/users/` | ❌ | ✅ | ✅ | 🔒 Próprio cliente (spec alvo) | 🔒 Próprio cliente (spec alvo) | Legado sem filtro; spec alvo exige isolamento por `user.cliente_id` (`questions.md#pergunta-1`) 🟢 |
| **Accounts** | `POST /api/v1/auth/users/` | ❌ | ✅ | ❌ | ❌ | ❌ | `IsEmpresaAdmin` (`UserListCreateView`) |
| **Clientes** | `GET /api/v1/clientes/` (list / retrieve) | ❌ | ✅ Todos | ✅ Todos | ✅ Próprio | ✅ Próprio | `get_queryset` filtra por `user.cliente_id` |
| **Clientes** | `POST/PUT/PATCH/DELETE /clientes/`, `excluir`, `reenviar_aprovacao` | ❌ | ✅ | ❌ | ❌ | ❌ | `IsEmpresaAdmin` (`ClienteViewSet`) |
| **Clientes** | `POST /clientes/{id}/atualizar_perfil/`, `usuarios` (`POST`), `usuario_detail`, `reenviar_convite`, `alternar_status` | ❌ | ✅ | ❌ *(spec alvo)* | ✅ Próprio | ❌ | Legado liberava `EMPRESA_TECNICO`; spec alvo restringe lado empresa a `EMPRESA_ADMIN` (`questions.md#pergunta-5`) 🟢 |
| **Clientes** | `GET /clientes/{id}/usuarios/` | ❌ | ✅ | ✅ | ✅ Próprio | ✅ Próprio | `user.is_empresa` ou `user.cliente_id == cliente.id` |
| **Clientes** | `POST /clientes/{id}/sincronizar_drive/` | ❌ | ✅ | ❌ *(spec alvo)* | ❌ *(spec alvo)* | ❌ *(spec alvo)* | Legado liberava `IsAuthenticated`; spec alvo exige `IsEmpresaAdmin` (`questions.md#pergunta-3`) 🟢 |
| **Clientes** | `POST /clientes/{id}/trocar_email_drive/` | ❌ | ✅ | ❌ *(spec alvo)* | ✅ Próprio | ❌ | Legado liberava `EMPRESA_TECNICO`; spec alvo restringe lado empresa a `EMPRESA_ADMIN` (`questions.md#pergunta-5`) 🟢 |
| **Clientes** | `GET/POST /clientes/aceite/{token}/` | 🌐 | 🌐 | 🌐 | 🌐 | 🌐 | `AceiteClienteView` (`AllowAny`, token 7d) |
| **Contratos** | `GET /api/v1/contratos/` (list / retrieve / `auditoria` / `trilha_forense` / `verificar_integridade` / `extrato`) | ❌ | ✅ Todos | ✅ Todos | ✅ Próprios | ✅ Próprios | `get_queryset` filtra por `user.cliente_id`; mantido para `CLIENTE_ANALISTA` (`questions.md#pergunta-5.3`) 🟢 |
| **Contratos** | `POST/PUT/PATCH /contratos/`, `cancelar`, `concluir`, `upload_documento`, `deletar_documento`, `reenviar_aceite` | ❌ | ✅ | ❌ | ❌ | ❌ | `IsEmpresaAdmin` (e `DELETE` sempre bloqueado por regra de negócio) |
| **Contratos** | `GET/POST .../documentos/{doc_id}/download`, `.../verificar`, `.../extrato_pdf`, `.../destinatarios_extrato`, `.../enviar_extrato_email`, `.../auditar_relatorio` | ❌ | ✅ | ❌ *(spec alvo)* | 🔒 Gestor do Contrato | ❌ | Legado liberava `EMPRESA_TECNICO`; spec alvo restringe ações administrativas a `EMPRESA_ADMIN` (`questions.md#pergunta-5.2`) 🟢 |
| **Contratos** | `PATCH/POST .../atualizar_emails/`, `POST .../reenviar_convite_email/` | ❌ | ✅ | ❌ *(spec alvo)* | 🔒 Gestor do Contrato | ❌ | Legado liberava `EMPRESA_TECNICO`; spec alvo restringe ações administrativas a `EMPRESA_ADMIN` (`questions.md#pergunta-5.2`) 🟢 |
| **Contratos** | `GET/POST /contratos/aceite/{token}/`, `GET/POST /contratos/confirmar-email/{token}/`, `POST /contratos/recusar-email/{token}/` | 🌐 | 🌐 | 🌐 | 🌐 | 🌐 | `AllowAny` (`AceiteContratoView`, `ConfirmarEmailNotificacaoView`, `RecusarEmailNotificacaoView`) |
| **Auditoria Forense** | `GET /auditoria/painel_integridade/`, `GET /auditoria/selos_diarios/`, `POST /auditoria/executar_diaria/` | ❌ | ✅ | ❌ | ❌ | ❌ | `IsAuthenticated` + `IsEmpresaAdmin` (`contratos/urls_auditoria.py`) |
| **Pedidos** | `GET/POST/PATCH /api/v1/pedidos/`, `kanban`, `adicionar_anexos`, `status_storage`, `sincronizar_storage` | ❌ | ✅ Todos | ✅ Todos | ✅ Próprios | ✅ Próprios | `IsAuthenticated` + `get_queryset` filtra por `user.cliente_id` *(escrita bloqueada em `concluido`/`cancelado`, `questions.md#pergunta-7`)* |
| **Ciclos** | `GET/POST/PATCH /api/v1/ciclos/` (CRUD base) | ❌ | ✅ | ✅ | 👁️ Próprio *(spec alvo)* | 👁️ Próprio *(spec alvo)* | Legado sem `get_queryset`; spec alvo filtra leitura por `user.cliente_id` e restringe escrita a `IsEmpresaUser` (`questions.md#pergunta-8`) 🟢 |
| **Ciclos** | `POST .../referenciar_anexo`, `desvincular_anexo`, `apresentar_orcamento`, `iniciar_execucao`, `solicitar_aceite`, `reenviar_magic_link` | ❌ | ✅ | ✅ | ❌ | ❌ | `IsEmpresaUser` |
| **Ciclos** | `POST .../aprovar`, `rejeitar`, `aceitar`, `recusar`, `avaliar` | ❌ | ❌* | ❌* | ✅ Próprio | ❌ | `IsClienteGerente` (`*` `is_superuser` passa) |
| **Ciclos** | `GET/POST /api/v1/ciclos/publico/{token}/` | 🌐 | 🌐 | 🌐 | 🌐 | 🌐 | `MagicLinkCicloView` (`AllowAny`; `rejeitar`/`recusar` retornam `403`) |
| **Tarefas** | `GET /api/v1/tarefas/` (list / retrieve) | ❌ | ✅ | ✅ | 👁️ Próprio *(spec alvo)* | 👁️ Próprio *(spec alvo)* | Legado sem `get_queryset`; spec alvo filtra leitura por `ciclo__pedido__cliente_id` (`questions.md#pergunta-8`) 🟢 |
| **Tarefas** | `POST/PUT/PATCH/DELETE /api/v1/tarefas/` | ❌ | ✅ | ✅ | ❌ | ❌ | `IsEmpresaUser` *(bloqueado se Ciclo em `aceito`/`cancelado`, `questions.md#pergunta-8`)* |
| **Saldo** | `GET /api/v1/saldo/` (list / retrieve) | ❌ | ✅ Todos | ✅ Todos | ✅ Próprios | ✅ Próprios | `ReadOnlyModelViewSet` + `get_queryset` (`contrato__cliente_id`) |
| **Saldo** | `POST .../transferir`, `reabastecer`, `migrar`, `compensar_debito` e `GET .../contratos_elegiveis`, `contratos_devedores` | ❌ | ✅ | ❌ | ❌ | ❌ | `IsEmpresaAdmin` |
| **Comunicação** | `GET /api/v1/comunicacao/comentarios/`, `POST /comentarios/`, `POST .../reagir/` | ❌ | ✅ Todos | ✅ Todos | ✅ Próprios | ✅ Próprios | `get_queryset` filtra `ciclo__pedido__cliente_id` para cliente |
| **Comunicação** | `PATCH/PUT/DELETE /comentarios/{id}/`, `POST/DELETE .../remover_anexo/` | ❌ | ✅ Moderação *(spec alvo)* | 🔒 Autor | 🔒 Autor | 🔒 Autor | Legado `IsAuthorOrReadOnly`; spec alvo concede moderação a `EMPRESA_ADMIN` (`questions.md#pergunta-6`) 🟢 |
| **Comunicação** | `POST .../converter_em_tarefa/` | ❌ | ✅ | ✅ | ❌ | ❌ | `IsEmpresaUser` |
| **Notificações** | `GET/DELETE /notificacoes/notificacoes/`, `marcar_lida`, `marcar_todas_lidas` | ❌ | 🔒 Próprias | 🔒 Próprias | 🔒 Próprias | 🔒 Próprias | `get_queryset` filtra `usuario=request.user` *(CRUD somente leitura exceto marcar lida / exclusão própria, `questions.md#pergunta-10`)* 🟢 |
| **Notificações** | `GET /notificacoes/timeline/` | ❌ | ✅ | ✅ | 👁️ Próprio *(spec alvo)* | 👁️ Próprio *(spec alvo)* | Legado sem filtro; spec alvo filtra por `pedido__cliente_id` (`questions.md#pergunta-10`) 🟢 |
| **Notificações** | `CRUD /notificacoes/configuracoes/`, `resetar-padroes`, `testar-disparo` | ❌ | ✅ | ❌ *(spec alvo)* | ❌ | ❌ | Legado usava `user.is_empresa`; spec alvo restringe a `EMPRESA_ADMIN` (`questions.md#pergunta-5.2`) 🟢 |
| **Schedule** | `GET /schedule/agendamentos/`, `proxima` | ❌ | ✅ Todos | ✅ Todos | ✅ Própria Empresa | ✅ Própria Empresa | `get_queryset` filtra `cliente=user.cliente` |
| **Schedule** | `POST /schedule/agendamentos/` | ❌ | ✅ Todos | ✅ Todos | ✅ Própria Empresa | ✅ Própria Empresa | Valida `data["cliente"] == user.cliente` para não-empresa |
| **Schedule** | `PATCH /schedule/agendamentos/{id}/` | ❌ | ✅ Todos | ✅ Todos | 🔒 Organizador | 🔒 Organizador | `is_empresa` ou `agendamento.organizador == user` |
| **Schedule** | `POST /schedule/agendamentos/{id}/cancelar/` | ❌ | ✅ Todos | ✅ Todos | ✅ Própria Empresa | ✅ Própria Empresa | Qualquer autenticado com acesso ao objeto em `get_queryset` |
| **Schedule** | `GET /schedule/config/diagnostico/` | ❌ | ✅ (+ SA email) | ✅ (sem SA email) | ✅ (sem SA email) | ✅ (sem SA email) | `service_account_email` oculto para não-admins |
| **Schedule** | `PATCH /schedule/config/diagnostico/`, `POST /schedule/config/testar-conexao/` | ❌ | ✅ | ❌ | ❌ | ❌ | Exige `EMPRESA_ADMIN` / `is_superuser` |
| **Frontend Público** | `/publico/auditoria-forense`, `/login`, rotas `/aceite-*`, `/ciclos/acao/:token`, `/confirmar-email/:token` | 🌐 | 🌐 | 🌐 | 🌐 | 🌐 | Rotas públicas da SPA (`frontend/src/App.tsx`) |

---

## 3. Isolamento Multi-Tenant e Regras de Dados

- **Clientes (`ClienteViewSet`):** Usuários da empresa veem todos os registros; usuários de cliente veem apenas `id = user.cliente_id`.
- **Contratos (`ContratoViewSet`) e Saldo (`SaldoViewSet`):** Filtrados por `cliente_id = user.cliente_id` (`contrato__cliente_id` no ledger) para usuários de cliente.
- **Pedidos (`PedidoViewSet`) e Agendamentos (`AgendamentoViewSet`):** Filtrados por `cliente_id = user.cliente_id` para usuários de cliente.
- **Comentários (`ComentarioViewSet`):** Filtrados por `ciclo__pedido__cliente_id = user.cliente_id` para usuários de cliente.
- **Notificações In-App (`NotificationViewSet`):** Estritamente isoladas por `usuario = request.user`.

---

## 4. Achados de RBAC/ACL no Legado e Decisões Validadas (🟢 CONFIRMADO)

1. **Precedência de operador e *fail-closed* em `core/permissions.py` (`backend/apps/core/permissions.py:10-32`):**
   - No legado, `IsEmpresaUser` usava `and`/`or` sem parênteses explícitos e não incluía `is_superuser`, enquanto `IsClienteGerente.has_object_permission` retornava `True` (*fail-open*) quando ausentes `pedido`/`cliente_id`.
   - **Decisão validada (🟢):** Corrigir ambas para política *fail-closed* explícita (`questions.md#pergunta-5.1`, 2026-12-16).
2. **Endpoints sem filtro multi-tenant no legado (`🟢 Decisão-alvo validada em questions.md#perguntas-1,8,10`):**
   - `CicloViewSet` (`backend/apps/ciclos/views.py:16`), `TarefaViewSet` (`backend/apps/tarefas/views.py:10`), `TimelineViewSet` (`backend/apps/notificacoes/views.py:25-34`) e `UserListCreateView` (`backend/apps/accounts/views.py:34`): todos os 4 tiveram o isolamento multi-tenant confirmado como obrigatório na spec alvo (além da restrição de escrita em `CicloViewSet` para `IsEmpresaUser` e leitura de `NotificationViewSet`).
3. **Alinhamento `EMPRESA_TECNICO` vs `EMPRESA_ADMIN` e `CLIENTE_ANALISTA` (`🟢 Decisão-alvo validada em questions.md#pergunta-5.2 e 5.3`):**
   - Ações administrativas da empresa em `clientes` (colaboradores, Drive, perfil), `contratos` (e-mails, documentos, extrato) e `notificacoes/configuracoes` (`ConfiguracaoNotificacaoViewSet`) devem ser restritas a **`EMPRESA_ADMIN`** (retiradas de `EMPRESA_TECNICO`).
   - `CLIENTE_ANALISTA` mantém acesso de leitura a `auditoria`, `trilha_forense`, `verificar_integridade` e `extrato` de contratos do seu próprio cliente.
   - `EMPRESA_ADMIN` recebe permissão de moderação sobre comentários/anexos de terceiros em `comunicacao` (`questions.md#pergunta-6`).
