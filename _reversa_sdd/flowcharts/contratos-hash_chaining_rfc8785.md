# Fluxograma por Função — Hash Chaining RFC 8785 (`ForensicAuditService`)

> Arquivo: `backend/apps/contratos/forensic_service.py:65-305`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    subgraph Escrita["registrar_evento(...)"]
        R1["Valida justificativa >= 10 chars se nivel == N1"] --> R2["Resolve partição: particao ou contrato:id ou cliente:id ou global"]
        R2 --> R3["Normaliza dados_payload e calcula payload_hash (RFC 8785 SHA-256)"]
        R3 --> R4["transaction.atomic + select_for_update() no último elo da partição"]
        R4 --> R5{"Existe registro anterior na partição?"}
        R5 -->|"Não"| R6["previous_hash = GENESIS_HASH, sequencia = 1"]
        R5 -->|"Sim"| R7["previous_hash = ultimo.current_hash, sequencia = ultimo.sequencia + 1"]
        R6 --> R8["calculate_current_hash(prev, seq, ts_iso, user_id, tipo_evento, payload_hash)"]
        R7 --> R8
        R8 --> R9["Persiste ForensicAuditLog + escrita dupla em ContratoAuditLog/ClienteAuditLog"]
    end

    subgraph Verificacao["verificar_integridade_particao(particao)"]
        V1["Busca ForensicAuditLog(particao).order_by('sequencia')"] --> V2{"Total == 0?"}
        V2 -->|"Sim"| V3["Retorna status: integro por vacuidade"]
        V2 -->|"Não"| V4["expected_prev = GENESIS_HASH; itera registros"]
        V4 --> V5{"log.previous_hash == expected_prev?"}
        V5 -->|"Não"| V9["Retorna status: rompido (previous_hash inválido)"]
        V5 -->|"Sim"| V6{"sha256_canonical_json(dados_payload) == log.payload_hash?"}
        V6 -->|"Não"| V9
        V6 -->|"Sim"| V7{"calculate_current_hash(...) == log.current_hash?"}
        V7 -->|"Não"| V9
        V7 -->|"Sim"| V8["expected_prev = log.current_hash; próximo ou retorna integro (200)"]
    end
```
