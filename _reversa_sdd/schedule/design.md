# Módulo `schedule` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/schedule/`)
Montados em `backend/config/urls.py:44` via `apps.schedule.urls.router` (`DefaultRouter`) (`backend/apps/schedule/urls.py:4-8`): 🟢

| Método | Caminho | Entrada | Saída | Status codes |
|--------|---------|---------|-------|--------------|
| `GET` | `/api/v1/schedule/agendamentos/` | Query params `cliente`, `pedido`, `ciclo`, `status`, `tipo`, `data_inicio_apos`, `data_inicio_antes` | Lista paginada (`AgendamentoListSerializer`) | `200`, `401` |
| `POST` | `/api/v1/schedule/agendamentos/` | `CriarAgendamentoSerializer` | `AgendamentoDetailSerializer` | `201`, `400`, `401`, `403` |
| `GET` | `/api/v1/schedule/agendamentos/{id}/` | `id: UUID` | `AgendamentoDetailSerializer` | `200`, `401`, `404` |
| `PATCH` | `/api/v1/schedule/agendamentos/{id}/` | Serializer dedicado de atualização (`questions.md#pergunta-17.1`) | `AgendamentoDetailSerializer` | `200`, `400`, `401`, `403`, `404` 🟢 |
| `PUT` / `DELETE` | `/api/v1/schedule/agendamentos/{id}/` | Bloqueados na spec alvo (`questions.md#pergunta-17.1`, `EC-SCH-01`) | `405 Method Not Allowed` | `405`, `401`, `403` 🟢 |
| `POST` | `/api/v1/schedule/agendamentos/{id}/cancelar/` | `{"motivo": str}` (opcional, default `""`) | `AgendamentoDetailSerializer` | `200`, `401`, `404` |
| `GET` | `/api/v1/schedule/agendamentos/proxima/` | — | `AgendamentoDetailSerializer` ou `null` | `200`, `401` |
| `GET` | `/api/v1/schedule/configuracao/diagnostico/` | — | `ConfiguracaoScheduleSerializer` (`service_account_email=None` se não-admin) | `200`, `401` |
| `PATCH` | `/api/v1/schedule/configuracao/diagnostico/` | `AtualizarConfiguracaoScheduleSerializer` (`calendar_id`) | `ConfiguracaoScheduleSerializer` | `200`, `400`, `401`, `403` |
| `POST` | `/api/v1/schedule/configuracao/testar-conexao/` | — | Dict de diagnóstico (`sucesso`, `status_conexao`, `modo`, `latencia_ms`, `calendar_id`, `service_account_email`, ...) | `200`, `401`, `403` |

### Classes, Models, Choices, Serviços, Serializers, Views, Admin e Comandos

