# Fluxograma — Canonical JSON (RFC 8785) e Hash Chaining

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/core/canonical_json.py:8-80`)

```mermaid
flowchart TD
    A["Entrada: dados_payload + metadados do elo"] --> B{"data é None, {} ou ''?"}
    B -->|"Sim"| C["payload_hash = EMPTY_PAYLOAD_HASH (sha256 de b'')"]
    B -->|"Não"| D["_normalize_canonical_value(data)"]
    D --> E["Ordena chaves de dicts, formata Decimal (:.2f), datas ISO 8601 e UUID str"]
    E --> F["canonical_json_dumps: json.dumps(..., sort_keys=True, separators=(',', ':'))"]
    F --> G["payload_hash = sha256(utf8_bytes)"]
    C --> H["calculate_current_hash(previous_hash, sequencia, timestamp_iso, usuario_id, tipo_evento, payload_hash)"]
    G --> H
    H --> I["Usa GENESIS_HASH ('0'*64) se previous_hash vazio"]
    I --> J["Monta token: prev|sequencia|timestamp_iso|user_str|tipo_evento|payload_hash"]
    J --> K["Retorna sha256(token.encode('utf-8'))"]
```
