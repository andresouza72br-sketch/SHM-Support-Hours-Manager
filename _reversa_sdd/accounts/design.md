# Módulo `accounts` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/auth/`)
Mapeados em `backend/config/urls.py:34` → `backend/apps/accounts/urls.py:11-19`. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| POST | `/api/v1/auth/token/` | `{username, password}` | `{access, refresh}` | 200, 400, 401 | `AllowAny` (SimpleJWT) 🟢 |
| POST | `/api/v1/auth/token/refresh/` | `{refresh}` | `{access, refresh}` | 200, 400, 401 | `AllowAny` (SimpleJWT) 🟢 |
| POST | `/api/v1/auth/google/` | `GoogleAuthSerializer` (`{credential}`) | `{access, refresh, user}` | 200, 400, 403, 500 | `AllowAny` 🟢 |
| POST | `/api/v1/auth/magic-link/request/` | `{email}` | `{detail, token, expira_em}` | 200, 400, 404 | `AllowAny` (`auth=[]`) 🟢 |
| POST | `/api/v1/auth/magic-link/verify/` | `{token}` | `{access, refresh, user, metodo, ip_origem}` | 200, 400, 404, 409, 410 | `AllowAny` (`auth=[]`) 🟢 |
| GET | `/api/v1/auth/me/` | — | `UserSerializer` | 200, 401 | `IsAuthenticated` 🟢 |
| GET | `/api/v1/auth/users/` | Query params de paginação (`page`) | Lista paginada `UserSerializer` | 200, 401 | `IsAuthenticated` + filtro multi-tenant (`request.user.cliente` para clientes; global para `IsEmpresaUser`) (`questions.md#pergunta-1`) 🟢 |
| POST | `/api/v1/auth/users/` | `UserCreateSerializer` | `UserCreateSerializer` (sem `password`) | 201, 400, 401, 403 | `IsEmpresaAdmin` 🟢 |

### Classes e Funções Principais

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `User.is_empresa` | `(self) -> bool` | `bool` | `role in (EMPRESA_ADMIN, EMPRESA_TECNICO) or is_superuser` (`models.py:41-43`) 🟢 |
| `User.is_cliente` | `(self) -> bool` | `bool` | `role in (CLIENTE_GERENTE, CLIENTE_ANALISTA)` (`models.py:45-47`) 🟢 |
| `User.can_approve_cycles` | `(self) -> bool` | `bool` | `role == CLIENTE_GERENTE or is_superuser` (`models.py:49-51`) 🟢 |
| `PasswordlessLoginToken.esta_expirado` | `(self) -> bool` | `bool` | `timezone.now() > self.expira_em` (`models.py:70-71`) 🟢 |
| `AuthService.autenticar_google` | `(credential: str, client_id: str = None)` | `tuple[dict \| None, int, dict]` | Valida Google token, aplica trava B2B, sync perfil e emite JWT (`services.py:23-116`) 🟢 |
| `AuthService.solicitar_magic_login` | `(email: str)` | `tuple[PasswordlessLoginToken \| None, int, dict]` | Gera token 15 min e dispara e-mail multipart (`services.py:119-176`) 🟢 |
| `AuthService.verificar_magic_login` | `(token_str: str, ip: str = None, user_agent: str = None)` | `tuple[dict \| None, int, dict]` | Valida uso único/expiração, grava IP/UA e emite JWT (`services.py:179-213`) 🟢 |
| `UserCreateSerializer.create` | `(self, validated_data)` | `User` | Extrai `password`, instancia `User`, chama `set_password()` e salva (`serializers.py:54-59`) 🟢 |

## Fluxo Principal

### 1. Autenticação Google OAuth2 (`GoogleAuthView` → `AuthService.autenticar_google`)
1. `GoogleAuthView.post` valida `credential` via `GoogleAuthSerializer` (`views.py:55-58`) e lê `settings.GOOGLE_CLIENT_ID` (`views.py:61`). 🟢
2. `AuthService.autenticar_google` verifica a credencial via `id_token.verify_oauth2_token(credential, google_requests.Request(), client_id)` (`services.py:45-49`). 🟢
3. Extrai `email` e `email_verified`, exigindo ambos presentes e `email_verified` verdadeiro (`True`, `"true"` ou `"1"`) (`services.py:67-77`). 🟢
4. Consulta `User.objects.filter(email__iexact=email_clean).first()`; exige que o usuário exista (`403 user_not_found`) e esteja com `is_active=True` (`403 user_inactive`) (`services.py:80-92`). 🟢
5. Sincroniza `avatar_url` (se diferente), `first_name` e `last_name` (apenas se vazios) via `save(update_fields=...)` (`services.py:98-109`). 🟢
6. Gera tokens com `RefreshToken.for_user(user)` e retorna HTTP 200 com `access`, `refresh` e `UserSerializer(user).data` (`services.py:111-116`, `views.py:67-74`). 🟢

