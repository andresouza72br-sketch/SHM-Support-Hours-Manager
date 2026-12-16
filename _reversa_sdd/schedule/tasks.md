# Módulo `schedule` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências Python instaladas (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `requests`, `google-auth`, `pytz`/`zoneinfo` configurados em `TIME_ZONE = "America/Sao_Paulo"`). 🟢
- [ ] Módulos dependentes disponíveis: `core` (`TimeStampedModel`, `get_client_ip`, `get_client_user_agent`), `accounts` (`AUTH_USER_MODEL`, `UserRole`), `clientes` (`Cliente`), `pedidos` (`Pedido`), `ciclos` (`Ciclo`), `tarefas` (`Tarefa`), `notificacoes` (`Notification`, `TimelineEvent`, `TipoEventoTimeline`, `NotificacaoConfigService`, `NotificacaoService`) e `contratos` (`ForensicAuditService`, `NivelRelevanciaAudit`). 🟢
- [ ] App `apps.schedule` registrado em `INSTALLED_APPS` (`backend/config/settings.py:60`) e roteado em `/api/v1/schedule/` (`backend/config/urls.py:44`). 🟢
- [ ] Variáveis de ambiente de integração Google documentadas: `GOOGLE_CALENDAR_ID` (fallback `"suporte-SHM"`), `GOOGLE_SERVICE_ACCOUNT_JSON` e/ou `GOOGLE_SERVICE_ACCOUNT_FILE`. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar models `Agendamento`, `ParticipanteAgendamento`, `LembreteAgendamento`, `ConfiguracaoSchedule` e enums (`migrations` `0001`–`0002`)**
  - Origem no legado: `backend/apps/schedule/models.py:1-230`, `backend/apps/schedule/migrations/0001_initial.py`, `backend/apps/schedule/migrations/0002_configuracaoschedule.py`
  - Critério de pronto: Tabelas `shm_agendamento`, `shm_participante_agendamento`, `shm_lembrete_agendamento` e `shm_configuracao_schedule` criadas com UUID PKs (exceto singleton `id=1`), `unique_together` de participante e lembrete, cálculo automático de `data_fim`/`duracao_minutos` em `Agendamento.save()` e método `ConfiguracaoSchedule.get_solo()`.
  - Confiança: 🟢

- [ ] **T-02 — Implementar autenticação Service Account, resolução de credenciais e healthcheck em `GoogleCalendarService`**
  - Origem no legado: `backend/apps/schedule/google_service.py:11-183`
  - Critério de pronto: `__init__` prioriza `calendar_id` explícito → `ConfiguracaoSchedule.get_solo().calendar_id` → `GOOGLE_CALENDAR_ID`; `_resolver_caminho_service_account` localiza arquivo em múltiplos diretórios base; `obter_service_account_email` extrai `client_email`; `_obter_sessao_autenticada` autentica escopo `calendar`; `testar_conexao` retorna diagnósticos `mock_desenvolvimento`, `conectado`, `erro` e `timeout` (8s).
  - Confiança: 🟢

- [ ] **T-03 — Implementar operações de eventos na Google Calendar API v3 (`criar_evento`, `atualizar_evento`, `cancelar_evento`, `limpar_eventos_shm`)**
  - Origem no legado: `backend/apps/schedule/google_service.py:185-420`
  - Critério de pronto: `criar_evento` opera em modo simulação (`mock_evt_<id>`) sem credenciais, envia `POST ?conferenceDataVersion=1` (`hangoutsMeet` + `attendees`) quando autenticado e aciona fallback não-Workspace em HTTP 400 (`conference`) ou HTTP 403 (`attendees`/`delegation`/`forbiddenforserviceaccounts`); `atualizar_evento` (`PATCH`), `cancelar_evento` (`DELETE`) e `limpar_eventos_shm` funcionais com timeouts de 8s/10s.
  - Confiança: 🟢

