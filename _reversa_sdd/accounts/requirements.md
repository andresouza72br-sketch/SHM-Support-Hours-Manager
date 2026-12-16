# Módulo `accounts` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `accounts` é responsável pela identidade, autenticação multi-modal e modelo de controle de acesso baseado em papéis (RBAC) do **SHM — Support Hours Manager** (`backend/apps/accounts/`). 🟢  
Centraliza o modelo customizado de usuário (`AUTH_USER_MODEL = "accounts.User"`), emissão/rotação de tokens JWT via SimpleJWT, login corporativo B2B via Google OAuth2, login sem senha via Magic Link de uso único e gestão do perfil autenticado e de usuários da plataforma. 🟢

## Responsabilidades
- Definir o modelo customizado de usuário (`User`) estendendo `AbstractUser`, com papel (`UserRole`), vínculo opcional a `clientes.Cliente`, telefone e avatar (`backend/apps/accounts/models.py:13-51`). 🟢
- Prover autenticação por usuário/senha com emissão e rotação de pares JWT (`access` + `refresh`) e invalidação por blacklist após rotação (`backend/apps/accounts/urls.py:12-13`, `backend/config/settings.py:200-206`). 🟢
- Validar credenciais Google OAuth2 (ID Token ou Access Token de fallback) aplicando regra B2B estrita sem auto-cadastro, sincronizando perfil e emitindo JWT (`backend/apps/accounts/services.py:23-116`). 🟢
- Gerar e validar tokens de acesso sem senha (`PasswordlessLoginToken`) com validade de 15 minutos, disparo de e-mail transacional HTML/texto e auditoria de consumo (`usado_em`, `ip_origem`, `user_agent`) (`backend/apps/accounts/services.py:119-213`). 🟢
- Expor endpoint do usuário autenticado (`/api/v1/auth/me/`) e listagem/criação de usuários (`/api/v1/auth/users/`) com restrição administrativa na criação (`backend/apps/accounts/views.py:26-44`). 🟢

