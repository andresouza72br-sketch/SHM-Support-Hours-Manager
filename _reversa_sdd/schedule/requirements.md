# Módulo `schedule` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `schedule` implementa a gestão de agendamentos e reuniões técnicas de suporte (`Agendamento`, `ParticipanteAgendamento`, `LembreteAgendamento`), a integração bidirecional com a Google Calendar API v3 e salas do Google Meet via Service Account (`GoogleCalendarService` e singleton `ConfiguracaoSchedule`), a régua determinística de 3 lembretes programados (`24h`, `30m`, `15m`) com disparo idempotente via CLI (`processar_lembretes_schedule`) e a emissão de alertas multicanal e trilha pericial imutável (`TimelineEvent` e `ForensicAuditLog` nível `N2`) no **SHM — Support Hours Manager** (`backend/apps/schedule/`) (`ADR-013`, `ADR-014`, `Adendo 010`). 🟢  
O módulo atende demandas de alinhamento de chamado, apresentação de orçamento, homologação/aceite, suporte emergencial e reuniões avulsas, aplicando isolamento multi-tenant para usuários de clientes, fallback operacional para contas Google não-Workspace ou ambientes sem credenciais (`mock_evt_*`), e governança declarativa integrada aos 6 eventos `SCHEDULE_*` da matriz de notificações. 🟢

## Responsabilidades
- Persistir as entidades do subsistema em `backend/apps/schedule/models.py:1-230`: `TipoEventoSchedule` (5 choices), `StatusAgendamento` (4 choices), `Agendamento` (`shm_agendamento`, UUID PK, `TimeStampedModel`, ordenação `["data_inicio"]`, FKs `cliente` CASCADE, `pedido` SET_NULL, `ciclo` SET_NULL, `tarefa` SET_NULL, `organizador` PROTECT), `TipoParticipante` (4 choices), `StatusPresenca` (3 choices), `ParticipanteAgendamento` (`shm_participante_agendamento`, `unique_together [("agendamento", "email")]`), `MarcoLembrete` (`24h`, `30m`, `15m`), `StatusLembrete` (5 choices), `LembreteAgendamento` (`shm_lembrete_agendamento`, `unique_together [("agendamento", "marco")]`) e `ConfiguracaoSchedule` (`shm_configuracao_schedule`, singleton `id=1`, `get_solo()`). 🟢
- Orquestrar o ciclo de vida operacional em `backend/apps/schedule/services.py:28-845`: `ScheduleService` (`_notificar_e_auditar_criacao`, `_notificar_e_auditar_remarcacao`, `_notificar_e_auditar_cancelamento`, `criar_agendamento`, `atualizar_agendamento`, `cancelar_agendamento`, `processar_lembretes_pendentes`). 🟢
- Encapsular a comunicação HTTP com a Google Calendar API v3 em `backend/apps/schedule/google_service.py:11-420`: `GoogleCalendarService` (`__init__`, `_resolver_caminho_service_account`, `obter_service_account_email`, `testar_conexao`, `_obter_sessao_autenticada`, `_tem_credenciais_configuradas`, `criar_evento`, `atualizar_evento`, `cancelar_evento`, `limpar_eventos_shm`). 🟢
- Expor API REST em `/api/v1/schedule/` (`backend/config/urls.py:44`, `backend/apps/schedule/urls.py:1-9`, `views.py:23-248`, `serializers.py:17-149`) através de `AgendamentoViewSet` (`/agendamentos/` + `@action` `cancelar` e `proxima`) e `ConfiguracaoScheduleViewSet` (`/configuracao/` + `@action` `diagnostico` e `testar-conexao`). 🟢
- Prover comando CLI de varredura de lembretes (`backend/apps/schedule/management/commands/processar_lembretes_schedule.py:7-16`), registrar `ScheduleConfig` (`apps.py:3-6`) e configurar `AgendamentoAdmin`, `ParticipanteAdmin` e `LembreteAdmin` no Django Admin (`admin.py:4-29`). 🟢

