# Mapeamento do Legado — Módulo `notificacoes`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/notificacoes/models.py` | 1–86 | `TipoEventoTimeline` (L5–16), `TimelineEvent` (L18–31), `Notification` (L33–42), `CategoriaNotificacao` (L45–52), `ConfiguracaoNotificacao` (L55–86) |
| `backend/apps/notificacoes/config_service.py` | 1–704 | `CONFIGURACOES_PADRAO` (L7–575, 35 eventos), `NotificacaoConfigService` (`garantir_configuracoes_padrao` L580–593, `obter_configuracao` L596–606, `resolver_destinatarios_evento` L609–704) |
| `backend/apps/notificacoes/services.py` | 1–705 | `NotificacaoService` (`_obter_info_autor_e_origem` L12–25, `_obter_destinatarios_envolvidos` L28–43, `notificar_novo_pedido` L46–116, `notificar_novo_comentario` L119–180, `_obter_destinatarios_email_por_grupo` L184–209, `_montar_payload_evento_ciclo` L212–323, `notificar_evento_ciclo` L326–453, `notificar_alerta_saldo` L456–523, `notificar_expiracao_proxima` L527–587, `_extrair_emails_lista` L590–610, `enviar_email_avaliacao` L613–654, `_enviar_email` L657–705) |
| `backend/apps/notificacoes/email_templates.py` | 1–51 | `renderizar_email_transacional` (L5–51) |
| `backend/apps/notificacoes/views.py` | 1–155 | `NotificationViewSet` (L7–23), `TimelineViewSet` (L25–34), `ConfiguracaoNotificacaoViewSet` (L37–155) |
| `backend/apps/notificacoes/serializers.py` | 1–53 | `TimelineEventSerializer` (L4–10), `NotificationSerializer` (L12–16), `ConfiguracaoNotificacaoSerializer` (L19–53) |
| `backend/apps/notificacoes/urls.py` | 1–9 | `DefaultRouter` registrando `/notificacoes/`, `/timeline/` e `/configuracoes-notificacoes/` |
| `backend/apps/notificacoes/apps.py` | 1–99 | `NotificacoesConfig` (`ready` L13–34, `_executar_automacoes_inicializacao` L36–60, `_loop_agendador_diario` L62–99) |
| `backend/apps/notificacoes/admin.py` | 1–15 | `TimelineEventAdmin` (L4–9), `NotificationAdmin` (L11–15) |
| `backend/apps/notificacoes/management/commands/seed_notificacoes_config.py` | 1–12 | `Command` de seed das configurações padrão |
| `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py` | 1–80 | `Command` de alerta de contratos próximos do vencimento (`--dias`, `--forcar`) |
| `backend/apps/notificacoes/migrations/0001_initial.py` | 1–52 | Criação de `Notification` e `TimelineEvent` |
| `backend/apps/notificacoes/migrations/0002_timelineevent_ip_origem_timelineevent_user_agent.py` | 1–23 | Adição de `ip_origem` e `user_agent` em `TimelineEvent` |
| `backend/apps/notificacoes/migrations/0003_configuracaonotificacao.py` | 1–39 | Criação de `ConfiguracaoNotificacao` |
| `backend/apps/notificacoes/migrations/0004_configuracaonotificacao_nao_enviar_autor.py` | 1–22 | Adição de `nao_enviar_autor` em `ConfiguracaoNotificacao` |
| `backend/apps/notificacoes/migrations/0005_timelineevent_agendamento_and_more.py` | 1–30 | Adição de `TimelineEvent.agendamento` e categoria `schedule` |
