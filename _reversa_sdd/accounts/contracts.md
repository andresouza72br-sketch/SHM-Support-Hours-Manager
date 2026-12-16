# Módulo `accounts` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/auth/` (`backend/config/urls.py:34`) 🟢
- **Autenticação padrão:** Header `Authorization: Bearer <access_token>` (`SIMPLE_JWT["AUTH_HEADER_TYPES"] = ("Bearer",)` em `backend/config/settings.py:205`) 🟢
- **Formato:** `application/json` (UTF-8) 🟢

---

## 2. Endpoints HTTP

### 2.1 `POST /api/v1/auth/token/`
Autenticação padrão por usuário e senha via `rest_framework_simplejwt.views.TokenObtainPairView` (`urls.py:12`). 🟢

- **Permissão:** `AllowAny` 🟢
- **Request JSON:**
  ```json
  {
    "username": "string (obrigatório)",
    "password": "string (obrigatório)"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "refresh": "string (JWT, validade 7 dias)",
    "access": "string (JWT, validade 60 minutos)"
  }
  ```
- **Erros:** `400 Bad Request` (campos obrigatórios ausentes), `401 Unauthorized` (`No active account found with the given credentials`). 🟢

---

### 2.2 `POST /api/v1/auth/token/refresh/`
Rotação de Refresh Token com blacklist do token anterior via `TokenRefreshView` (`urls.py:13`, `settings.py:203-204`). 🟢

- **Permissão:** `AllowAny` 🟢
- **Request JSON:**
  ```json
  {
    "refresh": "string (JWT refresh válido)"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "access": "string (novo JWT access, 60 min)",
    "refresh": "string (novo JWT refresh rotacionado, 7 dias)"
  }
  ```
- **Erros:** `400 Bad Request` (`refresh` ausente), `401 Unauthorized` (token expirado, inválido ou já blacklisted após rotação anterior — validado em `test_google_auth.py:136-137`). 🟢

---

### 2.3 `POST /api/v1/auth/google/`
Autenticação corporativa B2B via Google OAuth2 (`GoogleAuthView` → `AuthService.autenticar_google`, `views.py:46-74`, `services.py:23-116`). 🟢

- **Permissão:** `AllowAny` 🟢
- **Request JSON (`GoogleAuthSerializer`):**
  ```json
  {
    "credential": "string (ID Token JWT do Google Identity Services, OAuth2 Access Token ou 'dev_simulated_token:<email>' se DEBUG=True)"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "access": "string (JWT)",
    "refresh": "string (JWT)",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@shm.local",
      "first_name": "Carlos",
      "last_name": "Diretor",
      "avatar_url": "https://lh3.googleusercontent.com/...",
      "role": "EMPRESA_ADMIN",
      "role_display": "Empresa — Gerente",
      "telefone": null,
      "cliente": null,
      "cliente_nome": null,
      "is_staff": true,
      "is_superuser": true,
      "is_active": true,
      "can_approve_cycles": true,
      "is_empresa": true,
      "is_cliente": false
    }
  }
  ```
- **Erros:**
  - `400 Bad Request`: `credential` ausente (`serializer.errors`); credencial inválida/expirada (`{"detail": "Credencial do Google inválida ou expirada: ..."}`); e-mail ausente no payload Google; `email_verified` falso (`{"detail": "O endereço de e-mail da conta Google não está verificado."}`). 🟢
  - `403 Forbidden` (e-mail não cadastrado): `{"detail": "...", "email": "<email>", "code": "user_not_found"}`. 🟢
  - `403 Forbidden` (usuário inativo): `{"detail": "Este usuário encontra-se inativo no sistema SHM. Contate o suporte.", "code": "user_inactive"}`. 🟢
  - `500 Internal Server Error`: `google-auth` não instalada (`GOOGLE_AUTH_AVAILABLE=False`). 🟢

---

### 2.4 `POST /api/v1/auth/magic-link/request/`
Solicitação de link de login sem senha (`PasswordlessRequestView` → `AuthService.solicitar_magic_login`, `views.py:76-90`, `services.py:119-176`). 🟢

- **Autenticação/Permissão:** `authentication_classes = []`, `permission_classes = [AllowAny]` 🟢
- **Request JSON:**
  ```json
  {
    "email": "string (e-mail cadastrado e ativo)"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "detail": "Link seguro de acesso emitido com sucesso (validade: 15 minutos).",
    "token": "uuid | null (exposto apenas se settings.DEBUG=True)",
    "expira_em": "2026-12-15T21:55:00.000000+00:00"
  }
  ```