## Regras de Negócio
- **RN-ACC-01 — Quatro papéis exclusivos no sistema (`UserRole`):** Todo usuário possui um único `role` dentre `EMPRESA_ADMIN` ("Empresa — Gerente"), `EMPRESA_TECNICO` ("Empresa — Analista"), `CLIENTE_GERENTE` ("Cliente — Gerente", valor padrão) e `CLIENTE_ANALISTA` ("Cliente — Analista") (`backend/apps/accounts/models.py:7-20`). 🟢
- **RN-ACC-02 — Propriedades derivadas de autorização:** `is_empresa` é verdadeiro para `EMPRESA_ADMIN`, `EMPRESA_TECNICO` ou `is_superuser`; `is_cliente` é verdadeiro para `CLIENTE_GERENTE` ou `CLIENTE_ANALISTA`; `can_approve_cycles` é verdadeiro apenas para `CLIENTE_GERENTE` ou `is_superuser` (`backend/apps/accounts/models.py:41-51`). 🟢
- **RN-ACC-03 — Bloqueio B2B no login Google (sem auto-provisionamento):** Contas Google com e-mail verificado só autenticam se já existir um `User` cadastrado com `email__iexact` e `is_active=True`; caso contrário, retorna HTTP 403 com código `user_not_found` ou `user_inactive` (`backend/apps/accounts/services.py:79-92`). 🟢
- **RN-ACC-04 — Verificação obrigatória de e-mail no Google OAuth2:** O atributo `email_verified` deve ser booleano `True` ou string `"true"`/`"1"`, caso contrário a autenticação é rejeitada com HTTP 400 (`backend/apps/accounts/services.py:67-77`). 🟢
- **RN-ACC-05 — Sincronização seletiva de perfil Google:** No login Google bem-sucedido, `avatar_url` é sempre atualizado quando `picture` difere do atual, enquanto `first_name` e `last_name` só são preenchidos se estiverem vazios (`backend/apps/accounts/services.py:98-109`). 🟢
- **RN-ACC-06 — Validade e uso único do Magic Link:** Tokens `PasswordlessLoginToken` expiram em `MAGIC_LOGIN_EXPIRATION_MINUTES = 15` minutos; tentativas de reutilização retornam HTTP 409 e tokens expirados retornam HTTP 410 (`backend/apps/accounts/services.py:19, 130, 191-196`). 🟢
- **RN-ACC-07 — Solicitação de Magic Link exige usuário ativo:** Apenas usuários com `email__iexact` cadastrado e `is_active=True` recebem token; e-mail inexistente ou usuário inativo resulta em HTTP 404 (`backend/apps/accounts/services.py:126-128`). 🟢
- **RN-ACC-08 — Criação de usuários restrita a administradores da empresa:** `POST /api/v1/auth/users/` exige permissão `IsEmpresaAdmin` (`role == "EMPRESA_ADMIN"` ou `is_superuser` ou `is_staff`) e senha mínima de 6 caracteres (`backend/apps/accounts/views.py:41-44`, `backend/apps/accounts/serializers.py:38`, `backend/apps/core/permissions.py:3-8`). 🟢
- **RN-ACC-09 — Rotação e blacklist de Refresh Tokens:** Tokens JWT possuem validade de 60 minutos (`access`) e 7 dias (`refresh`), com `ROTATE_REFRESH_TOKENS=True` e `BLACKLIST_AFTER_ROTATION=True` (`backend/config/settings.py:200-206`). 🟢
- **RN-ACC-10 — Revalidação de usuário ativo, UUID válido e lock transacional no Magic Link:** `AuthService.verificar_magic_login` (que no código legado atual de `backend/apps/accounts/services.py:179-213` não revalida `user.is_active`, não valida UUID malformado antes da query — resultando em HTTP 400 — e não usa `transaction.atomic()`/`select_for_update()`) **deve exigir** na spec alvo: (1) bloqueio explícito para `user.is_active=False` no consumo, (2) retorno HTTP 404 para UUID malformado e (3) execução dentro de `transaction.atomic()` com `select_for_update()` contra uso concorrente. 🟢 *Validado pelo usuário em `_reversa_sdd/questions.md#pergunta-2` (2026-12-16).*
- **RN-ACC-11 — Isolamento multi-tenant em `GET /api/v1/auth/users/`:** A listagem de usuários **deve exigir** isolamento multi-tenant, filtrando por `request.user.cliente` quando o solicitante for usuário de cliente (ou restringindo listagem global a `IsEmpresaUser`), substituindo o comportamento legado de listagem irrestrita em `backend/apps/accounts/views.py:34`. 🟢 *Validado pelo usuário em `_reversa_sdd/questions.md#pergunta-1` (2026-12-16).*

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Autenticação por credenciais (`username`/`password`) e renovação de sessão via JWT (`POST /api/v1/auth/token/` e `POST /api/v1/auth/token/refresh/`). 🟢 | Must | Retorna par `access` (60m) e `refresh` (7d); refresh rotacionado invalida o token anterior na blacklist. |
| RF-02 | Autenticação B2B via Google OAuth2 (`POST /api/v1/auth/google/`) validando ID Token ou Access Token de fallback (`userinfo`) e bloqueando e-mails não pré-cadastrados ou inativos. 🟢 | Must | HTTP 200 com `access`, `refresh` e `user` para cadastrados ativos; HTTP 403 (`user_not_found`/`user_inactive`) ou HTTP 400 para token/e-mail inválido. |
| RF-03 | Sincronização automática de `avatar_url`, `first_name` e `last_name` a partir dos metadados do Google quando aplicável. 🟢 | Should | `avatar_url` atualizado quando alterado; `first_name`/`last_name` gravados apenas se vazios. |
| RF-04 | Solicitação de login sem senha via Magic Link (`POST /api/v1/auth/magic-link/request/`), gerando UUID com expiração de 15 min e enviando e-mail HTML/texto com link `{FRONTEND_URL}/magic-link/{token}`. 🟢 | Must | HTTP 200 com `detail`, `expira_em` (e `token` apenas quando `DEBUG=True`); HTTP 404 para e-mail ausente/inativo; HTTP 400 para e-mail vazio. |
| RF-05 | Validação e consumo de Magic Link (`POST /api/v1/auth/magic-link/verify/`), gravando `usado=True`, `usado_em`, `ip_origem` e `user_agent` e emitindo par JWT. 🟢 | Must | HTTP 200 com `access`, `refresh`, `user`, `metodo` e `ip_origem`; HTTP 409 se já usado; HTTP 410 se expirado; HTTP 404 se inexistente. |
| RF-06 | Consulta do perfil do usuário autenticado (`GET /api/v1/auth/me/`). 🟢 | Must | HTTP 200 com `UserSerializer` contendo flags `is_empresa`, `is_cliente`, `can_approve_cycles` e `cliente_nome`. |
| RF-07 | Listagem de usuários cadastrados (`GET /api/v1/auth/users/`) ordenada por `first_name`, `username` com `select_related("cliente")` e isolamento multi-tenant. 🟢 | Should | HTTP 200 paginado (padrão DRF `PAGE_SIZE=20`): usuários de cliente visualizam apenas usuários do próprio `request.user.cliente` (listagem global restrita a `IsEmpresaUser`); HTTP 401 se anônimo. *(Validado em `questions.md#pergunta-1`, 2026-12-16.)* |
| RF-08 | Criação de novos usuários (`POST /api/v1/auth/users/`) com hash seguro de senha (`set_password`). 🟢 | Must | HTTP 201 com `UserCreateSerializer` (sem expor `password`) para `IsEmpresaAdmin`; HTTP 403 para demais papéis. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Tokens JWT via header `Authorization: Bearer <token>`, validade curta do `access` (60 min) e rotação com blacklist no `refresh` (7 dias). | `backend/config/settings.py:200-206` | 🟢 |
| Segurança | Endpoints de solicitação e verificação de Magic Link desabilitam autenticação prévia (`authentication_classes = []`) para evitar rejeição de JWT expirado no cliente. | `backend/apps/accounts/views.py:77, 93` | 🟢 |
| Segurança | Exposição do UUID do Magic Link na resposta HTTP restrita exclusivamente ao modo `settings.DEBUG = True` (`None` em produção). | `backend/apps/accounts/views.py:88` | 🟢 |
| Segurança | Simulação `dev_simulated_token:` para login Google aceita somente quando `settings.DEBUG = True`. | `backend/apps/accounts/services.py:31` | 🟢 |
| Segurança | Auditoria forense de login passwordless registrando IP real (`X-Forwarded-For` ou `REMOTE_ADDR`) e `User-Agent`. | `backend/apps/accounts/views.py:98-99`, `backend/apps/core/utils.py:1-20` | 🟢 |
| Segurança | Senhas de criação de usuário exigem mínimo de 6 caracteres e são armazenadas com hashing PBKDF2/Django via `set_password()`. | `backend/apps/accounts/serializers.py:38, 57` | 🟢 |
| Performance / Rede | Fallback OAuth2 `userinfo` impõe timeout explícito de 10 segundos na chamada HTTP externa ao Google. | `backend/apps/accounts/services.py:57` | 🟢 |
| Performance | Listagem de usuários usa `select_related("cliente")` para evitar consultas N+1 na serialização de `cliente_nome`. | `backend/apps/accounts/views.py:34` | 🟢 |
| Disponibilidade / Resiliência | Falha de envio SMTP no Magic Link é capturada em bloco `try/except` com `fail_silently=True` e registrada em log sem derrubar a requisição HTTP. | `backend/apps/accounts/services.py:171-174` | 🟡 |

