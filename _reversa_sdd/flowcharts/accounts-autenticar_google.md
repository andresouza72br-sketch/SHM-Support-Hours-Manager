# Fluxograma por Função — `AuthService.autenticar_google`

> Arquivo: `backend/apps/accounts/services.py:23-116`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["autenticar_google(credential, client_id)"] --> B{"settings.DEBUG e prefixo dev_simulated_token:?"}
    B -->|"Sim"| C["Monta idinfo simulado com email_verified=True"]
    B -->|"Não"| D{"google-auth disponível?"}
    D -->|"Não"| E["Retorna 500 biblioteca não instalada"]
    D -->|"Sim"| F["id_token.verify_oauth2_token(credential, client_id)"]
    F -->|"Sucesso"| H["Extrai email e email_verified"]
    F -->|"Exceção"| G["Fallback GET googleapis.com/oauth2/v3/userinfo com Bearer"]
    G -->|"HTTP 200"| H
    G -->|"Falha"| I["Retorna 400 Credencial Google inválida ou expirada"]

    C --> H
    H --> J{"email presente e email_verified verdadeiro?"}
    J -->|"Não"| K["Retorna 400 e-mail ausente ou não verificado"]
    J -->|"Sim"| L["Busca User.objects.filter(email__iexact=email_clean).first()"]
    L --> M{"Usuário encontrado?"}
    M -->|"Não"| N["Retorna 403 code: user_not_found"]
    M -->|"Sim"| O{"user.is_active?"}
    O -->|"Não"| P["Retorna 403 code: user_inactive"]
    O -->|"Sim"| Q["Atualiza avatar_url se mudou e first_name/last_name se vazios"]
    Q --> R["RefreshToken.for_user(user) -> retorna 200 access, refresh, user"]
```
