# Fluxograma por Função — Selo Diário Pericial (`selar_particao_diaria` e `ExecutarAuditoriaDiariaView`)

> Arquivos: `backend/apps/contratos/forensic_service.py:308-343` e `views.py:774-845`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["POST /api/v1/auditoria/executar_diaria/ (IsEmpresaAdmin)"] --> B["Lista partições distintas em ForensicAuditLog até hoje"]
    B --> C["Para cada partição p"]
    C --> D["ForensicAuditService.selar_particao_diaria(p, data_ref)"]
    D --> E{"Existe último registro com timestamp__date <= data_ref?"}
    E -->|"Não"| F["Retorna None"]
    E -->|"Sim"| G["Conta total_eventos na data_ref"]
    G --> H["selo_digest = SHA256(particao|data|ultima_seq|ultimo_hash|total_eventos)"]
    H --> I["AuditDailySeal.update_or_create(data_referencia, particao)"]
    I --> J["ForensicAuditService.verificar_integridade_particao(p)"]
    J --> K{"status == 'integro'?"}
    K -->|"Não"| L["Incrementa particoes_rompidas"]
    K -->|"Sim"| M["Acumula detalhes e retorna resumo com latencia_ms"]
```