### 2. Login sem Senha via Magic Link (`PasswordlessRequestView` + `PasswordlessVerifyView`)
1. `PasswordlessRequestView.post` recebe `email.strip()` e delega para `AuthService.solicitar_magic_login(email)` (`views.py:80-82`). 🟢
2. `AuthService.solicitar_magic_login` busca usuário ativo por `email__iexact`, cria `PasswordlessLoginToken` com `expira_em = now + 15 min` e `usado=False` (`services.py:126-135`). 🟢
3. Monta URL `{FRONTEND_URL}/magic-link/{token}`, renderiza template HTML via `renderizar_email_transacional` e envia `EmailMultiAlternatives` com `fail_silently=True` (`services.py:138-174`). 🟢
4. Ao receber o clique no frontend, `PasswordlessVerifyView.post` captura `token`, `ip = get_client_ip(request)` e `ua = get_client_user_agent(request)` e invoca `AuthService.verificar_magic_login` (`views.py:96-101`). 🟢
5. `AuthService.verificar_magic_login` localiza o token com `select_related("user")`, valida não usado (`409`) e não expirado (`410`), atualiza `usado=True`, `usado_em`, `ip_origem` e `user_agent`, e emite par JWT (`services.py:184-213`). 🟢

## Fluxos Alternativos
- **Simulação de token Google em desenvolvimento:** Quando `settings.DEBUG` é verdadeiro e `credential` inicia com `"dev_simulated_token:"`, a validação remota do Google é ignorada e um dicionário `idinfo` sintético é gerado com avatar DiceBear (`services.py:31-39`). 🟢
- **Fallback de ID Token para Access Token Google:** Se `verify_oauth2_token` lançar exceção, o serviço tenta consultar `https://www.googleapis.com/oauth2/v3/userinfo` usando `Authorization: Bearer <credential>` com `timeout=10` (`services.py:50-65`). 🟢
- **Dependência `google-auth` ausente:** Se o import de `google.oauth2.id_token` falhar na inicialização do módulo, `GOOGLE_AUTH_AVAILABLE = False` faz `autenticar_google` retornar HTTP 500 (`services.py:8-15, 41-42`). 🟢
- **Exposição controlada do token em DEBUG:** `PasswordlessRequestView` devolve o valor UUID em `"token"` quando `settings.DEBUG=True` para facilitar testes locais/automatizados, e `None` em produção (`views.py:88`). 🟢
- **Falha no envio de e-mail SMTP:** Exceções no envio de e-mail em `solicitar_magic_login` são logadas com `logger.error(..., exc_info=True)` e o método ainda retorna o `token_obj` com HTTP 200 (`services.py:173-176`). 🟢

## Dependências
- `apps.clientes.models.Cliente` — FK opcional `User.cliente` para vincular usuários externos ao seu tenant/cliente (`models.py:23-30`). 🟢
- `apps.notificacoes.email_templates.renderizar_email_transacional` — renderização do corpo HTML do e-mail de Magic Link (`services.py:139, 156`). 🟢
- `apps.core.permissions.IsEmpresaAdmin` — guarda de autorização para `POST /api/v1/auth/users/` (`views.py:21, 43`). 🟢
- `apps.core.utils` (`get_client_ip`, `get_client_user_agent`) — captura de metadados forenses na verificação do Magic Link (`views.py:22, 98-99`). 🟢
- `rest_framework_simplejwt` (`TokenObtainPairView`, `TokenRefreshView`, `RefreshToken`, `token_blacklist`) — emissão, rotação e revogação de JWT (`urls.py:2`, `services.py:5`, `settings.py:200-206`). 🟢
- `google-auth` (`google.oauth2.id_token`) e `requests` — verificação de credenciais Google OAuth2 (`services.py:9-10, 53`). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| `User` customizado via `AbstractUser` com `db_table="shm_user"` e FK única para `Cliente` | `backend/apps/accounts/models.py:13-33`, `settings.py:96` | 🟢 |
| Arquitetura B2B fechada sem auto-cadastro via Google OAuth2 (pré-provisionamento obrigatório — ADR-021) | `backend/apps/accounts/services.py:79-92` | 🟢 |
| Separação da regra de negócio em `AuthService` com retorno padronizado `(resultado, status_http, erro)` | `backend/apps/accounts/services.py:21-213` | 🟢 |
| Rotação automática de Refresh Token com blacklist imediata do token anterior (ADR-021) | `backend/config/settings.py:203-204`, `backend/tests/test_google_auth.py:122-141` | 🟢 |
| Magic Link sem senha com UUID aleatório, TTL de 15 min e registro de IP + User-Agent (ADR-003) | `backend/apps/accounts/models.py:53-74`, `services.py:19, 130-203` | 🟢 |
| `authentication_classes = []` explícito nas views públicas de Magic Link para ignorar header `Authorization` expirado | `backend/apps/accounts/views.py:77, 93` | 🟢 |
| Preservação de nome próprio já editado no SHM durante sincronização Google (`if given_name and not user.first_name`) | `backend/apps/accounts/services.py:102-107` | 🟢 |

