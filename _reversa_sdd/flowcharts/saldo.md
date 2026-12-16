# Fluxograma Geral — Módulo `saldo`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/saldo/views.py`, `services.py`, `models.py`)

```mermaid
flowchart TD
    A["Requisição /api/v1/saldo/ ou chamada interna SaldoService"] --> B{"Operação"}
    B -->|"GET list/retrieve (IsAuthenticated)"| C["Filtro multi-tenant (is_empresa vê tudo; cliente vê próprio) + ?contrato="]
    B -->|"SaldoService.consumir (interno)"| D["Lock contrato -> debita saldo -> HistoricoSaldo(CONSUMO) + N2 + alertas 80%/0%"]
    B -->|"POST /transferir/ (IsEmpresaAdmin)"| E["Lock ordenado -> valida mesmo cliente e saldo -> TransferenciaSaldo + 2 lançamentos"]
    B -->|"POST /reabastecer/ (IsEmpresaAdmin)"| F["Lock contrato -> Reabastecimento -> credita saldo -> HistoricoSaldo + auditoria N1"]
    B -->|"POST /migrar/ (IsEmpresaAdmin)"| G["Migra saldo positivo de contrato encerrado para outro do mesmo cliente"]
    B -->|"POST /compensar_debito/ (IsEmpresaAdmin)"| H["Abate dívida de contrato devedor usando saldo de novo contrato do cliente"]
```