## Regras de Negócio
- **RN-SCH-01 — Cálculo automático de `data_fim` e `duracao_minutos`:** Em `Agendamento.save()` (`models.py:93-100`), se `data_inicio` existir e `data_fim` estiver ausente, calcula `data_fim = data_inicio + timedelta(minutes=duracao_minutos)`; se ambos existirem e a diferença positiva em minutos for `diff > 0`, sobrescreve `duracao_minutos = int(diff)`. Em `ScheduleService.criar_agendamento` (`services.py:430-431`), `data_fim` padrão também é derivado de `data_inicio + timedelta(minutes=duracao_minutos)` (padrão `45` min). 🟢
- **RN-SCH-02 — Validação de integridade relacional entre `cliente`, `pedido` e `ciclo`:** `ScheduleService.criar_agendamento` rejeita com `ValidationError` (HTTP 400) quando `pedido` informado possui `pedido.cliente_id != cliente.id` ou quando `ciclo` e `pedido` informados possuem `ciclo.pedido_id != pedido.id` (`services.py:433-439`). Caso `tarefa` seja passada como inteiro, busca `Tarefa.objects.filter(id=tarefa).first()` (`services.py:441-444`). 🟢
- **RN-SCH-03 — Cadastro deduplicado de participantes e inclusão obrigatória do organizador:** Na criação, `participantes` são deduplicados por `email.strip().lower()`, associados a `User` por `usuario` informado ou fallback `User.objects.filter(email__iexact=email).first()`, e, caso `organizador.email` ainda não esteja entre os cadastrados, o próprio organizador é inserido como `TipoParticipante.ORGANIZADOR` (`services.py:463-495`). 🟢
- **RN-SCH-04 — Régua determinística de 3 lembretes (`24h`, `30m`, `15m`) na criação:** `ScheduleService.criar_agendamento` cria sempre 3 registros em `LembreteAgendamento` (`24h`, `30m`, `15m` antes de `data_inicio`). Cada marco nasce como `StatusLembrete.PENDENTE` quando `prevista > now` **ou** quando `now < data_inicio and marco == MarcoLembrete.MARCO_15M` (reuniões urgentes marcadas a menos de 15 minutos do início); nos demais casos nasce como `StatusLembrete.IGNORADO` (`services.py:497-517`). 🟢
- **RN-SCH-05 — Recálculo de lembretes e trilha de auditoria na atualização/remarcação:** `ScheduleService.atualizar_agendamento` só recalcula lembretes (`status__in=[PENDENTE, IGNORADO]`) quando `data_inicio` é efetivamente alterada (`horario_alterado=True`), definindo `PENDENTE` se `data_prevista > now` ou `IGNORADO` caso contrário, gravando `TimelineEvent(AGENDAMENTO_REMARCADO)` (se houver `pedido`) e chamando `_notificar_e_auditar_remarcacao` (`ForensicAuditLog` N2 `SCHEDULE_AGENDAMENTO_REMARCADO`). Quando `data_inicio` não muda, registra apenas `ForensicAuditLog` N2 `SCHEDULE_AGENDAMENTO_ATUALIZADO` e propaga o `PATCH` para o Google Calendar se `agendamento.google_sincronizado` for `True` (`services.py:578-666`). 🟢
- **RN-SCH-06 — Cancelamento, invalidação de lembretes e auditoria pericial:** `ScheduleService.cancelar_agendamento` altera `agendamento.status = CANCELADO`, persiste `motivo_cancelamento`, atualiza apenas lembretes `PENDENTE` para `CANCELADO`, grava `TimelineEvent(AGENDAMENTO_CANCELADO)` (se vinculado a `pedido`), solicita remoção no Google Calendar via `cancelar_evento` (se `google_sincronizado=True`), dispara notificações via `SCHEDULE_AGENDAMENTO_CANCELADO` e registra `ForensicAuditLog` N2 (`SCHEDULE_AGENDAMENTO_CANCELADO`), repassando `justificativa` ao motor forense apenas quando `len(motivo_texto) >= 10` (`services.py:289-403, 669-718`). 🟢
- **RN-SCH-07 — Isolamento multi-tenant e regras de acesso em `AgendamentoViewSet`:** Usuários internos (`is_empresa` ou `EMPRESA_ADMIN`/`EMPRESA_TECNICO`) listam todos os agendamentos (com filtro opcional `?cliente=`) e podem criar para qualquer cliente; usuários de cliente sem vínculo `user.cliente` recebem queryset vazio (`qs.none()`), enxergam apenas `cliente=user.cliente` e recebem `PermissionDenied` (HTTP 403) ao tentar criar agendamento para outro cliente (`views.py:32-46, 90-94`). Em `partial_update`, exige-se usuário da empresa ou `agendamento.organizador == user` (`views.py:128-131`). 🟢
- **RN-SCH-08 — Governança declarativa de notificações (`SCHEDULE_*`), união de participantes e supressão do autor:** Criação, remarcação, cancelamento e os 3 lembretes consultam `NotificacaoConfigService.resolver_destinatarios_evento` para os 6 códigos `SCHEDULE_AGENDAMENTO_CRIADO`, `SCHEDULE_AGENDAMENTO_REMARCADO`, `SCHEDULE_AGENDAMENTO_CANCELADO`, `SCHEDULE_LEMBRETE_24H`, `SCHEDULE_LEMBRETE_30M` e `SCHEDULE_LEMBRETE_15M` (`config_service.py:478-575`). Para in-app, une `dests_cfg` aos participantes com `usuario__isnull=False` e aplica supressão hardcoded do `organizador`/`autor` na criação, remarcação e cancelamento (`services.py:69-75, 202-208, 323-329`). Para e-mail, une os e-mails de todos os `participantes` aos de `dests_cfg` e aplica `nao_enviar_autor` para remover o e-mail do autor/organizador de `emails_dest` e `emails_cc` (`services.py:92-130, 225-262, 346-380`). 🟢
- **RN-SCH-09 — Integração Google Calendar / Meet, modo simulação e fallback não-Workspace:** `GoogleCalendarService` resolve `calendar_id` na ordem: argumento explícito → `ConfiguracaoSchedule.get_solo().calendar_id` → `GOOGLE_CALENDAR_ID` (default `"suporte-SHM"`) (`google_service.py:14-24`). Sem credenciais (`GOOGLE_SERVICE_ACCOUNT_JSON` / `GOOGLE_SERVICE_ACCOUNT_FILE`), opera em modo simulação retornando `mock_evt_<agendamento.id>` e mantendo eventual `google_meet_link` manual (descartando placeholders `"meet.google.com/shm-"`). Com credenciais, envia `POST ?conferenceDataVersion=1` solicitando `hangoutsMeet` + `attendees`; em HTTP 400 (`conference`) ou HTTP 403 (`attendees`/`delegation`/`forbiddenforserviceaccounts`), executa fallback não-Workspace reenviando sem `conferenceData`/`attendees` e incorporando participantes e eventual link manual em `description`/`location` (`google_service.py:185-279`). 🟢
- **RN-SCH-10 — Configuração singleton da agenda corporativa e sigilo da Service Account:** `GET /api/v1/schedule/configuracao/diagnostico/` é acessível a qualquer usuário autenticado (permitindo o link de inscrição `google_subscribe_url`), porém oculta `service_account_email` (`None`) quando o solicitante não é `EMPRESA_ADMIN`/`is_superuser`. `PATCH /configuracao/diagnostico/` e `POST /configuracao/testar-conexao/` são restritos a administradores da empresa (`views.py:187-248`). 🟢
- **RN-SCH-11 — Disparo idempotente de lembretes e redirecionamento direto ao Meet no marco `15m`:** `ScheduleService.processar_lembretes_pendentes` busca lembretes `PENDENTE` com `data_prevista <= now` de agendamentos `AGENDADO` e adquire lock por registro em `transaction.atomic()` com `select_for_update()`. Se `now >= agendamento.data_fim`, marca `IGNORADO`; caso contrário, dispara in-app (`bulk_create`) e e-mail conforme `SCHEDULE_LEMBRETE_{24H,30M,15M}`, marcando `status=ENVIADO` e `disparado_em=now`. No marco `15m`, caso exista `google_meet_link`, o campo `url` da `Notification` aponta diretamente para a sala do Meet em vez de `/schedule?agendamento={id}` (`services.py:721-845`). 🟢
- **RN-SCH-12 — Hardening de API, fuso local, scheduler produtivo e ciclo de vida completo (`EC-SCH-01` a `EC-SCH-10`, Spec alvo):** (1) `AgendamentoViewSet` deve bloquear `PUT`/`DELETE`, adotar serializer dedicado em `PATCH`, restringir autorização e exigir justificativa mínima em `POST /agendamentos/{id}/cancelar/`; (2) corrigir `timezone.localtime()` nas mensagens e implementar fallback não-Workspace em `GoogleCalendarService.atualizar_evento` (removendo `MagicMock` em produção); (3) provisionar serviço periódico dedicado em `docker-compose.prod.yml` para `processar_lembretes_schedule`; (4) implementar rotinas/endpoints próprios de transição para `StatusAgendamento` (`em_andamento`, `realizado`) e `StatusPresenca` (RSVP) *(validado em `_reversa_sdd/questions.md#pergunta-17, 18.1, 19.1`, 2026-12-16; detalhamento específico dos novos endpoints de transição em `gaps.md` 🟡)*. 🟢 / 🟡

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-SCH-01 | Listar e filtrar agendamentos em `GET /api/v1/schedule/agendamentos/` com isolamento multi-tenant (`views.py:26-73`). 🟢 | Must | Clientes enxergam apenas agendamentos de `user.cliente`; equipe empresa enxerga todos e pode filtrar por `cliente`, `pedido`, `ciclo`, `status`, `tipo`, `data_inicio_apos` e `data_inicio_antes`, ordenados por `data_inicio`. |
| RF-SCH-02 | Criar agendamento completo via `POST /api/v1/schedule/agendamentos/` (`views.py:79-118`, `services.py:406-557`). 🟢 | Must | Valida payload (`CriarAgendamentoSerializer`), vínculo `pedido`/`cliente`/`ciclo`, cria `Agendamento`, `ParticipanteAgendamento` (incluindo organizador), 3 `LembreteAgendamento`, `TimelineEvent` (se `pedido`), evento no Google Calendar/Meet, notificações (`SCHEDULE_AGENDAMENTO_CRIADO`) e `ForensicAuditLog` N2, retornando HTTP 201. |
| RF-SCH-03 | Atualizar e remarcar agendamento via `PATCH /api/v1/schedule/agendamentos/{id}/` (`views.py:120-147`, `services.py:560-666`). 🟢 | Must | Restrito a equipe da empresa ou `agendamento.organizador`; atualiza campos, recalcula lembretes (`PENDENTE`/`IGNORADO`) e dispara `TimelineEvent`, `SCHEDULE_AGENDAMENTO_REMARCADO` e `ForensicAuditLog` quando `data_inicio` muda, além de atualizar o Google Calendar se sincronizado. |
| RF-SCH-04 | Cancelar agendamento via `POST /api/v1/schedule/agendamentos/{id}/cancelar/` (`views.py:149-162`, `services.py:669-718`). 🟢 | Must | Marca `status=cancelado`, grava `motivo_cancelamento`, cancela lembretes `PENDENTE`, grava `TimelineEvent(AGENDAMENTO_CANCELADO)`, remove evento no Google Calendar, notifica (`SCHEDULE_AGENDAMENTO_CANCELADO`) e registra `ForensicAuditLog` N2. |
| RF-SCH-05 | Consultar próximo compromisso futuro via `GET /api/v1/schedule/agendamentos/proxima/` (`views.py:164-175`). 🟢 | Should | Retorna o primeiro agendamento do queryset do usuário com `status=agendado` e `data_fim >= now` ordenado por `data_inicio`, ou `null` com HTTP 200 caso inexistente. |
| RF-SCH-06 | Consultar diagnóstico e configurar `calendar_id` singleton em `/api/v1/schedule/configuracao/diagnostico/` (`views.py:187-231`). 🟢 | Must | `GET` retorna `calendar_id`, `google_subscribe_url`, `modo_operacao`, `service_account_configurada` e `service_account_email` (apenas para admin empresa); `PATCH` restrito a `EMPRESA_ADMIN`/`is_superuser` atualiza `ConfiguracaoSchedule.get_solo()` registrando `atualizado_por`. |
| RF-SCH-07 | Executar healthcheck ativo da Google Calendar API em `POST /api/v1/schedule/configuracao/testar-conexao/` (`views.py:233-248`, `google_service.py:63-140`). 🟢 | Should | Restrito a `EMPRESA_ADMIN`/`is_superuser`; retorna status `mock_desenvolvimento` (sem credenciais), `conectado` (HTTP 200 + `summary`/`timeZone`/`accessRole`), `erro` (HTTP != 200 + sugestão) ou `timeout` (408). |
| RF-SCH-08 | Integrar criação, atualização, exclusão e limpeza de eventos com a Google Calendar API v3 (`google_service.py:185-420`). 🟢 | Must | Opera em modo simulação sem credenciais, cria evento com `hangoutsMeet` + `attendees` e aplica fallback automático não-Workspace em HTTP 400/403; permite `atualizar_evento`, `cancelar_evento` e `limpar_eventos_shm`. |
| RF-SCH-09 | Processar lembretes escalonados (`24h`, `30m`, `15m`) de forma idempotente via `processar_lembretes_pendentes` e comando CLI (`services.py:721-845`, `processar_lembretes_schedule.py`). 🟢 | Must | Bloqueia cada lembrete com `select_for_update()`, ignora reuniões já encerradas (`now >= data_fim`), despacha in-app e e-mail pelos eventos `SCHEDULE_LEMBRETE_*` (sem suprimir o organizador por padrão) e marca `ENVIADO` com `disparado_em`. |
| RF-SCH-10 | Expor gestão de `Agendamento`, `ParticipanteAgendamento` e `LembreteAgendamento` no Django Admin (`admin.py:4-29`). 🟢 | Could | `AgendamentoAdmin` exibe inlines de participantes e lembretes (somente-leitura) com filtros e busca por título/descrição/IDs Google. |
| RF-SCH-11 | Hardening da API em `AgendamentoViewSet` e `GoogleCalendarService`: bloquear `PUT`/`DELETE`, validar `PATCH` com serializer dedicado, restringir `/cancelar/` com justificativa mínima e implementar fallback não-Workspace em `atualizar_evento` (`questions.md#pergunta-17.1`). 🟢 | Must | `PUT`/`DELETE` bloqueados (`405`), `PATCH` aceita ISO string via serializer, `/cancelar/` protegido com justificativa mínima e `atualizar_evento` resiliente a contas não-Workspace. |
| RF-SCH-12 | Automação periódica em produção (`processar_lembretes_schedule`), `timezone.localtime()` nas mensagens e rotinas/endpoints para `StatusAgendamento` (`em_andamento`/`realizado`) e `StatusPresenca` (`questions.md#pergunta-17.1, 17.2, 18.1`). 🟢 | Should | Serviço periódico dedicado configurado em `docker-compose.prod.yml`, horários exibidos no fuso local e transições de status/RSVP especificadas. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança e Multi-Tenancy | Autenticação obrigatória (`IsAuthenticated`), isolamento de `get_queryset` e `create` por `user.cliente`, restrição de `partial_update` a equipe/organizador, restrição de `PATCH /configuracao/diagnostico/` e `testar-conexao` a `EMPRESA_ADMIN`/`is_superuser` e ocultação de `service_account_email` para clientes/técnicos | `backend/apps/schedule/views.py:24, 32-46, 90-94, 128-131, 189-243` | 🟢 |
| Atomicidade e Concorrência | Operações de criação, atualização e cancelamento protegidas por `@transaction.atomic`; processamento de lembretes isolado por transação individual com `select_for_update()` garantindo idempotência contra disparo duplicado | `backend/apps/schedule/services.py:406, 560, 669, 741-748` | 🟢 |
| Performance e Timeouts | `select_related("cliente", "pedido", "ciclo", "organizador")` + `prefetch_related("participantes", "lembretes")` em `AgendamentoViewSet`; `db_index=True` em `status`, `data_inicio`, `google_event_id` e `LembreteAgendamento.status`; timeouts explícitos de `8s` (`testar_conexao` e `limpar_eventos_shm` DELETE) e `10s` (`criar_evento`, `atualizar_evento`, `cancelar_evento`, `limpar_eventos_shm` GET) | `backend/apps/schedule/views.py:28-30`, `backend/apps/schedule/models.py:71, 73, 78, 185`, `backend/apps/schedule/google_service.py:87, 229, 265, 329, 362, 388, 412` | 🟢 |
| Resiliência e Degradação Graciosa | Operação determinística em modo simulação (`mock_evt_*`) quando não há credenciais Google; fallback automático não-Workspace em HTTP 400/403; falhas em `GoogleCalendarService`, `TimelineEvent` ou `ForensicAuditService` são capturadas e logadas sem abortar a transação principal de agendamento | `backend/apps/schedule/google_service.py:71-81, 190-198, 247-279`, `backend/apps/schedule/services.py:156-157, 285-286, 402-403, 533-547, 628-664, 700-707` | 🟢 |
| Auditabilidade Forense | Captura de `ip_origem` e `user_agent` nos endpoints HTTP (`create`, `partial_update`, `cancelar`), gravação de `TimelineEvent` vinculado a `pedido`/`agendamento` e registro encadeado em `ForensicAuditLog` nível `N2` (RFC 8785 / SHA-256) | `backend/apps/schedule/views.py:95-96, 132-133, 153-154`, `backend/apps/schedule/services.py:133-157, 265-286, 383-403, 520-534, 615-658, 688-701` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Criação de agendamento por técnico com lembretes, Meet, Timeline e auditoria N2
Dado que um técnico autenticado solicita POST /api/v1/schedule/agendamentos/ para um cliente e pedido válidos com data_inicio 48h no futuro e 1 participante
Quando o agendamento é processado pelo ScheduleService.criar_agendamento
Então o sistema cria o Agendamento com status "agendado", cadastra o participante + o organizador sem duplicação e gera 3 LembreteAgendamento (24h, 30m, 15m) com status "pendente"
E sincroniza com GoogleCalendarService (ou emite mock_evt_<id>), grava TimelineEvent(AGENDAMENTO_CRIADO), dispara Notification/e-mail via SCHEDULE_AGENDAMENTO_CRIADO e registra ForensicAuditLog N2 com IP e User-Agent.

