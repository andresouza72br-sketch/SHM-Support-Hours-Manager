# Fluxograma Geral — Módulo `schedule`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/schedule/models.py`, `services.py`, `google_service.py`, `views.py`)

```mermaid
flowchart TD
    A["Requisição em /api/v1/schedule/ ou CLI"] --> B{"Rota / Origem"}
    B -->|"POST /agendamentos/"| C["ScheduleService.criar_agendamento"]
    C --> D["Cria Agendamento + Participantes + 3 Lembretes (24h, 30m, 15m)"]
    D --> E["Registra TimelineEvent (se pedido) + GoogleCalendarService.criar_evento"]
    E --> F["NotificacaoConfigService (in-app + e-mail) + ForensicAuditLog N2"]
    B -->|"PATCH /agendamentos/{id}/"| G["ScheduleService.atualizar_agendamento"]
    G --> H{"data_inicio alterada?"}
    H -->|"Sim"| I["Recalcula lembretes + TimelineEvent + notifica remarcação + PATCH Google"]
    H -->|"Não"| J["ForensicAuditLog ATUALIZADO + PATCH Google"]
    B -->|"POST /agendamentos/{id}/cancelar/"| K["ScheduleService.cancelar_agendamento"]
    K --> L["Status CANCELADO + cancela lembretes + DELETE Google + notifica/audita"]
    B -->|"CLI processar_lembretes_schedule"| M["processar_lembretes_pendentes (select_for_update)"]
    B -->|"GET/PATCH/POST /configuracao/"| N["ConfiguracaoSchedule.get_solo() + testar_conexao Google"]
```
