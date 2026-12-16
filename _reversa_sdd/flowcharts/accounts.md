# Fluxograma Geral — Módulo `accounts`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/accounts/views.py`, `services.py`, `urls.py`)

```mermaid
flowchart TD
    A["Cliente / SPA envia requisição para /api/v1/auth/"] --> B{"Qual endpoint?"}

    B -->|"POST token/ ou token/refresh/"| C["SimpleJWT TokenObtainPairView / TokenRefreshView"]
    C --> D["Emite ou rotaciona Access 60m + Refresh 7d com Blacklist"]

    B -->|"POST google/"| E["GoogleAuthView -> AuthService.autenticar_google"]
    E --> F{"E-mail verificado, cadastrado e ativo?"}
    F -->|"Não"| G["Retorna 400 ou 403 user_not_found / user_inactive"]
    F -->|"Sim"| H["Sincroniza avatar e nome se vazio + emite JWT"]

    B -->|"POST magic-link/request/"| I["PasswordlessRequestView -> solicitar_magic_login"]
    I --> J{"Usuário ativo encontrado?"}
    J -->|"Não"| K["Retorna 404"]
    J -->|"Sim"| L["Cria PasswordlessLoginToken 15 min + envia e-mail HTML"]

    B -->|"POST magic-link/verify/"| M["PasswordlessVerifyView -> verificar_magic_login"]
    M --> N{"Token válido, não usado e não expirado?"}
    N -->|"Não"| O["Retorna 400, 404, 409 ou 410"]
    N -->|"Sim"| P["Marca usado=True, grava IP/UA + emite JWT"]

    B -->|"GET me/ ou GET/POST users/"| Q{"Permissão RBAC"}
    Q -->|"GET me/ ou GET users/"| R["Exige IsAuthenticated"]
    Q -->|"POST users/"| S["Exige IsEmpresaAdmin -> UserCreateSerializer"]
```
