# Fluxograma — `ScheduleService.criar_agendamento`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/schedule/services.py:406-557`)

```mermaid
flowchart TD
    A["criar_agendamento(...) [@transaction.atomic]"] --> B["Calcula data_fim se ausente (data_inicio + duracao_minutos)"]
    B --> C{"pedido pertence ao cliente e ciclo pertence ao pedido?"}
    C -->|"Não"| D["Lança ValidationError (HTTP 400)"]
    C -->|"Sim"| E["Cria Agendamento (status=AGENDADO)"]
    E --> F["Cadastra ParticipanteAgendamento deduplicados por e-mail + inclui organizador"]
    F --> G["Gera 3 LembreteAgendamento (24h, 30m, 15m)"]
    G --> H{"prevista > now ou (now < data_inicio e marco == 15m)?"}
    H -->|"Sim"| I["Lembrete criado como PENDENTE"]
    H -->|"Não"| J["Lembrete criado como IGNORADO"]
    I --> K{"pedido informado?"}
    J --> K
    K -->|"Sim"| L["Cria TimelineEvent(AGENDAMENTO_CRIADO)"]
    K -->|"Não"| M{"sincronizar_google?"}
    L --> M
    M -->|"Sim"| N["GoogleCalendarService.criar_evento -> salva google_event_id e meet_link"]
    M -->|"Não"| O["_notificar_e_auditar_criacao (in-app + e-mail + ForensicAuditLog N2)"]
    N --> O
    O --> P["Retorna agendamento"]
```