# Cenário 2: Isolamento multi-tenant e validação relacional na criação
Dado que um usuário pertencente ao Cliente A envia POST /api/v1/schedule/agendamentos/ informando o Cliente B
Quando AgendamentoViewSet.create valida os dados
Então a API retorna HTTP 403 Forbidden
E quando um pedido informado não pertence ao cliente ou um ciclo não pertence ao pedido informado
Então ScheduleService.criar_agendamento lança ValidationError retornando HTTP 400 Bad Request.

# Cenário 3: Reunião urgente (menos de 15 minutos) e recálculo na remarcação
Dado um agendamento criado com data_inicio 10 minutos no futuro
Quando ScheduleService.criar_agendamento gera a régua de lembretes
Então os marcos 24h e 30m nascem com status "ignorado" e o marco 15m nasce como "pendente"
E quando o agendamento é remarcado para 72h no futuro com alteração de data_inicio
Então os lembretes pendentes/ignorados são recalculados para "pendente", registra-se TimelineEvent(AGENDAMENTO_REMARCADO), notifica-se via SCHEDULE_AGENDAMENTO_REMARCADO e atualiza-se o evento no Google Calendar.

# Cenário 4: Cancelamento de agendamento e invalidação de lembretes
Dado um agendamento ativo com lembretes pendentes e evento sincronizado no Google Calendar
Quando um usuário autorizado envia POST /api/v1/schedule/agendamentos/{id}/cancelar/ com motivo "Cliente solicitou reagendamento"
Então o agendamento passa para status "cancelado" com o motivo gravado, os lembretes pendentes passam para "cancelado", o evento é removido no Google Calendar
E são gerados TimelineEvent(AGENDAMENTO_CANCELADO), notificações (SCHEDULE_AGENDAMENTO_CANCELADO) e ForensicAuditLog N2 com justificativa >= 10 caracteres.