> Inferido a partir do código. Validar com equipe de operações e segurança.

## Critérios de Aceitação

```gherkin
# Fluxo 1: Autenticação Google OAuth2 (Sucesso e Bloqueio B2B)
Dado que existe um usuário ativo "admin@shm.local" com papel "EMPRESA_ADMIN" cadastrado no SHM
Quando o cliente envia POST /api/v1/auth/google/ com um ID Token Google válido e email_verified=true
Então a API retorna HTTP 200 com tokens "access" e "refresh" e objeto "user" atualizado com "avatar_url"

Dado que o e-mail "estranho@gmail.com" possui conta Google válida mas não está cadastrado no SHM
Quando o cliente envia POST /api/v1/auth/google/ com esse credential
Então a API retorna HTTP 403 com code="user_not_found" e não cria usuário novo

Dado que o usuário "inativo@empresa.com" está cadastrado com is_active=false
Quando o cliente envia POST /api/v1/auth/google/ com credencial válida desse e-mail
Então a API retorna HTTP 403 com code="user_inactive"

# Fluxo 2: Renovação e Blacklist de Refresh Token
Dado um refresh token válido emitido para o usuário autenticado
Quando o cliente envia POST /api/v1/auth/token/refresh/ com esse refresh token
Então a API retorna HTTP 200 com novo par "access" e "refresh" e bloqueia reutilização posterior do refresh anterior com HTTP 401

# Fluxo 3: Magic Link (Solicitação e Consumo)
Dado um usuário ativo cadastrado com o e-mail "cliente@empresa.com"
Quando é enviado POST /api/v1/auth/magic-link/request/ com {"email": "cliente@empresa.com"}
Então a API cria um PasswordlessLoginToken válido por 15 minutos, envia e-mail transacional e retorna HTTP 200

Dado um PasswordlessLoginToken válido, não usado e dentro dos 15 minutos
Quando é enviado POST /api/v1/auth/magic-link/verify/ com {"token": "<uuid>"}
Então a API marca usado=true, grava usado_em, ip_origem e user_agent, e retorna HTTP 200 com JWT

Dado um PasswordlessLoginToken já consumido (usado=true)
Quando é enviado POST /api/v1/auth/magic-link/verify/ novamente com o mesmo token
Então a API retorna HTTP 409 informando a data de utilização anterior

Dado um PasswordlessLoginToken com expira_em no passado
Quando é enviado POST /api/v1/auth/magic-link/verify/ com esse token
Então a API retorna HTTP 410 informando expiração

# Fluxo 4: Gestão de Usuários e Perfil
Dado um usuário autenticado com papel diferente de EMPRESA_ADMIN (e não staff/superuser)
Quando envia POST /api/v1/auth/users/ com dados válidos de novo usuário
Então a API bloqueia a criação com HTTP 403 Forbidden
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 (Login/Refresh JWT) | Must | Mecanismo primário de sessão usado por toda a SPA e todas as APIs protegidas. 🟢 |
| RF-02 (Google OAuth2 B2B) | Must | Fluxo principal de acesso corporativo com trava B2B e suite dedicada em `test_google_auth.py`. 🟢 |
| RF-04 e RF-05 (Magic Link Request/Verify) | Must | Alternativa passwordless sem atrito para clientes e usuários sem senha memorizada. 🟢 |
| RF-06 (`GET /me/`) e RF-08 (`POST /users/`) | Must | Bootstrap da sessão na SPA e provisionamento de contas administrativas/clientes. 🟢 |
| RF-03 (Sync de avatar/nome Google) | Should | Enriquecimento automático de perfil; falha ou ausência de `picture` não impede login. 🟢 |
| RF-07 (`GET /users/`) | Should | Necessário para seleção de usuários em telas de gestão; isolamento multi-tenant obrigatório por `request.user.cliente` (`questions.md#pergunta-1`). 🟢 |