- [ ] **T-04 — Implementar `ScheduleService.criar_agendamento` e `_notificar_e_auditar_criacao`**
  - Origem no legado: `backend/apps/schedule/services.py:31-157, 406-557`
  - Critério de pronto: Em `@transaction.atomic`, valida vínculo `cliente`/`pedido`/`ciclo`, resolve `tarefa`, cria `Agendamento`, cadastra participantes deduplicados (+ `organizador`), gera 3 `LembreteAgendamento` (`24h`, `30m`, `15m` com exceção de reunião urgente `<15m`), grava `TimelineEvent(AGENDAMENTO_CRIADO)` (se `pedido`), sincroniza Google Calendar, dispara in-app/e-mail via `SCHEDULE_AGENDAMENTO_CRIADO` e audita no `ForensicAuditService` (N2).
  - Confiança: 🟢

- [ ] **T-05 — Implementar `ScheduleService.atualizar_agendamento` e `_notificar_e_auditar_remarcacao`**
  - Origem no legado: `backend/apps/schedule/services.py:160-286, 560-666`
  - Critério de pronto: Atualiza campos do agendamento, detecta mudança em `data_inicio` para recalcular lembretes `PENDENTE`/`IGNORADO`, registrar `TimelineEvent(AGENDAMENTO_REMARCADO)`, disparar `SCHEDULE_AGENDAMENTO_REMARCADO` e auditar N2 (`SCHEDULE_AGENDAMENTO_REMARCADO` ou `SCHEDULE_AGENDAMENTO_ATUALIZADO`), além de atualizar o Google Calendar quando `google_sincronizado=True`.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `ScheduleService.cancelar_agendamento` e `_notificar_e_auditar_cancelamento`**
  - Origem no legado: `backend/apps/schedule/services.py:289-403, 669-718`
  - Critério de pronto: Altera status para `CANCELADO`, grava `motivo_cancelamento`, cancela lembretes `PENDENTE`, grava `TimelineEvent(AGENDAMENTO_CANCELADO)`, remove evento no Google Calendar, notifica via `SCHEDULE_AGENDAMENTO_CANCELADO` e registra `ForensicAuditLog` N2 (`justificativa` se `>= 10` chars).
  - Confiança: 🟢

- [ ] **T-07 — Implementar `ScheduleService.processar_lembretes_pendentes` e comando CLI `processar_lembretes_schedule`**
  - Origem no legado: `backend/apps/schedule/services.py:721-845`, `backend/apps/schedule/management/commands/processar_lembretes_schedule.py:1-16`
  - Critério de pronto: Varre lembretes `PENDENTE` com `data_prevista <= now` de agendamentos `AGENDADO`, bloqueia cada um com `transaction.atomic()` + `select_for_update()`, marca `IGNORADO` se `now >= data_fim`, dispara `SCHEDULE_LEMBRETE_{24H,30M,15M}` (com link Meet direto no marco `15m`) e atualiza `status=ENVIADO` e `disparado_em=now`.
  - Confiança: 🟢

- [ ] **T-08 — Implementar os 8 serializers de leitura, escrita e configuração**
  - Origem no legado: `backend/apps/schedule/serializers.py:1-149`
  - Critério de pronto: `ParticipanteAgendamentoSerializer`, `LembreteAgendamentoSerializer`, `AgendamentoListSerializer`, `AgendamentoDetailSerializer`, `ParticipanteInputSerializer`, `CriarAgendamentoSerializer`, `ConfiguracaoScheduleSerializer` (com `google_subscribe_url`) e `AtualizarConfiguracaoScheduleSerializer` serializam e validam todos os campos esperados.
  - Confiança: 🟢

- [ ] **T-09 — Implementar `AgendamentoViewSet` com isolamento multi-tenant, filtros e actions `cancelar`/`proxima`**
  - Origem no legado: `backend/apps/schedule/views.py:23-175`
  - Critério de pronto: `get_queryset` isola `cliente=user.cliente` para não-empresa e suporta 7 query params; `create` valida empresa/tenant e extrai IP/User-Agent; `partial_update` restringe a empresa ou organizador; `cancelar` (POST) e `proxima` (GET) operacionais.
  - Confiança: 🟢

- [ ] **T-10 — Implementar `ConfiguracaoScheduleViewSet` (`diagnostico` e `testar-conexao`)**
  - Origem no legado: `backend/apps/schedule/views.py:178-248`
  - Critério de pronto: `GET /configuracao/diagnostico/` retorna dados públicos ocultando `service_account_email` de não-admins; `PATCH /configuracao/diagnostico/` e `POST /configuracao/testar-conexao/` exigem `EMPRESA_ADMIN`/`is_superuser` (HTTP 403 caso contrário).
  - Confiança: 🟢