# Cenário 5: Disparo idempotente de lembretes e redirecionamento para o Google Meet (15m)
Dado que existem lembretes pendentes com data_prevista <= now para um agendamento ainda "agendado" e não encerrado (now < data_fim)
Quando o comando python manage.py processar_lembretes_schedule é executado duas vezes seguidas
Então apenas a primeira execução envia notificações in-app e e-mails (usando link direto do Google Meet na Notification do marco 15m) e marca status="enviado" com disparado_em
E a segunda execução não reenvia nenhum lembrete, marcando como "ignorado" caso now >= agendamento.data_fim.

# Cenário 6: Fallback não-Workspace na criação do evento no Google Calendar
Dado que GoogleCalendarService possui credenciais Service Account válidas mas a conta Google retorna HTTP 400 ("conference") ou HTTP 403 ("forbiddenForServiceAccounts")
Quando criar_evento tenta criar o evento com conferenceData e attendees
Então o serviço executa fallback automático enviando POST sem conferenceData e attendees, anexando participantes e link manual na description/location
E retorna success=True com o google_event_id criado no fallback.

# Cenário 7: Diagnóstico, atualização singleton e healthcheck do Google Calendar
Dado que um usuário cliente consulta GET /api/v1/schedule/configuracao/diagnostico/
Quando a resposta é retornada
Então o payload inclui calendar_id e google_subscribe_url mas retorna service_account_email=null
E se o cliente tentar PATCH /configuracao/diagnostico/ ou POST /configuracao/testar-conexao/ recebe HTTP 403 Forbidden
Enquanto um EMPRESA_ADMIN consegue alterar o calendar_id em ConfiguracaoSchedule (id=1) e executar o healthcheck ativo.