| Símbolo | Assinatura / Tipo | Retorno / Comportamento | Origem |
|---------|-------------------|-------------------------|--------|
| `TipoEventoSchedule` | `TextChoices` | `alinhamento`, `orcamento`, `homologacao`, `suporte_emergencial`, `avulso` | `models.py:7-12` 🟢 |
| `StatusAgendamento` | `TextChoices` | `agendado`, `em_andamento`, `realizado`, `cancelado` | `models.py:14-18` 🟢 |
| `Agendamento` | `TimeStampedModel` (`shm_agendamento`) | `save()` deriva `data_fim` ou recalcula `duracao_minutos` | `models.py:20-100` 🟢 |
| `TipoParticipante` / `StatusPresenca` | `TextChoices` | `organizador`/`tecnico`/`cliente`/`convidado`; `pendente`/`confirmado`/`recusado` | `models.py:103-113` 🟢 |
| `ParticipanteAgendamento` | `TimeStampedModel` (`shm_participante_agendamento`) | Participante único por `(agendamento, email)` | `models.py:116-154` 🟢 |
| `MarcoLembrete` / `StatusLembrete` | `TextChoices` | `24h`, `30m`, `15m`; `pendente`, `enviado`, `ignorado`, `cancelado`, `falha` | `models.py:157-168` 🟢 |
| `LembreteAgendamento` | `TimeStampedModel` (`shm_lembrete_agendamento`) | Lembrete único por `(agendamento, marco)` | `models.py:171-199` 🟢 |
| `ConfiguracaoSchedule` | `TimeStampedModel` (`shm_configuracao_schedule`) | Singleton `id=1`; `@classmethod get_solo()` | `models.py:202-230` 🟢 |
| `ScheduleService.criar_agendamento` | `(cliente, organizador, titulo, data_inicio, data_fim=None, duracao_minutos=45, descricao="", tipo=ALINHAMENTO, pedido=None, ciclo=None, tarefa=None, participantes=None, sincronizar_google=True, google_meet_link=None, ip_origem=None, user_agent=None)` | `Agendamento` (`@transaction.atomic`) | `services.py:406-557` 🟢 |
| `ScheduleService.atualizar_agendamento` | `(agendamento, titulo=None, descricao=None, data_inicio=None, data_fim=None, duracao_minutos=None, google_meet_link=None, autor=None, sincronizar_google=True, ip_origem=None, user_agent=None)` | `Agendamento` (`@transaction.atomic`) | `services.py:560-666` 🟢 |
| `ScheduleService.cancelar_agendamento` | `(agendamento, motivo="", autor=None, sincronizar_google=True, ip_origem=None, user_agent=None)` | `Agendamento` (`@transaction.atomic`) | `services.py:669-718` 🟢 |
| `ScheduleService.processar_lembretes_pendentes` | `()` | `int` (total de lembretes efetivamente disparados) | `services.py:721-845` 🟢 |
| `ScheduleService._notificar_e_auditar_{criacao,remarcacao,cancelamento}` | `(agendamento, autor/organizador, ..., ip_origem=None, user_agent=None)` | `None` — consulta `NotificacaoConfigService`, cria `Notification`, envia e-mail e registra `ForensicAuditLog` N2 | `services.py:31-403` 🟢 |
| `GoogleCalendarService.__init__` | `(calendar_id: Optional[str] = None)` | Inicializa `self.calendar_id` | `google_service.py:14-24` 🟢 |
| `GoogleCalendarService._resolver_caminho_service_account` | `()` (`@staticmethod`) | `Optional[str]` buscando `GOOGLE_SERVICE_ACCOUNT_FILE` em caminho absoluto, CWD, `BASE_DIR` e `Path(BASE_DIR).parent` | `google_service.py:26-45` 🟢 |
| `GoogleCalendarService.obter_service_account_email` | `()` | `Optional[str]` (`client_email` de JSON env ou arquivo) | `google_service.py:47-60` 🟢 |
| `GoogleCalendarService.testar_conexao` | `()` | `Dict[str, Any]` (`mock_desenvolvimento`, `conectado`, `erro`, `timeout`) | `google_service.py:63-140` 🟢 |
| `GoogleCalendarService._obter_sessao_autenticada` | `()` | `requests.Session` com Bearer token OAuth2 Service Account (`calendar` scope) | `google_service.py:142-174` 🟢 |
| `GoogleCalendarService._tem_credenciais_configuradas` | `()` | `bool` (ou `True` se `_obter_sessao_autenticada` for `MagicMock`) | `google_service.py:176-182` 🟢 |
| `GoogleCalendarService.criar_evento` | `(agendamento: Agendamento)` | `Dict[str, Any]` (`success`, `google_event_id`, `google_meet_link`, `raw_response` ou `erro`) | `google_service.py:185-292` 🟢 |
| `GoogleCalendarService.atualizar_evento` | `(agendamento: Agendamento)` | `Dict[str, Any]` (`PATCH` em `/events/{google_event_id}`) | `google_service.py:294-346` 🟢 |
| `GoogleCalendarService.cancelar_evento` | `(agendamento: Agendamento)` | `Dict[str, Any]` (`DELETE` em `/events/{google_event_id}`) | `google_service.py:348-374` 🟢 |
| `GoogleCalendarService.limpar_eventos_shm` | `()` | `Dict[str, Any]` (`sucesso`, `removidos`, `modo`/`erro`) | `google_service.py:376-420` 🟢 |
| `AgendamentoViewSet` | `viewsets.ModelViewSet` | `get_queryset`, `get_serializer_class`, `create`, `partial_update`, `cancelar`, `proxima` | `views.py:23-175` 🟢 |
| `ConfiguracaoScheduleViewSet` | `viewsets.ViewSet` | `diagnostico` (`GET`/`PATCH`), `testar_conexao` (`POST`) | `views.py:178-248` 🟢 |
| Serializers (`8` classes) | `ModelSerializer` / `Serializer` | `ParticipanteAgendamentoSerializer`, `LembreteAgendamentoSerializer`, `AgendamentoListSerializer`, `AgendamentoDetailSerializer`, `ParticipanteInputSerializer`, `CriarAgendamentoSerializer`, `ConfiguracaoScheduleSerializer`, `AtualizarConfiguracaoScheduleSerializer` | `serializers.py:17-149` 🟢 |
| `AgendamentoAdmin` / `ParticipanteAdmin` / `LembreteAdmin` | `admin.ModelAdmin` | Registro no Django Admin com `ParticipanteInline` e `LembreteInline` | `admin.py:4-29` 🟢 |
| `ScheduleConfig` / `Command` | `AppConfig` / `BaseCommand` | Configuração do app `apps.schedule` e CLI `processar_lembretes_schedule` | `apps.py:3-6`, `processar_lembretes_schedule.py:7-16` 🟢 |

