# Fluxograma — Sincronização Híbrida VPS → Google Drive

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/core/storage/sync.py:14-162`, `google_drive_service.py:72-537`)

```mermaid
flowchart TD
    A["agendar_sincronizacao_arquivo(...)"] --> B["get_or_create RegistroSincronizacaoDrive (status=PENDENTE)"]
    B --> C["Registra _disparar() em transaction.on_commit (ou executa direto)"]
    C --> D["Thread daemon: _executar_sincronizacao_em_thread(registro_id)"]
    D --> E["Marca SINCRONIZANDO e incrementa tentativas"]
    E --> F{"Arquivo existe em MEDIA_ROOT?"}
    F -->|"Não"| G["Marca ERRO e salva ultimo_erro"]
    F -->|"Sim"| H{"hash_sha256 vazio?"}
    H -->|"Sim"| I["Calcula SHA-256 em streaming (64 KB)"]
    H -->|"Não"| J{"Credenciais Drive configuradas?"}
    I --> J
    J -->|"Não"| K["Modo Simulação -> mock_gdrive_file_*"]
    J -->|"Sim"| L["Autentica OAuth2 Refresh Token (prioritário) ou Service Account"]
    L --> M["Resolve/cria pasta do cliente + subpasta do módulo"]
    M --> N["Upload multipart Drive v3 (timeout 25s)"]
    K --> O{"sucesso == True?"}
    N --> O
    O -->|"Sim"| P["Salva SINCRONIZADO, gdrive_file_id, web_view_link e sincronizado_em"]
    O -->|"Não"| Q["Salva ERRO e ultimo_erro"]
```
