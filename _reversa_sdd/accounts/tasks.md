# Módulo `accounts` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências da unit listadas em `design.md` estão disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `djangorestframework-simplejwt >=5.3.1`, `drf-spectacular >=0.28.0`, `google-auth`, `requests`). 🟢
- [ ] App `clientes` disponível para a ForeignKey `User.cliente` (`clientes.Cliente`) e `core` disponível para `IsEmpresaAdmin`, `get_client_ip` e `get_client_user_agent`. 🟢
- [ ] App `notificacoes` disponível para `renderizar_email_transacional`. 🟢
- [ ] Variáveis de ambiente documentadas: `GOOGLE_CLIENT_ID`, `FRONTEND_URL`, `DEFAULT_FROM_EMAIL` e configurações `EMAIL_*`. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Configurar `AUTH_USER_MODEL` e política `SIMPLE_JWT` no projeto**
  - Origem no legado: `backend/config/settings.py:96, 200-206`
  - Critério de pronto: `AUTH_USER_MODEL = "accounts.User"`, `ACCESS_TOKEN_LIFETIME = 60 min`, `REFRESH_TOKEN_LIFETIME = 7 dias`, `ROTATE_REFRESH_TOKENS = True`, `BLACKLIST_AFTER_ROTATION = True` e `AUTH_HEADER_TYPES = ("Bearer",)` configurados.
  - Confiança: 🟢

- [ ] **T-02 — Implementar `UserRole` e modelo customizado `User`**
  - Origem no legado: `backend/apps/accounts/models.py:7-51`
  - Critério de pronto: Tabela `shm_user` criada com os 4 papéis em `UserRole` (default `CLIENTE_GERENTE`), campos `telefone`, `avatar_url`, `cliente` (`SET_NULL`) e properties `is_empresa`, `is_cliente` e `can_approve_cycles`.
  - Confiança: 🟢

- [ ] **T-03 — Implementar modelo `PasswordlessLoginToken`**
  - Origem no legado: `backend/apps/accounts/models.py:53-74`
  - Critério de pronto: Tabela `shm_passwordless_login_token` criada com UUID PK, `token` único indexado, `expira_em`, `usado`, `usado_em`, `ip_origem`, `user_agent` e método `esta_expirado()`.
  - Confiança: 🟢

- [ ] **T-04 — Criar serializers `UserSerializer`, `UserCreateSerializer` e `GoogleAuthSerializer`**
  - Origem no legado: `backend/apps/accounts/serializers.py:1-66`
  - Critério de pronto: `UserSerializer` expõe flags derivadas e `cliente_nome` em modo leitura; `UserCreateSerializer` valida `password` (`min_length=6`, `write_only=True`) e aplica `set_password()`; `GoogleAuthSerializer` exige `credential`.
  - Confiança: 🟢

- [ ] **T-05 — Implementar `AuthService.autenticar_google`**
  - Origem no legado: `backend/apps/accounts/services.py:23-116`
  - Critério de pronto: Valida ID Token Google (com fallback `userinfo` timeout 10s e modo `dev_simulated_token:` apenas em `DEBUG`), valida `email_verified`, bloqueia usuários não cadastrados (`403 user_not_found`) ou inativos (`403 user_inactive`), sincroniza `avatar_url`/nomes vazios e emite JWT.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `AuthService.solicitar_magic_login` e envio de e-mail transacional**
  - Origem no legado: `backend/apps/accounts/services.py:19, 119-176`
  - Critério de pronto: Gera token com TTL de 15 minutos apenas para usuário ativo (`404` caso contrário), envia e-mail HTML/texto com link `{FRONTEND_URL}/magic-link/{token}` usando `fail_silently=True` e registra logs `[EMAIL ENVIADO]` / `[EMAIL ERRO]`.
  - Confiança: 🟢

- [ ] **T-07 — Implementar `AuthService.verificar_magic_login` com auditoria forense, lock transacional e validação de ativo/UUID**
  - Origem no legado: `backend/apps/accounts/services.py:179-213`
  - Critério de pronto: Valida formato UUID (retornando HTTP 404 se malformado), executa em `transaction.atomic()` com `select_for_update()`, bloqueia `user.is_active=False`, valida token existente (`404`), não usado (`409`) e não expirado (`410`), grava `usado=True`, `usado_em`, `ip_origem` e `user_agent`, e retorna JWT + `metodo="MAGIC_LINK_PASSWORDLESS"`. *(Validado em `_reversa_sdd/questions.md#pergunta-2`, 2026-12-16.)*
  - Confiança: 🟢

- [ ] **T-08 — Implementar views e roteamento `/api/v1/auth/` com isolamento multi-tenant em `GET /users/`**
  - Origem no legado: `backend/apps/accounts/views.py:26-111`, `backend/apps/accounts/urls.py:1-19`, `backend/config/urls.py:34`
  - Critério de pronto: Todas as 7 rotas registradas (`token/`, `token/refresh/`, `google/`, `magic-link/request/`, `magic-link/verify/`, `me/`, `users/`) com permissões exatas (`IsAuthenticated`, filtro por `request.user.cliente` em `GET /users/` para clientes e listagem global restrita a `IsEmpresaUser`, `IsEmpresaAdmin` no `POST /users/`, `AllowAny` e `authentication_classes=[]` nas rotas de magic-link) e schema `drf_spectacular` em `GoogleAuthView`. *(Validado em `_reversa_sdd/questions.md#pergunta-1`, 2026-12-16.)*
  - Confiança: 🟢