- [ ] **T-11 — Configurar URLs, `ScheduleConfig` e Django Admin**
  - Origem no legado: `backend/apps/schedule/urls.py:1-9`, `backend/apps/schedule/apps.py:1-6`, `backend/apps/schedule/admin.py:1-29`, `backend/config/urls.py:44`
  - Critério de pronto: Rotas `/api/v1/schedule/agendamentos/` e `/api/v1/schedule/configuracao/` expostas e `AgendamentoAdmin` (com `ParticipanteInline` e `LembreteInline`), `ParticipanteAdmin` e `LembreteAdmin` ativos no Admin.
  - Confiança: 🟢

- [ ] **T-12 — Integrar eventos `SCHEDULE_*` em `notificacoes` e cliente HTTP no frontend**
  - Origem no legado: `backend/apps/notificacoes/config_service.py:478-575`, `frontend/src/api/client.ts:445-463`
  - Critério de pronto: Os 6 códigos `SCHEDULE_*` constam em `CONFIGURACOES_PADRAO` (com `SCHEDULE_LEMBRETE_15M` in-app-only por padrão) e `api.schedule.*` consome todos os endpoints do módulo.
  - Confiança: 🟢

- [ ] **T-13 — Implementar hardening de API, datas, fallback Calendar e novos endpoints (`questions.md#pergunta-17, 19.1`)**
  - Origem no legado: `backend/apps/schedule/views.py:23-163`, `backend/apps/schedule/services.py:41, 585-638, 721-845`, `backend/apps/schedule/google_service.py:176-183, 294-346`
  - Critério de pronto: Bloquear `PUT`/`DELETE` no `AgendamentoViewSet`, adotar serializer dedicado em `PATCH`, restringir autorização e exigir justificativa mínima em `/cancelar/`, aplicar `timezone.localtime()` nas mensagens, implementar fallback não-Workspace em `atualizar_evento`, remover `MagicMock` em produção e criar rotinas/endpoints de transição para `StatusAgendamento` (`em_andamento`/`realizado`) e `StatusPresenca`.
  - Confiança: 🟢 (contratos de payload dos novos endpoints RSVP/status detalhados em `gaps.md` 🟡)

## Tarefas de Teste

- [ ] **TT-01 — Testes unitários de models e relacionamentos (`Agendamento`, `Participante`, vínculo `Pedido`/`Ciclo`)**
  - Origem no legado: `backend/tests/test_schedule_models.py:1-140`
  - Critério de pronto: Valida duração padrão de 45 min, duração customizada, `ParticipanteAgendamento` e vínculo com `Pedido`/`Ciclo`.
- [ ] **TT-02 — Testes de API REST de agendamentos (`AgendamentoViewSet`)**
  - Origem no legado: `backend/tests/test_schedule_api.py:1-150`
  - Critério de pronto: Valida listagem de técnico, isolamento multi-tenant de cliente, bloqueio HTTP 403 ao criar para outro cliente, criação com mock Google, cancelamento e endpoint `proxima`.
- [ ] **TT-03 — Testes da régua de lembretes e idempotência**
  - Origem no legado: `backend/tests/test_schedule_lembretes.py:1-110`
  - Critério de pronto: Valida criação dos 3 marcos (`24h`, `30m`, `15m`), agendamento urgente (`15m` pendente, `24h`/`30m` ignorados) e disparo idempotente sem duplicidade.
- [ ] **TT-04 — Testes de notificações multicanal, toggles declarativos, `TimelineEvent` e `ForensicAuditLog` N2**
  - Origem no legado: `backend/tests/test_schedule_notificacoes_e_auditoria.py:1-540`
  - Critério de pronto: Valida criação, remarcação, cancelamento, lembretes (`24h`/`30m`/`15m`), respeito ao toggle `ativo_email`, propagação de IP/User-Agent e agendamento avulso sem `pedido` na partição do `cliente`.