## Fluxo Principal

### Fluxo 1 — Criação de Agendamento, Lembretes e Sincronização Google Meet (`views.py:79-118`, `services.py:406-557`) 🟢
1. `AgendamentoViewSet.create` valida o payload via `CriarAgendamentoSerializer`, verifica isolamento multi-tenant (`not is_empresa` exige `data["cliente"] == user.cliente`) e extrai `ip_origem` e `user_agent`.
2. `ScheduleService.criar_agendamento` (em `@transaction.atomic`) calcula `data_fim` se ausente, valida `pedido.cliente_id == cliente.id` e `ciclo.pedido_id == pedido.id`, resolve eventual `tarefa: int` e cria `Agendamento` (`status=AGENDADO`).
3. Cadastra `ParticipanteAgendamento` deduplicando por `email.strip().lower()` e vinculando `User` por ID ou `email__iexact`; se o `organizador` não estiver na lista, insere-o como `TipoParticipante.ORGANIZADOR`.
4. Gera os 3 `LembreteAgendamento` (`24h`, `30m`, `15m`): `PENDENTE` se `prevista > now` ou se `now < data_inicio and marco == 15m`; caso contrário `IGNORADO`.
5. Se `pedido` estiver presente, cria `TimelineEvent(tipo=AGENDAMENTO_CRIADO)` em `try/except`.
6. Se `sincronizar_google=True`, chama `GoogleCalendarService().criar_evento(agendamento)` e, em `success=True`, persiste `google_event_id`, `google_meet_link` e `google_sincronizado=True`.
7. Invoca `_notificar_e_auditar_criacao`: consulta `NotificacaoConfigService.resolver_destinatarios_evento("SCHEDULE_AGENDAMENTO_CRIADO", ...)`, gera `Notification` in-app (excluindo `organizador`), envia e-mail via `NotificacaoService._enviar_email` (unindo participantes + `dests_cfg`, aplicando `nao_enviar_autor`) e grava `ForensicAuditLog` nível `N2`.

### Fluxo 2 — Atualização e Remarcação (`views.py:120-147`, `services.py:560-666`) 🟢
1. `AgendamentoViewSet.partial_update` autoriza apenas usuários da empresa ou `agendamento.organizador == user` e delega os campos brutos de `request.data` a `ScheduleService.atualizar_agendamento`.
2. Atualiza `titulo`, `descricao`, `data_inicio`, `duracao_minutos`, `data_fim` e `google_meet_link`, detectando `horario_alterado = (agendamento.data_inicio != data_inicio)`.
3. Se `horario_alterado=True`: recalcula lembretes `PENDENTE`/`IGNORADO` (`PENDENTE` se `data_prevista > now` senão `IGNORADO`), grava `TimelineEvent(AGENDAMENTO_REMARCADO)` (se houver `pedido`) e executa `_notificar_e_auditar_remarcacao` (`SCHEDULE_AGENDAMENTO_REMARCADO` + `ForensicAuditLog` N2).
4. Se `horario_alterado=False`: grava `ForensicAuditLog` N2 (`SCHEDULE_AGENDAMENTO_ATUALIZADO`).
5. Se `sincronizar_google and agendamento.google_sincronizado`, executa `GoogleCalendarService().atualizar_evento(agendamento)`.