- [ ] **T-09 — Registrar `UserAdmin` no Django Admin**
  - Origem no legado: `backend/apps/accounts/admin.py:1-15`
  - Critério de pronto: `UserAdmin` registrado herdando `BaseUserAdmin` com fieldset `"Perfil SHM"` (`role`, `telefone`, `cliente`), filtros e busca por `telefone`.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Testes de autenticação Google OAuth2 (sucesso, bloqueio B2B, inativo, e-mail não verificado, token inválido)**
  - Origem no legado: `backend/tests/test_google_auth.py:8-120`
  - Critério de pronto: Cobre `EMPRESA_ADMIN`, `CLIENTE_GERENTE`, 403 `user_not_found`, 403 `user_inactive`, 400 e-mail não verificado, 400 token expirado e 400 payload vazio. 🟢
- [ ] **TT-02 — Teste de fallback OAuth2 Access Token (`userinfo`) e modo `dev_simulated_token:`**
  - Origem no legado: `backend/apps/accounts/services.py:31-65`
  - Critério de pronto: Cobre fallback para `https://www.googleapis.com/oauth2/v3/userinfo` quando `verify_oauth2_token` falha e rejeição de `dev_simulated_token:` quando `DEBUG=False`. 🟡
- [ ] **TT-03 — Teste de rotação e blacklist de Refresh Token**
  - Origem no legado: `backend/tests/test_google_auth.py:122-141`
  - Critério de pronto: Reuso do `refresh` antigo retorna HTTP 401 após rotação e o novo `refresh` funciona com HTTP 200. 🟢
- [ ] **TT-04 — Testes do ciclo completo de Magic Link (`request` + `verify`)**
  - Origem no legado: `backend/apps/accounts/services.py:119-213`, `views.py:76-111`
  - Critério de pronto: Cobre envio de e-mail, ocultação de `token` com `DEBUG=False`, consumo único com gravação de IP/UA, HTTP 409 no reuso, HTTP 410 após 15 min e HTTP 404 para token/e-mail inválido. 🟡
- [ ] **TT-05 — Testes de RBAC em `/me/` e `/users/` (`GET` e `POST`)**
  - Origem no legado: `backend/tests/test_clientes_e_usuarios.py`, `backend/apps/accounts/views.py:26-44`
  - Critério de pronto: `POST /users/` retorna 201 para `EMPRESA_ADMIN` e 403 para `EMPRESA_TECNICO`/`CLIENTE_GERENTE`/`CLIENTE_ANALISTA`; `GET /me/` e `GET /users/` retornam 401 para anônimos. 🟢

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migrations iniciais do módulo `accounts`**
  - Origem no legado: `backend/apps/accounts/migrations/0001_initial.py`, `0002_passwordlesslogintoken.py`, `0003_user_avatar_url.py`, `0004_alter_user_role.py`
  - Critério de pronto: Tabelas `shm_user` e `shm_passwordless_login_token` criadas com todos os índices e escolhas de `UserRole` sincronizadas antes de qualquer migration de outros apps que referenciam `AUTH_USER_MODEL`. 🟢
- [ ] **TM-02 — Configurar tabelas de `rest_framework_simplejwt.token_blacklist`**
  - Origem no legado: `backend/config/settings.py:42, 204`
  - Critério de pronto: Migrations do `token_blacklist` aplicadas para suportar `BLACKLIST_AFTER_ROTATION=True`. 🟢

## Ordem Sugerida
1. **T-02** e **T-01** primeiro (requer modelo `clientes.Cliente` disponível antes das migrations iniciais, ou criação em conjunto na ordem Django `AUTH_USER_MODEL`).
2. **T-03** e **TM-01** / **TM-02** na sequência para consolidar o schema.
3. **T-04** → **T-05**, **T-06**, **T-07** (camada de serialização e serviços).
4. **T-08** e **T-09** (camada HTTP e Admin), seguidos por **TT-01..TT-05**.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢)
- **Isolamento multi-tenant em `GET /api/v1/auth/users/` (`questions.md#pergunta-1`, 2026-12-16):** `GET /api/v1/auth/users/` deve filtrar resultados por `request.user.cliente` quando o solicitante for usuário de cliente (ou restringir listagem global a `IsEmpresaUser`). 🟢
- **Validação de `is_active`, UUID e lock transacional no Magic Link (`questions.md#pergunta-2`, 2026-12-16):** `AuthService.verificar_magic_login` deve bloquear `user.is_active=False` no consumo, retornar HTTP 404 para UUID malformado e usar `transaction.atomic()` + `select_for_update()` contra duplo consumo concorrente. 🟢
