# Mapeamento do Legado — Módulo `saldo`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/saldo/models.py` | 1–81 | `TipoOperacaoSaldo` (L7–12), `HistoricoSaldo` (L14–60), `TransferenciaSaldo` (L62–71), `Reabastecimento` (L73–81) |
| `backend/apps/saldo/services.py` | 1–357 | `_obter_par_contratos_com_lock_ordenado` (L11–29), `_executar_transferencia_contabil_atomica` (L32–86), `SaldoService` (`consumir` L92–163, `transferir` L168–186, `reabastecer` L190–232, `migrar_saldo_contratos_vencidos` L236–292, `compensar_debito_contrato_anterior` L296–357) |
| `backend/apps/saldo/views.py` | 1–174 | `SaldoViewSet` (`get_queryset` L19–29, `transferir` L31–38, `reabastecer` L40–46, `contratos_elegiveis` L48–73, `migrar` L75–105, `contratos_devedores` L107–135, `compensar_debito` L137–174) |
| `backend/apps/saldo/serializers.py` | 1–11 | `HistoricoSaldoSerializer` (L4–11) |
| `backend/apps/saldo/urls.py` | 1–7 | `DefaultRouter` registrando `SaldoViewSet` em `/api/v1/saldo/` |
| `backend/apps/saldo/admin.py` | 1–18 | `HistoricoSaldoAdmin` (L4–10), `TransferenciaSaldoAdmin` (L12–14), `ReabastecimentoAdmin` (L16–18) |
| `backend/apps/saldo/apps.py` | 1–5 | `SaldoConfig` |
| `backend/apps/saldo/migrations/0001_initial.py` | 1–74 | Criação de `HistoricoSaldo`, `Reabastecimento` e `TransferenciaSaldo` |
| `backend/apps/saldo/migrations/0002_historicosaldo_ip_origem_and_more.py` | 1–28 | Adição de `ip_origem`, `metodo_aprovacao` e `user_agent` em `HistoricoSaldo` |
