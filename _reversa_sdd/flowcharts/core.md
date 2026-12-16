# Fluxograma Geral — Módulo `core`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/core/`)

```mermaid
flowchart TD
    A["Infraestrutura Transversal core"] --> B["Modelos e Branding (/api/v1/branding/ e /admin/branding/)"]
    A --> C["Storage Híbrido VPS + Google Drive (apps/core/storage/)"]
    A --> D["Canonical JSON RFC 8785 + Hash Chaining (canonical_json.py)"]
    A --> E["Segurança e Validação (permissions, validators, exceptions, utils)"]
    A --> F["7 Management Commands (audit_*, *_drive, run_mail_server, seed_demo_data)"]
    B --> B1["ConfiguracaoBranding Singleton (id=1, cache 3600s, logo/assinatura Base64)"]
    C --> C1["agendar_sincronizacao_arquivo -> on_commit -> thread daemon Drive v3"]
    D --> D1["canonical_json_dumps -> sha256_canonical_json -> calculate_current_hash"]
```
