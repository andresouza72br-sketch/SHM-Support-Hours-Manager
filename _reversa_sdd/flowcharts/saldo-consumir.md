# Fluxograma — `SaldoService.consumir`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/saldo/services.py:90-163`)

```mermaid
flowchart TD
    A["Início SaldoService.consumir (@transaction.atomic)"] --> B["Contrato.objects.select_for_update().get(id=contrato.id)"]
    B --> C{"horas <= 0?"}
    C -->|"Sim"| D["Retorna None sem alterar saldo"]
    C -->|"Não"| E["novo_saldo = saldo_anterior - horas; horas_consumidas += horas"]
    E --> F["Cria HistoricoSaldo(CONSUMO, quantidade=-horas, IP, UA, metodo_aprovacao)"]
    F --> G["Tenta ForensicAuditService.registrar_evento('SALDO_CONSUMO_CICLO', N2)"]
    G --> H{"franquia_total > 0?"}
    H -->|"Não"| K["Retorna HistoricoSaldo"]
    H -->|"Sim"| I{"Cruzou 80% consumido (<= 20% restante e > 0)?"}
    I -->|"Sim"| J1["NotificacaoService.notificar_alerta_saldo('80_porcento')"]
    I -->|"Não"| L{"Cruzou para <= 0 (saldo_anterior > 0)?"}
    L -->|"Sim"| J2["NotificacaoService.notificar_alerta_saldo('saldo_esgotado')"]
    L -->|"Não"| K
    J1 --> K
    J2 --> K
```
