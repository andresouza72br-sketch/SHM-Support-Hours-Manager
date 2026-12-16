# Fluxograma — `ScheduleService.processar_lembretes_pendentes`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/schedule/services.py:721-845`)

```mermaid
flowchart TD
    A["processar_lembretes_pendentes()"] --> B["Busca LembreteAgendamento (PENDENTE, data_prevista <= now, agendamento AGENDADO)"]
    B --> C["Loop por lembrete dentro de transaction.atomic()"]
    C --> D["select_for_update() confirmando status == PENDENTE"]
    D --> E{"Registro bloqueado encontrado?"}
    E -->|"Não"| C
    E -->|"Sim"| F{"now >= agendamento.data_fim?"}
    F -->|"Sim"| G["Marca status = IGNORADO e avança"]
    F -->|"Não"| H["Mapeia marco (24h/30m/15m) -> SCHEDULE_LEMBRETE_*"]
    H --> I["NotificacaoConfigService.resolver_destinatarios_evento(...)"]
    I --> J{"enviar_in_app?"}
    J -->|"Sim"| K["Notification.objects.bulk_create (15m aponta direto ao Meet se existir)"]
    J -->|"Não"| L{"enviar_email?"}
    K --> L
    L -->|"Sim"| M["Envia e-mail para participantes + configurados + CCs"]
    L -->|"Não"| N["Atualiza status = ENVIADO e disparado_em = now"]
    M --> N
    N --> O["Incrementa total_disparados e segue loop"]
```