### Fluxo 3 — Cancelamento (`views.py:149-162`, `services.py:669-718`) 🟢
1. `AgendamentoViewSet.cancelar` lê `motivo` de `request.data` e chama `ScheduleService.cancelar_agendamento`.
2. Altera `status=CANCELADO`, salva `motivo_cancelamento`, atualiza lembretes `PENDENTE` para `CANCELADO`, cria `TimelineEvent(AGENDAMENTO_CANCELADO)` (se houver `pedido`), chama `GoogleCalendarService().cancelar_evento(agendamento)` (se sincronizado) e executa `_notificar_e_auditar_cancelamento` (`SCHEDULE_AGENDAMENTO_CANCELADO` + `ForensicAuditLog` N2).

### Fluxo 4 — Disparo Idempotente de Lembretes (`processar_lembretes_schedule.py`, `services.py:721-845`) 🟢
1. O comando CLI `python manage.py processar_lembretes_schedule` chama `ScheduleService.processar_lembretes_pendentes()`.
2. Busca `LembreteAgendamento` com `status=PENDENTE`, `data_prevista <= now` e `agendamento__status=AGENDADO`.
3. Para cada item, abre `transaction.atomic()`, adquire lock `select_for_update()` confirmando `status=PENDENTE` e verifica `now >= agendamento.data_fim` (se já terminou, marca `IGNORADO`).
4. Mapeia o marco para `SCHEDULE_LEMBRETE_24H`, `SCHEDULE_LEMBRETE_30M` ou `SCHEDULE_LEMBRETE_15M`, resolve destinatários em `NotificacaoConfigService`, cria `Notification` em lote (apontando para `google_meet_link` no marco `15m` quando existir), dispara e-mail se habilitado e marca `status=ENVIADO` e `disparado_em=now`.

### Fluxo 5 — Diagnóstico e Configuração do Google Calendar (`views.py:178-248`, `google_service.py:63-140`) 🟢
1. `GET /api/v1/schedule/configuracao/diagnostico/` retorna `ConfiguracaoSchedule.get_solo()`, `google_subscribe_url`, `modo_operacao` (`"ativo"` ou `"simulacao"`), `service_account_configurada` e, somente para `EMPRESA_ADMIN`/`is_superuser`, `service_account_email`.
2. `PATCH /configuracao/diagnostico/` (restrito a admin empresa) valida `calendar_id` via `AtualizarConfiguracaoScheduleSerializer`, salva com `atualizado_por=user` e devolve o novo diagnóstico.
3. `POST /configuracao/testar-conexao/` (restrito a admin empresa) chama `GoogleCalendarService(calendar_id=config.calendar_id).testar_conexao()` executando `GET /calendars/{calendar_id}` com timeout de `8s`.

