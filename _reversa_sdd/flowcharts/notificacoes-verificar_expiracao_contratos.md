# Fluxograma — `verificar_expiracao_contratos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py:27-80`, `services.py:527-587`)

```mermaid
flowchart TD
    A["Execução (Startup / Cron 08:00 / CLI manage.py)"] --> B["Busca Contrato(status=ATIVO, data_termino != null)"]
    B --> C["Para cada contrato: dias_restantes = (data_termino - hoje).days"]
    C --> D{"dias_restantes in marcos [30,15,7] ou (--forcar e 0 < dias <= min)?"}
    D -->|"Não"| B
    D -->|"Sim"| E{"--forcar == False e já existe ContratoAuditLog hoje com '{dias_restantes} dias'?"}
    E -->|"Sim"| F["Ignora contrato (idempotência diária)"]
    E -->|"Não"| G["NotificacaoService.notificar_expiracao_proxima(contrato, dias_restantes)"]
    G --> H["Envia in-app + e-mail (CONTRATO_EXPIRACAO_PROXIMA) + grava ContratoAuditLog(ALTERACAO)"]
```