> Prioridade inferida por frequência de chamada, papel na cadeia de dependências e cobertura de testes.

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/accounts/models.py` | `UserRole`, `User`, `PasswordlessLoginToken` | 🟢 |
| `backend/apps/accounts/services.py` | `AuthService.autenticar_google`, `solicitar_magic_login`, `verificar_magic_login` | 🟢 |
| `backend/apps/accounts/views.py` | `MeView`, `UserListCreateView`, `GoogleAuthView`, `PasswordlessRequestView`, `PasswordlessVerifyView` | 🟢 |
| `backend/apps/accounts/serializers.py` | `UserSerializer`, `UserCreateSerializer`, `GoogleAuthSerializer` | 🟢 |
| `backend/apps/accounts/urls.py` | Rotas `/api/v1/auth/*` (SimpleJWT + views de `accounts`) | 🟢 |
| `backend/apps/accounts/admin.py` | `UserAdmin` | 🟢 |
| `backend/apps/core/permissions.py` | `IsEmpresaAdmin` | 🟢 |
| `backend/apps/core/utils.py` | `get_client_ip`, `get_client_user_agent` | 🟢 |
| `backend/config/settings.py` | `AUTH_USER_MODEL`, `SIMPLE_JWT`, `GOOGLE_CLIENT_ID`, `FRONTEND_URL` | 🟢 |