## Fluxos Alternativos
- **Modo Simulação sem Credenciais Google (`google_service.py:71-81, 190-198, 298-303, 352-354, 381-382`):** Quando nem `GOOGLE_SERVICE_ACCOUNT_JSON` nem `GOOGLE_SERVICE_ACCOUNT_FILE` estão configurados, `testar_conexao` retorna `status_conexao="mock_desenvolvimento"`, `criar_evento` retorna `google_event_id="mock_evt_<id>"` preservando link manual (se não contiver `"meet.google.com/shm-"`), e `atualizar_evento`/`cancelar_evento`/`limpar_eventos_shm` retornam sucesso simulado. 🟢
- **Fallback Não-Workspace na Criação de Evento (`google_service.py:247-279`):** Quando o `POST ?conferenceDataVersion=1` falha com HTTP 400 mencionando `"conference"` ou HTTP 403 mencionando `"attendees"`, `"delegation"` ou `"forbiddenforserviceaccounts"`, `criar_evento` remove `conferenceData` e `attendees`, adiciona `Participantes` e eventual link manual na `description`/`location`, e reenvia `POST /calendars/{calendar_id}/events`. 🟢
- **Resiliência a Falhas Externas e de Auditoria (`services.py:156-157, 285-286, 402-403, 533-547, 628-664, 700-707`):** Exceções em `GoogleCalendarService`, `TimelineEvent.objects.create` ou `ForensicAuditService.registrar_evento` são capturadas e logadas (`logger.warning` / `logger.error`), preservando a persistência do agendamento local no banco. 🟢
- **Agendamento Avulso sem Pedido (`services.py:40, 138-139, 520, 615, 688`):** Quando `pedido=None`, o módulo omite a criação de `TimelineEvent` (já que `TimelineEvent.pedido` é obrigatório) e registra `ForensicAuditLog` na partição do `cliente` com `contrato=None`. 🟢
- **Resolução de Caminho Relativo da Service Account (`google_service.py:26-45`):** `_resolver_caminho_service_account()` tenta caminho absoluto, CWD, `BASE_DIR/sa_file`, `BASE_DIR/sa_file_sem_prefixo_backend` e `Path(BASE_DIR).parent/sa_file` antes de retornar `None`. 🟢

## Dependências
- **Internas:**
  - `apps.core.models.TimeStampedModel` e `apps.core.utils` (`get_client_ip`, `get_client_user_agent`): timestamps padrão e extração de IP/User-Agent forenses (`models.py:5`, `views.py:9`). 🟢
  - `apps.accounts.models` (`User`, `UserRole`): vínculo de organizador, participantes e verificação de papéis (`EMPRESA_ADMIN`, `EMPRESA_TECNICO`) (`services.py:473, 476`, `views.py:8`). 🟢
  - `apps.clientes.models.Cliente`, `apps.pedidos.models.Pedido`, `apps.ciclos.models.Ciclo`, `apps.tarefas.models.Tarefa`: associações opcionais/obrigatórias de negócio (`models.py:22-51`, `serializers.py:13-15`, `services.py:443`). 🟢
  - `apps.notificacoes` (`Notification`, `TimelineEvent`, `TipoEventoTimeline`, `NotificacaoConfigService`, `NotificacaoService`): governança declarativa dos 6 eventos `SCHEDULE_*`, alertas in-app, envio de e-mails transacionais e timeline do pedido (`services.py:20-22`, `config_service.py:478-575`). 🟢
  - `apps.contratos.forensic_service.ForensicAuditService` e `NivelRelevanciaAudit`: trilha pericial encadeada (nível `N2`) de criação, remarcação, atualização e cancelamento (`services.py:23-24`). 🟢
- **Externas e Infraestrutura:**
  - `requests` e `google-auth` (`google.oauth2.service_account`, `google.auth.transport.requests`): autenticação OAuth2 de Service Account (escopo `https://www.googleapis.com/auth/calendar`) e chamadas REST à Google Calendar API v3 (`google_service.py:5, 12, 152-156`). 🟢
  - Variáveis de ambiente: `GOOGLE_CALENDAR_ID`, `GOOGLE_SERVICE_ACCOUNT_JSON`, `GOOGLE_SERVICE_ACCOUNT_FILE` (`google_service.py:21, 27, 48`). 🟢
  - Consumidor frontend: `frontend/src/api/client.ts:445-463` (`api.schedule.*`) e página administrativa `/admin/configuracoes/calendar` (`ConfiguracoesSistemaPage.tsx`, `Adendo 010`). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| UUID v4 como chave primária em `Agendamento`, `ParticipanteAgendamento` e `LembreteAgendamento` (enquanto `ConfiguracaoSchedule` usa singleton `id=1`) | `backend/apps/schedule/models.py:21, 117, 172, 203` | 🟢 |
