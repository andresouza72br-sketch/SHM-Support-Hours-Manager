# Fluxograma — Interceptor Axios & Renovação JWT Single-Flight

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`frontend/src/api/client.ts:42-106`)

```mermaid
flowchart TD
    A["Requisição via api (/api/v1)"] --> B["Request Interceptor"]
    B --> C{"Token em localStorage shm_access_token?"}
    C -->|"Sim"| D["Injeta Header Authorization: Bearer <token>"]
    C -->|"Não"| E["Segue sem Authorization"]
    D --> F{"config.data instanceof FormData?"}
    E --> F
    F -->|"Sim"| G["Remove Content-Type para boundary automático"]
    F -->|"Não"| H["Envia requisição HTTP"]
    G --> H
    H --> I{"Resposta HTTP 401 e !_retry e URL != /auth/token/?"}
    I -->|"Não"| J["Retorna resposta ou propaga erro"]
    I -->|"Sim"| K["Marca originalRequest._retry = true"]
    K --> L{"shm_refresh_token existe?"}
    L -->|"Não"| M["Limpa tokens do localStorage e rejeita Promise"]
    L -->|"Sim"| N{"refreshTokenPromise já em andamento?"}
    N -->|"Não"| O["Cria POST /api/v1/auth/token/refresh/ compartilhado"]
    N -->|"Sim"| P["Aguarda refreshTokenPromise existente"]
    O --> P
    P -->|"Sucesso"| Q["Salva novo access (e refresh se rotacionado)"]
    Q --> R["Reenvia originalRequest com novo Bearer"]
    P -->|"Erro"| M
```
