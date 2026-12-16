# Fluxograma — `SaldoService.migrar_saldo_contratos_vencidos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/saldo/services.py:11-86,236-292`)

```mermaid
flowchart TD
    A["POST /api/v1/saldo/migrar/ (IsEmpresaAdmin)"] --> B["_obter_par_contratos_com_lock_ordenado(origem, destino)"]
    B --> C{"Mesmo cliente_id e origem != destino?"}
    C -->|"Não"| X1["ValidationError"]
    C -->|"Sim"| D{"c_origem.saldo > 0?"}
    D -->|"Não"| X2["ValidationError: sem saldo positivo"]
    D -->|"Sim"| E["qtd_migrar = quantidade (>0) ou c_origem.saldo integral"]
    E --> F{"qtd_migrar <= c_origem.saldo?"}
    F -->|"Não"| X3["ValidationError: excede saldo disponível"]
    F -->|"Sim"| G["_executar_transferencia_contabil_atomica (TransferenciaSaldo + 2 HistoricoSaldo com IP/UA)"]
    G --> H["ContratoService.notificar_e_auditar_migracao_saldo(...)"]
    H --> I["Retorna transferencia, saldo_origem, saldo_destino e quantidade"]
```