- **Erros:**
  - `400 Bad Request`: `{"detail": "Informe o endereço de e-mail."}` (`email` vazio após `.strip()`). 🟢
  - `404 Not Found`: `{"detail": "O e-mail '<email>' não está cadastrado na plataforma SHM."}` (também retornado se `is_active=False`). 🟢

---

### 2.5 `POST /api/v1/auth/magic-link/verify/`
Consumo do Magic Link e emissão de sessão JWT (`PasswordlessVerifyView` → `AuthService.verificar_magic_login`, `views.py:92-111`, `services.py:179-213`). 🟢

- **Autenticação/Permissão:** `authentication_classes = []`, `permission_classes = [AllowAny]` 🟢
- **Request JSON:**
  ```json
  {
    "token": "uuid (string)"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "access": "string (JWT)",
    "refresh": "string (JWT)",
    "user": { "...UserSerializer..." },
    "metodo": "MAGIC_LINK_PASSWORDLESS",
    "ip_origem": "127.0.0.1"
  }
  ```
- **Erros:**
  - `400 Bad Request`: `{"detail": "Token não informado."}` (quando `token` é falsy/ausente). 🟢
  - `404 Not Found`: `{"detail": "Token inválido ou não encontrado."}`. 🟢
  - `409 Conflict`: `{"detail": "Este link seguro de login já foi utilizado em DD/MM/YYYY às HH:MM."}`. 🟢
  - `410 Gone`: `{"detail": "Este link de login expirou (validade de 15 minutos). Solicite um novo link."}`. 🟢

---

### 2.6 `GET /api/v1/auth/me/`
Retorna os dados do usuário autenticado (`MeView`, `views.py:26-31`). 🟢

- **Permissão:** `IsAuthenticated` 🟢
- **Response `200 OK`:** Objeto `UserSerializer` (conforme item `user` em 2.3). 🟢
- **Erros:** `401 Unauthorized` quando sem token válido. 🟢

---

### 2.7 `GET /api/v1/auth/users/` e `POST /api/v1/auth/users/`
Listagem e criação de usuários (`UserListCreateView`, `views.py:33-44`). 🟢

- **Permissão:**
  - `GET`: `IsAuthenticated` 🟢
  - `POST`: `IsEmpresaAdmin` (`role == "EMPRESA_ADMIN"` ou `is_superuser` ou `is_staff`) 🟢
- **`GET` Response `200 OK`:** Paginação padrão DRF (`PAGE_SIZE = 20`, `settings.py:195`) contendo array `results` de `UserSerializer`, ordenado por `first_name, username`. 🟢
- **`POST` Request JSON (`UserCreateSerializer`, `serializers.py:37-59`):**
  ```json
  {
    "username": "string (obrigatório, único)",
    "email": "string (opcional no serializer DRF, recomendado único no uso B2B)",
    "first_name": "string (opcional)",
    "last_name": "string (opcional)",
    "password": "string (obrigatório, write_only, min_length=6)",
    "role": "EMPRESA_ADMIN | EMPRESA_TECNICO | CLIENTE_GERENTE | CLIENTE_ANALISTA",
    "telefone": "string | null (opcional)",
    "cliente": "integer (PK de Cliente) | null (opcional)"
  }
  ```
- **`POST` Response `201 Created`:** Objeto criado serializado via `UserCreateSerializer` (`id`, `username`, `email`, `first_name`, `last_name`, `role`, `telefone`, `cliente` — sem `password`). 🟢
- **Erros:** `400 Bad Request` (validação), `401 Unauthorized` (anônimo), `403 Forbidden` (`POST` por não-`IsEmpresaAdmin`). 🟢

---

## 3. Contratos de Integração Externa

| Integração | Direção | Contrato / Endpoint | Timeout / Resiliência | Evidência |
|------------|---------|---------------------|-----------------------|-----------|
| Google Identity (`google-auth`) | Saída (SDK) | `id_token.verify_oauth2_token(credential, Request(), GOOGLE_CLIENT_ID)` | Fallback para `userinfo` em qualquer exceção | `services.py:45-50` 🟢 |
| Google OAuth2 UserInfo | Saída (HTTPS) | `GET https://www.googleapis.com/oauth2/v3/userinfo` (`Authorization: Bearer <credential>`) | `timeout=10`s; exceção silenciada retorna 400 genérico | `services.py:54-65` 🟢 |
| SMTP / E-mail Transacional | Saída (SMTP) | `EmailMultiAlternatives` com assunto `[SHM] Link de Acesso Seguro ao SHM` e link `{FRONTEND_URL}/magic-link/{token}` | `fail_silently=True` + bloco `try/except` com log de erro | `services.py:141-174` 🟢 |
