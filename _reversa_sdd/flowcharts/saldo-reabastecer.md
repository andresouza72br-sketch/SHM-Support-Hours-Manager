# Fluxograma — `SaldoService.reabastecer`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/saldo/services.py:190-232`)

```mermaid
flowchart TD
    A["POST /api/v1/saldo/reabastecer/ (IsEmpresaAdmin)"] --> B{"quantidade > 0?"}
    B -->|"Não"| X["ValidationError: Quantidade deve ser maior que zero"]
    B -->|"Sim"| C["Contrato.objects.select_for_update().get(id=contrato_id)"]
    C --> D["Cria Reabastecimento(contrato, quantidade, motivo, autor)"]
    D --> E["contrato.saldo += quantidade; contrato.save()"]
    E --> F["Cria HistoricoSaldo(REABASTECIMENTO, +quantidade, saldo_resultante)"]
    F --> G["ForensicAuditService.registrar_evento('SALDO_REABASTECIMENTO', N1, justificativa=motivo)"]
    G --> H["Retorna Reabastecimento"]
```
