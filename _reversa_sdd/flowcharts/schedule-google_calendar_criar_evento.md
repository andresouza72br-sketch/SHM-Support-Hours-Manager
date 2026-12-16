# Fluxograma — `GoogleCalendarService.criar_evento`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/schedule/google_service.py:185-292`)

```mermaid
flowchart TD
    A["GoogleCalendarService.criar_evento(agendamento)"] --> B{"_tem_credenciais_configuradas()?"}
    B -->|"Não"| C["Modo Simulação: retorna mock_evt_<id> e meet_link manual (se não for mock)"]
    B -->|"Sim"| D["Autentica Service Account (scope calendar) e monta payload com conferenceData (hangoutsMeet) + attendees"]
    D --> E["POST /calendars/{calendar_id}/events?conferenceDataVersion=1"]
    E --> F{"HTTP 200 ou 201?"}
    F -->|"Sim"| G["Extrai id e hangoutLink/entryPoints -> retorna success=True"]
    F -->|"Não"| H{"HTTP 400 (conference) ou HTTP 403 (attendees/delegation)?"}
    H -->|"Sim"| I["Fallback não-Workspace: remove conferenceData/attendees e anexa participantes/link na description"]
    I --> J["POST /calendars/{calendar_id}/events"]
    J --> K{"HTTP 200 ou 201?"}
    K -->|"Sim"| L["Retorna success=True com event_id e meet_link manual"]
    K -->|"Não"| M["Registra erro e retorna success=False"]
    H -->|"Não"| M
```