| Desacoplamento da configuração do Google Calendar em singleton persistido no banco (`ConfiguracaoSchedule.get_solo()`), sobrepondo `GOOGLE_CALENDAR_ID` | `backend/apps/schedule/models.py:202-230`, `google_service.py:14-24`, `Adendo 010` | 🟢 |
| Integração via Service Account + HTTP `requests` direto (sem `google-api-python-client`) com fallback automático para contas Gmail/não-Workspace | `backend/apps/schedule/google_service.py:5, 142-279` | 🟢 |
| Régua determinística de 3 lembretes materializada na criação e disparada por CLI com `select_for_update()` (sem Celery) | `backend/apps/schedule/services.py:497-517, 721-845`, `ADR-013` | 🟢 |
| Governança declarativa compartilhada com `notificacoes` mantendo `SCHEDULE_LEMBRETE_15M` apenas in-app por padrão (`ativo_email=False`) | `backend/apps/notificacoes/config_service.py:478-575`, `services.py:762-839` | 🟢 |
| Auditoria dupla em `TimelineEvent` (visão do chamado) e `ForensicAuditLog` nível `N2` (cadeia criptográfica RFC 8785) | `backend/apps/schedule/services.py:132-157, 264-286, 382-403, 520-534`, `ADR-013` | 🟢 |

## Estado Interno

### Persistência (`backend/apps/schedule/models.py:20-230`, `migrations/0001_initial.py`, `0002_configuracaoschedule.py`) 🟢
- `shm_agendamento` (`Agendamento`): UUID PK, `cliente` (CASCADE), `pedido` (SET_NULL, null), `ciclo` (SET_NULL, null), `tarefa` (SET_NULL, null), `organizador` (PROTECT), `titulo` (150), `descricao`, `tipo` (`alinhamento`), `status` (`agendado`, `db_index=True`), `data_inicio` (`db_index=True`), `data_fim`, `duracao_minutos` (default `45`), `google_event_id` (`db_index=True`), `google_meet_link`, `google_sincronizado` (`False`), `motivo_cancelamento`, `criado_em`, `atualizado_em`.
- `shm_participante_agendamento` (`ParticipanteAgendamento`): UUID PK, `agendamento` (CASCADE), `usuario` (SET_NULL, null), `nome` (100), `email` (`EmailField`), `tipo` (`cliente`), `status_presenca` (`pendente`), `unique_together [("agendamento", "email")]`.
- `shm_lembrete_agendamento` (`LembreteAgendamento`): UUID PK, `agendamento` (CASCADE), `marco` (`24h`/`30m`/`15m`), `status` (`pendente`, `db_index=True`), `data_prevista`, `disparado_em`, `erro_mensagem`, `unique_together [("agendamento", "marco")]`.
- `shm_configuracao_schedule` (`ConfiguracaoSchedule`): Integer PK fixo `id=1`, `calendar_id` (default `"suporte-SHM"`), `atualizado_por` (SET_NULL, null), `criado_em`, `atualizado_em`.

### Máquinas de Estado (`state-machines.md §7–§9`, `models.py:14-18, 110-113, 163-168`) 🟢
- **`StatusAgendamento`:** `agendado` (inicial) → `cancelado` (`ScheduleService.cancelar_agendamento`). Os valores `em_andamento` e `realizado` foram confirmados para receber rotinas/endpoints próprios de transição (`questions.md#pergunta-17.2`; detalhamento de contratos mantido em `gaps.md`). 🟡
- **`StatusLembrete`:** `pendente` | `ignorado` (criação / remarcação) → `enviado` (`processar_lembretes_pendentes`) ou `ignorado` (se `now >= data_fim`) ou `cancelado` (`cancelar_agendamento`). O valor `falha` existe no enum para registro de falhas no despacho (`gaps.md`). 🟡
- **`StatusPresenca`:** inicializado sempre como `pendente`; `confirmado` e `recusado` confirmados para receber endpoints/rotinas próprias de RSVP (`questions.md#pergunta-17.2`; detalhamento de payloads em `gaps.md`). 🟡

