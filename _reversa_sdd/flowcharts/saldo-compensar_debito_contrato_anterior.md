# Fluxograma — `SaldoService.compensar_debito_contrato_anterior`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/saldo/services.py:296-357`)

```mermaid
flowchart TD
    A["POST /api/v1/saldo/compensar_debito/ (IsEmpresaAdmin)"] --> B["_obter_par_contratos_com_lock_ordenado(contrato_novo, contrato_devedor)"]
    B --> C{"Mesmo cliente_id?"}
    C -->|"Não"| X1["ValidationError"]
    C -->|"Sim"| D{"c_devedor.saldo < 0?"}
    D -->|"Não"| X2["ValidationError: contrato sem saldo devedor"]
    D -->|"Sim"| E{"0 < quantidade <= abs(c_devedor.saldo)?"}
    E -->|"Não"| X3["ValidationError: quantidade inválida ou excede dívida"]
    E -->|"Sim"| F{"c_novo.saldo >= quantidade?"}
    F -->|"Não"| X4["ValidationError: saldo insuficiente no contrato novo"]
    F -->|"Sim"| G["_executar_transferencia_contabil_atomica (origem=c_novo, destino=c_devedor, IP/UA)"]
    G --> H["ContratoService.notificar_e_auditar_compensacao_debito(...)"]
    H --> I["Retorna transferencia, saldo_novo, saldo_devedor e quantidade"]
```
