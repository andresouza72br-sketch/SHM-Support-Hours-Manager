# Mapeamento do Legado — Módulo `accounts`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/accounts/models.py` | 1–74 | `UserRole` (L7–11), `User` (L13–51), `PasswordlessLoginToken` (L53–74) |
| `backend/apps/accounts/services.py` | 1–213 | `MAGIC_LOGIN_EXPIRATION_MINUTES` (L19), `AuthService.autenticar_google` (L23–116), `solicitar_magic_login` (L119–176), `verificar_magic_login` (L179–213) |
| `backend/apps/accounts/views.py` | 1–111 | `MeView` (L26–31), `UserListCreateView` (L33–44), `GoogleAuthView` (L46–74), `PasswordlessRequestView` (L76–90), `PasswordlessVerifyView` (L92–111) |
| `backend/apps/accounts/serializers.py` | 1–66 | `UserSerializer` (L4–35), `UserCreateSerializer` (L37–59), `GoogleAuthSerializer` (L62–66) |
| `backend/apps/accounts/urls.py` | 1–19 | Rotas `/api/v1/auth/` (`token/`, `token/refresh/`, `google/`, `magic-link/request/`, `magic-link/verify/`, `me/`, `users/`) |
| `backend/apps/accounts/admin.py` | 1–15 | `UserAdmin` customizado com fieldset `"Perfil SHM"` (`role`, `telefone`, `cliente`) |
| `backend/apps/accounts/apps.py` | 1–5 | `AccountsConfig` |