### Catálogo dos 6 Eventos `SCHEDULE_*` em `CONFIGURACOES_PADRAO` (`backend/apps/notificacoes/config_service.py:478-575`) 🟢

| Código | E-mail | In-App | Emp. Admin | Emp. Téc. | Cli. Ger. | Cli. Anal. | Gestor | CCs | `nao_enviar_autor` | `bloqueado_edicao` |
|--------|:------:|:------:|:----------:|:---------:|:---------:|:----------:|:------:|:---:|:------------------:|:------------------:|
| `SCHEDULE_AGENDAMENTO_CRIADO` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `False` |
| `SCHEDULE_AGENDAMENTO_REMARCADO` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `False` |
| `SCHEDULE_LEMBRETE_24H` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `False` | `False` |
| `SCHEDULE_LEMBRETE_30M` | `True` | `True` | `True` | `True` | `True` | `True` | `False` | `False` | `False` | `False` |
| `SCHEDULE_LEMBRETE_15M` | `False` | `True` | `True` | `True` | `True` | `True` | `False` | `False` | `False` | `False` |
| `SCHEDULE_AGENDAMENTO_CANCELADO` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `True` | `False` |

## Observabilidade
- **Logging Python (`services.py:26`, `google_service.py:9`):**
  - `apps.schedule.services`: `logger.warning` para falhas em `TimelineEvent` e `ForensicAuditService` (`services.py:157, 286, 403, 534, 629, 658, 701`); `logger.error` para falhas na sincronização Google (`services.py:547, 664, 707`). 🟢
  - `apps.schedule.google_service`: `logger.info` em modo mock e remoção via `limpar_eventos_shm` (`google_service.py:191, 415`), `logger.warning` em falha de autenticação Service Account (`google_service.py:172`), `logger.error` em respostas HTTP não-2xx (`google_service.py:275, 281`) e `logger.exception` em exceções de rede/JSON (`google_service.py:288, 419`). 🟢
- **Auditoria Operacional e Forense:** `TimelineEvent` (`AGENDAMENTO_CRIADO`, `AGENDAMENTO_REMARCADO`, `AGENDAMENTO_CANCELADO`) e `ForensicAuditLog` N2 (`SCHEDULE_AGENDAMENTO_CRIADO`, `SCHEDULE_AGENDAMENTO_REMARCADO`, `SCHEDULE_AGENDAMENTO_ATUALIZADO`, `SCHEDULE_AGENDAMENTO_CANCELADO`) com `ip_origem` e `user_agent`. 🟢

## Riscos e Lacunas
- 🟢 **Bloqueio de `PUT`/`DELETE` e serializer dedicado em `PATCH` (`EC-SCH-01`, `EC-SCH-02`, `questions.md#pergunta-17.1`):** `AgendamentoViewSet` deve bloquear `PUT`/`DELETE` e adotar serializer dedicado de atualização em `PATCH`.
- 🟢 **Autorização, justificativa mínima e idempotência em `POST /cancelar/` (`EC-SCH-03`, `questions.md#pergunta-17.1`):** Restringir autorização a empresa/organizador e exigir justificativa mínima no cancelamento.
- 🟢 **Scheduler dedicado e correção de fuso local (`EC-SCH-05`, `EC-SCH-06`, `questions.md#pergunta-17.1, 18.1`):** Provisionar serviço periódico dedicado em `docker-compose.prod.yml` para `processar_lembretes_schedule` e aplicar `timezone.localtime()` nas strings de notificação.
- 🟢 **Fallback não-Workspace em `atualizar_evento` e remoção de `MagicMock` (`EC-SCH-07`, `questions.md#pergunta-17.1, 19.1`):** Implementar fallback não-Workspace em `GoogleCalendarService.atualizar_evento` e remover import de `unittest.mock.MagicMock` em produção.
- 🟡 **Rotinas/endpoints de `StatusAgendamento` (`em_andamento`, `realizado`) e `StatusPresenca` (`EC-SCH-04`, `questions.md#pergunta-17.2`):** Confirmados para implementação com rotinas/endpoints próprios; detalhamento de payloads e validações relacionais (`EC-SCH-08`) mantido em `gaps.md`.
