# Fluxograma por Função — Magic Login (`solicitar_magic_login` e `verificar_magic_login`)

> Arquivo: `backend/apps/accounts/services.py:119-213`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    subgraph Solicitação["solicitar_magic_login(email)"]
        S1["Recebe e-mail normalizado"] --> S2{"E-mail informado?"}
        S2 -->|"Não"| S3["Retorna 400 Informe o e-mail"]
        S2 -->|"Sim"| S4["Busca User(email__iexact=email, is_active=True)"]
        S4 -->|"Não encontrado"| S5["Retorna 404 usuário não cadastrado"]
        S4 -->|"Encontrado"| S6["expira_em = now() + 15 min -> cria PasswordlessLoginToken"]
        S6 --> S7["Renderiza e-mail transacional com /magic-link/token e envia fail_silently=True"]
        S7 --> S8["Retorna 200; view oculta token se DEBUG=False"]
    end

    subgraph Verificação["verificar_magic_login(token_str, ip, user_agent)"]
        V1["Recebe token, IP e User-Agent"] --> V2{"token_str informado?"}
        V2 -->|"Não"| V3["Retorna 400 Token não informado"]
        V2 -->|"Sim"| V4["Busca PasswordlessLoginToken.select_related('user')"]
        V4 -->|"Não encontrado"| V5["Retorna 404 Token inválido"]
        V4 -->|"Encontrado"| V6{"token_obj.usado?"}
        V6 -->|"Sim"| V7["Retorna 409 Conflict já utilizado"]
        V6 -->|"Não"| V8{"token_obj.esta_expirado()?"}
        V8 -->|"Sim"| V9["Retorna 410 Gone expirado"]
        V8 -->|"Não"| V10["Atualiza usado=True, usado_em, ip_origem, user_agent"]
        V10 --> V11["RefreshToken.for_user(user) -> retorna 200 access, refresh, user"]
    end
```