- [ ] **TT-05 — Testes de `ConfiguracaoSchedule` e endpoints `/configuracao/diagnostico/` e `testar-conexao/`**
  - Origem no legado: `backend/tests/test_schedule_configuracao_models.py:1-30`, `backend/tests/test_schedule_configuracao_views.py:1-95`
  - Critério de pronto: Valida singleton `id=1`, ocultação de `service_account_email` para cliente, bloqueio HTTP 403 de `PATCH`/healthcheck para não-admin e alteração/teste por `EMPRESA_ADMIN`.
- [ ] **TT-06 — Testes do `GoogleCalendarService` (CRUD de eventos e healthcheck)**
  - Origem no legado: `backend/tests/test_google_calendar_service.py:1-130`, `backend/tests/test_google_calendar_diagnostico.py:1-85`
  - Critério de pronto: Valida criação com `hangoutsMeet`, falha de comunicação, atualização, cancelamento, prioridade de `calendar_id` e estados de `testar_conexao` (mock, 200, 403, timeout).
- [ ] **TT-07 — Testes de regressão das regras validadas (`EC-SCH-01` a `EC-SCH-10`)**
  - Critério de pronto: Validar `405` em `PUT`/`DELETE`, `PATCH /agendamentos/{id}/` com `data_inicio` ISO string via serializer, `/cancelar/` com guarda de organizador/empresa e justificativa mínima, `timezone.localtime()` nas mensagens e fallback não-Workspace em `atualizar_evento`. 🟢

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migrations `0001_initial` e `0002_configuracaoschedule` e inicializar singleton `ConfiguracaoSchedule`**
  - Origem no legado: `backend/apps/schedule/migrations/0001_initial.py`, `backend/apps/schedule/migrations/0002_configuracaoschedule.py`
  - Critério de pronto: Tabelas criadas e registro `id=1` acessível via `ConfiguracaoSchedule.get_solo()`.
  - Confiança: 🟢
- [ ] **TM-02 — Provisionar Service Account Google Calendar e agendamento periódico de `processar_lembretes_schedule` em produção**
  - Origem no legado: `backend/apps/schedule/google_service.py:26-60`, `docker-compose.prod.yml`
  - Critério de pronto: Credenciais (`GOOGLE_SERVICE_ACCOUNT_JSON` ou `GOOGLE_SERVICE_ACCOUNT_FILE`) montadas no container, agenda compartilhada com permissão de edição e serviço periódico dedicado no `docker-compose.prod.yml` executando `processar_lembretes_schedule` (`questions.md#pergunta-18.1`, 2026-12-16).
  - Confiança: 🟢

## Ordem Sugerida
1. **T-01 e TM-01** (models e migrations) — base estrutural de persistência.
2. **T-02 e T-03** (`GoogleCalendarService`) — camada externa necessária para o serviço de domínio.
3. **T-04 a T-07** (`ScheduleService` + comando CLI `processar_lembretes_schedule`) — lógica transacional, lembretes, notificações e auditoria.
4. **T-08 a T-12** (serializers, ViewSets, URLs, Admin, `CONFIGURACOES_PADRAO` e cliente frontend) — camada de exposição HTTP/UI.
5. **TT-01 a TT-07 e T-13/TM-02** — suíte de regressão e resolução das lacunas identificadas antes de ir a produção.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢 / 🟡)
- **Hardening de `AgendamentoViewSet` e `GoogleCalendarService` (`questions.md#pergunta-17.1`, 2026-12-16):** Bloquear `PUT`/`DELETE`, adotar serializer dedicado em `PATCH`, restringir autorização e exigir justificativa mínima em `POST /agendamentos/{id}/cancelar/`, corrigir `timezone.localtime()` nas strings e implementar fallback não-Workspace em `atualizar_evento` (além de remover `MagicMock` em produção — `pergunta-19.1`). 🟢
- **Serviço periódico dedicado em produção (`questions.md#pergunta-18.1`, 2026-12-16):** Executar `processar_lembretes_schedule` via serviço periódico dedicado no `docker-compose.prod.yml`. 🟢
- **Transições de `StatusAgendamento` e `StatusPresenca` (`questions.md#pergunta-17.2`, 2026-12-16):** Confirmados para receber rotinas/endpoints próprios de transição; detalhamento específico de contratos HTTP mantido como observação moderada em `_reversa_sdd/gaps.md`. 🟡