## Estado Interno
- **Tabela `shm_user` (`User`):** Armazena credenciais Django (`username`, `password`, `email`, `first_name`, `last_name`, `is_active`, `is_staff`, `is_superuser`), `role` (indexado), `telefone`, `avatar_url` e `cliente_id` (FK `SET_NULL`) (`models.py:13-35`). 🟢
- **Tabela `shm_passwordless_login_token` (`PasswordlessLoginToken`):** Armazena ciclo de vida do token (`usado=False` → `usado=True`, `usado_em`, `ip_origem`, `user_agent`), ordenado por `-criado_em`, com índices em `token`, `expira_em` e `usado` (`models.py:53-68`). 🟢
- **Tabelas do `rest_framework_simplejwt.token_blacklist`:** Mantêm tokens emitidos e blacklisted após rotação (`backend/config/settings.py:45, 203-204`, com `rest_framework_simplejwt.token_blacklist`, `ROTATE_REFRESH_TOKENS = True` e `BLACKLIST_AFTER_ROTATION = True`). 🟢

## Observabilidade
- Logs estruturados textuais via `logging.getLogger(__name__)` apenas no envio de e-mail do Magic Link: `logger.info("[EMAIL ENVIADO] ...")` e `logger.error("[EMAIL ERRO] ...", exc_info=True)` (`services.py:17, 172-174`). 🟢
- Auditoria persistida em banco apenas para Magic Link (`usado_em`, `ip_origem`, `user_agent` em `PasswordlessLoginToken`); logins via `/token/` e `/google/` não geram log de auditoria dedicado em `accounts`. 🟢
- Nota técnica: `views.py:4-11, 16, 24` ainda mantém imports não utilizados (`id_token`, `RefreshToken`, `PasswordlessLoginToken`) e duplicação da constante `MAGIC_LOGIN_EXPIRATION_MINUTES = 15` após refatoração para `AuthService`. 🟢

## Riscos e Lacunas
- 🟢 **Filtro por tenant obrigatório em `GET /api/v1/auth/users/` (Validado em `_reversa_sdd/questions.md#pergunta-1`, 2026-12-16):** No código legado (`backend/apps/accounts/views.py:34, 41-44`), `UserListCreateView` usa `User.objects.select_related("cliente").all()`, permitindo leitura global para `IsAuthenticated`. Requisito-alvo confirmado: exigir isolamento multi-tenant filtrando por `request.user.cliente` para usuários de cliente (listagem global restrita a `IsEmpresaUser`).
- 🟢 **Segurança e concorrência na verificação do Magic Link (Validado em `_reversa_sdd/questions.md#pergunta-2`, 2026-12-16):** No legado (`backend/apps/accounts/services.py:179-213`), `verificar_magic_login` não checa `user.is_active`, não valida UUID malformado antes da query e não usa `transaction.atomic()`/`select_for_update()`. A especificação-alvo exige bloqueio explícito para `is_active=False` no consumo, retorno HTTP 404 para UUID malformado e lock transacional contra uso concorrente.
- 🟢 **Mock target desatualizado em testes:** `backend/tests/test_google_auth.py:40` faz `@patch("apps.accounts.views.id_token.verify_oauth2_token")`, o que funciona porque `backend/apps/accounts/views.py:5` ainda importa `id_token` (o mesmo objeto de módulo importado por `backend/apps/accounts/services.py:9`), criando acoplamento frágil entre testes e imports mortos da view.
- 🟢 **Configuração Admin incompleta:** `UserAdmin` não inclui `avatar_url` nos fieldsets, e `PasswordlessLoginToken` não possui `ModelAdmin` registrado (`backend/apps/accounts/admin.py:5-15`).
