# Mapeamento do Legado — Módulo `schedule`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/schedule/models.py` | 1–230 | `TipoEventoSchedule` (L7–12), `StatusAgendamento` (L14–18), `Agendamento` (L20–100), `TipoParticipante` (L103–107), `StatusPresenca` (L110–113), `ParticipanteAgendamento` (L116–154), `MarcoLembrete` (L157–160), `StatusLembrete` (L163–168), `LembreteAgendamento` (L171–199), `ConfiguracaoSchedule` (L202–230, `get_solo` L227–230) |
| `backend/apps/schedule/services.py` | 1–845 | `ScheduleService` (`_notificar_e_auditar_criacao` L31–157, `_notificar_e_auditar_remarcacao` L160–286, `_notificar_e_auditar_cancelamento` L289–403, `criar_agendamento` L406–557, `atualizar_agendamento` L560–666, `cancelar_agendamento` L669–718, `processar_lembretes_pendentes` L721–845) |
| `backend/apps/schedule/google_service.py` | 1–420 | `GoogleCalendarService` (`__init__` L14–23, `_resolver_caminho_service_account` L26–45, `obter_service_account_email` L47–60, `testar_conexao` L63–140, `_obter_sessao_autenticada` L142–174, `_tem_credenciais_configuradas` L176–182, `criar_evento` L185–292, `atualizar_evento` L294–346, `cancelar_evento` L348–374, `limpar_eventos_shm` L376–420) |
| `backend/apps/schedule/views.py` | 1–248 | `AgendamentoViewSet` (L23–175: `get_queryset`, `create`, `partial_update`, `cancelar`, `proxima`), `ConfiguracaoScheduleViewSet` (L178–248: `diagnostico`, `testar_conexao`) |
| `backend/apps/schedule/serializers.py` | 1–149 | `ParticipanteAgendamentoSerializer` (L17–32), `LembreteAgendamentoSerializer` (L35–49), `AgendamentoListSerializer` (L52–95), `AgendamentoDetailSerializer` (L98–106), `ParticipanteInputSerializer` (L109–113), `CriarAgendamentoSerializer` (L116–129), `ConfiguracaoScheduleSerializer` (L132–145), `AtualizarConfiguracaoScheduleSerializer` (L148–149) |
| `backend/apps/schedule/urls.py` | 1–9 | `DefaultRouter` registrando `/agendamentos/` e `/configuracao/` |
| `backend/apps/schedule/admin.py` | 1–29 | `ParticipanteInline` (L4–6), `LembreteInline` (L8–11), `AgendamentoAdmin` (L13–18), `ParticipanteAdmin` (L20–24), `LembreteAdmin` (L26–29) |
| `backend/apps/schedule/apps.py` | 1–6 | `ScheduleConfig` (`apps.schedule`) |
| `backend/apps/schedule/management/commands/processar_lembretes_schedule.py` | 1–16 | `Command` de varredura/disparo de lembretes (`24h`, `30m`, `15m`) |
| `backend/apps/schedule/migrations/0001_initial.py` | 1–93 | Criação de `Agendamento`, `LembreteAgendamento` e `ParticipanteAgendamento` |
| `backend/apps/schedule/migrations/0002_configuracaoschedule.py` | 1–31 | Criação do singleton `ConfiguracaoSchedule` |