# Cenário 8: Consulta do próximo agendamento futuro
Dado que existem agendamentos passados, cancelados e um agendamento futuro com status "agendado" e data_fim >= now
Quando o usuário consulta GET /api/v1/schedule/agendamentos/proxima/
Então a API retorna HTTP 200 com o próximo agendamento futuro mais próximo de data_inicio (ou null se não houver nenhum).
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-SCH-01, RF-SCH-02, RF-SCH-03, RF-SCH-04 — CRUD operacional, isolamento multi-tenant, remarcação e cancelamento | Must | Núcleo funcional do módulo consumido diretamente pelas telas de Schedule/Chamados do frontend |
| RF-SCH-08, RF-SCH-09 — Sincronização Google Calendar/Meet e motor idempotente de lembretes (`24h`/`30m`/`15m`) | Must | Propósito central definido na `ADR-013` (redução de no-show e automação de salas Meet) |
| RF-SCH-06 — Diagnóstico e parametrização singleton de `ConfiguracaoSchedule` | Must | Essencial para configuração e inscrição da agenda corporativa na tela `/admin/configuracoes/calendar` (`Adendo 010`) |
| RF-SCH-05, RF-SCH-07 — Endpoint `proxima` e healthcheck ativo `testar-conexao` | Should | Recursos operacionais de conveniência na dashboard e diagnóstico administrativo |
| RF-SCH-10 — Registro no Django Admin | Could | Ferramenta auxiliar de suporte interno fora do fluxo principal da SPA |
| RF-SCH-11, RF-SCH-12 — Hardening de API, fuso local, cron produtivo e transições de status | Must / Should | Bloqueio de `PUT`/`DELETE`, `PATCH` via serializer, `/cancelar/` seguro, `timezone.localtime()`, cron dedicado e endpoints RSVP/status (`questions.md#pergunta-17, 18.1`). 🟢 |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/schedule/models.py` | `TipoEventoSchedule`, `StatusAgendamento`, `Agendamento`, `TipoParticipante`, `StatusPresenca`, `ParticipanteAgendamento`, `MarcoLembrete`, `StatusLembrete`, `LembreteAgendamento`, `ConfiguracaoSchedule` | 🟢 |
| `backend/apps/schedule/services.py` | `ScheduleService` (`_notificar_e_auditar_criacao`, `_notificar_e_auditar_remarcacao`, `_notificar_e_auditar_cancelamento`, `criar_agendamento`, `atualizar_agendamento`, `cancelar_agendamento`, `processar_lembretes_pendentes`) | 🟢 |
| `backend/apps/schedule/google_service.py` | `GoogleCalendarService` (`__init__`, `_resolver_caminho_service_account`, `obter_service_account_email`, `testar_conexao`, `_obter_sessao_autenticada`, `_tem_credenciais_configuradas`, `criar_evento`, `atualizar_evento`, `cancelar_evento`, `limpar_eventos_shm`) | 🟢 |
| `backend/apps/schedule/views.py` | `AgendamentoViewSet`, `ConfiguracaoScheduleViewSet` | 🟢 |
| `backend/apps/schedule/serializers.py` | `ParticipanteAgendamentoSerializer`, `LembreteAgendamentoSerializer`, `AgendamentoListSerializer`, `AgendamentoDetailSerializer`, `ParticipanteInputSerializer`, `CriarAgendamentoSerializer`, `ConfiguracaoScheduleSerializer`, `AtualizarConfiguracaoScheduleSerializer` | 🟢 |
| `backend/apps/schedule/urls.py` | `router` (`/agendamentos/`, `/configuracao/`) | 🟢 |
| `backend/apps/schedule/admin.py` | `ParticipanteInline`, `LembreteInline`, `AgendamentoAdmin`, `ParticipanteAdmin`, `LembreteAdmin` | 🟢 |
| `backend/apps/schedule/apps.py` | `ScheduleConfig` | 🟢 |
| `backend/apps/schedule/management/commands/processar_lembretes_schedule.py` | `Command` (`processar_lembretes_schedule`) | 🟢 |
| `backend/apps/schedule/migrations/0001_initial.py` | Criação de `Agendamento`, `LembreteAgendamento`, `ParticipanteAgendamento` | 🟢 |
| `backend/apps/schedule/migrations/0002_configuracaoschedule.py` | Criação de `ConfiguracaoSchedule` | 🟢 |
| `backend/apps/notificacoes/config_service.py` | Entradas `SCHEDULE_*` em `CONFIGURACOES_PADRAO` (linhas 478–575) | 🟢 |
| `backend/tests/test_schedule_models.py` | Testes unitários de `Agendamento`, `ParticipanteAgendamento`, `LembreteAgendamento` | 🟢 |
| `backend/tests/test_schedule_api.py` | Testes REST de listagem, isolamento multi-tenant, criação, cancelamento e `proxima` | 🟢 |
| `backend/tests/test_schedule_lembretes.py` | Testes de criação de marcos, reunião urgente (`15m`) e idempotência | 🟢 |
| `backend/tests/test_schedule_notificacoes_e_auditoria.py` | Testes de notificações in-app/e-mail, toggles, `TimelineEvent` e `ForensicAuditLog` | 🟢 |
| `backend/tests/test_schedule_configuracao_models.py` | Testes do singleton `ConfiguracaoSchedule.get_solo()` | 🟢 |
| `backend/tests/test_schedule_configuracao_views.py` | Testes de permissões e respostas de `/configuracao/diagnostico/` e `testar-conexao/` | 🟢 |
| `backend/tests/test_google_calendar_service.py` | Testes de `criar_evento`, `atualizar_evento`, `cancelar_evento` e falhas HTTP | 🟢 |
| `backend/tests/test_google_calendar_diagnostico.py` | Testes de prioridade de `calendar_id` e `testar_conexao` (mock, 200, 403, timeout) | 🟢 |
| `frontend/src/api/client.ts` | Namespace `api.schedule` (linhas 445–463) | 🟢 |
