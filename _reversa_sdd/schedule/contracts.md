# Módulo `schedule` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/schedule/` (`backend/config/urls.py:44`, `backend/apps/schedule/urls.py:4-8`). 🟢
- **Autenticação:** `Authorization: Bearer <access_token>` (`JWTAuthentication` ou `SessionAuthentication`, `IsAuthenticated` global; `views.py:24, 185`). 🟢
- **Isolamento Multi-Tenant:**
  - Usuários não-empresa (`not (is_empresa or role in [EMPRESA_ADMIN, EMPRESA_TECNICO])`) enxergam apenas agendamentos com `cliente=request.user.cliente` (ou queryset vazio se `user.cliente` for `None`) e só podem criar agendamentos para a própria empresa (`views.py:32-46, 90-94`). 🟢
  - `ConfiguracaoScheduleViewSet`: `GET /configuracao/diagnostico/` acessível a qualquer autenticado (ocultando `service_account_email` quando não-admin); `PATCH /configuracao/diagnostico/` e `POST /configuracao/testar-conexao/` exigem `EMPRESA_ADMIN` ou `is_superuser` (`views.py:187-248`). 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` (`settings.py:194-195`) aplicável a `GET /agendamentos/`. Actions `proxima`, `cancelar`, `diagnostico` e `testar-conexao` retornam objeto JSON direto. 🟢
- **Identificadores e Datas:** `Agendamento.id`, `ParticipanteAgendamento.id` e `LembreteAgendamento.id` são **UUID v4** (`models.py:21, 117, 172`); datas seguem formato ISO 8601 com fuso horário. 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/schedule/agendamentos/`
Lista os agendamentos visíveis ao usuário autenticado ordenados por `data_inicio` crescente (`AgendamentoViewSet.list`, `views.py:26-73`, `serializers.py:52-95`). 🟢

- **Permissão:** `IsAuthenticated` (isolado por `cliente` para usuários não-empresa). 🟢
- **Query Params:**
  - `cliente`: ID do cliente (aplicado somente quando o usuário é da empresa, `views.py:43-45`). 🟢
  - `pedido`: ID do pedido (`pedido_id`). 🟢
  - `ciclo`: ID do ciclo (`ciclo_id`). 🟢
  - `status`: `agendado` | `em_andamento` | `realizado` | `cancelado`. 🟢
  - `tipo`: `alinhamento` | `orcamento` | `homologacao` | `suporte_emergencial` | `avulso`. 🟢
  - `data_inicio_apos`: ISO 8601 datetime/date (`data_inicio__gte`). 🟢
  - `data_inicio_antes`: ISO 8601 datetime/date (`data_inicio__lte`). 🟢
- **Response `200 OK` (Paginada):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": "a9d4d464-9a4b-4b78-9d23-9e4d12ab0001",
        "cliente": 3,
        "cliente_nome": "Cliente XPTO",
        "pedido": 15,
        "pedido_protocolo": "OS-2026-0042",
        "pedido_assunto": "Ajuste de integração fiscal",
        "ciclo": 28,
        "ciclo_tipo": "Orçamento",
        "tarefa": null,
        "organizador": 2,
        "organizador_nome": "Marcos Silva",
        "titulo": "Alinhamento de escopo",
        "descricao": "Validar requisitos de homologação",
        "tipo": "alinhamento",
        "tipo_display": "Alinhamento de Chamado",
        "status": "agendado",
        "status_display": "Agendado",
        "data_inicio": "2026-12-20T14:00:00-03:00",
        "data_fim": "2026-12-20T14:45:00-03:00",
        "duracao_minutos": 45,
        "google_event_id": "mock_evt_a9d4d464-9a4b-4b78-9d23-9e4d12ab0001",
        "google_meet_link": "https://meet.google.com/abc-defg-hij",
        "google_sincronizado": true,
        "participantes": [
          {
            "id": "b1111111-2222-3333-4444-555555555555",
            "usuario": 2,
            "nome": "Marcos Silva",
            "email": "marcos@empresa.com.br",
            "tipo": "organizador",
            "tipo_display": "Organizador",
            "status_presenca": "pendente",
            "status_presenca_display": "Pendente"
          }
        ],
        "criado_em": "2026-12-16T01:00:00-03:00"
      }
    ]
  }
  ```
- **Erros:** `401 Unauthorized` *(e `400 Bad Request` após validação explícita de tipos para `data_inicio_*`/`cliente` na spec alvo — `EC-SCH-10`; no legado gerava `500`)*. 🟢

---

### 2.2 `POST /api/v1/schedule/agendamentos/`
Cria um agendamento via `ScheduleService.criar_agendamento` com participantes, 3 lembretes (`24h`, `30m`, `15m`), Google Calendar/Meet, notificações e auditoria forense (`views.py:79-118`, `serializers.py:109-129`). 🟢

- **Permissão:** `IsAuthenticated`; não-empresa só pode criar para `user.cliente` (`403 Forbidden` caso contrário). 🟢
- **Request (`CriarAgendamentoSerializer`, `application/json`):**
  ```json
  {
    "cliente": 3,
    "pedido": 15,
    "ciclo": 28,
    "tarefa": null,
    "titulo": "Apresentação de Orçamento",
    "descricao": "Revisão de horas do ciclo",
    "tipo": "orcamento",
    "data_inicio": "2026-12-20T14:00:00-03:00",
    "data_fim": null,
    "duracao_minutos": 45,
    "participantes": [
      {
        "email": "gerente@cliente.com.br",
        "nome": "Marcelo Souza",
        "tipo": "cliente",
        "usuario": 8
      }
    ],
    "sincronizar_google": true,
    "google_meet_link": null
  }
  ```
  - Limites validados no serializer (`serializers.py:116-129`): `titulo` (`max_length=150`), `duracao_minutos` (`5..480`, default `45`), `tipo` (`TipoEventoSchedule.choices`, default `alinhamento`), `sincronizar_google` (default `true`). 🟢
- **Response `201 Created` (`AgendamentoDetailSerializer`):**
  Mesmos campos de `AgendamentoListSerializer` acrescidos de:
  ```json
  {
    "motivo_cancelamento": null,
    "lembretes": [
      {
        "id": "c1111111-2222-3333-4444-555555555555",
        "marco": "24h",
        "marco_display": "24 Horas Antes",
        "status": "pendente",
        "status_display": "Pendente",
        "data_prevista": "2026-12-19T14:00:00-03:00",
        "disparado_em": null
      }
    ],
    "atualizado_em": "2026-12-16T01:00:00-03:00"
  }
  ```
- **Erros:** `400 Bad Request` (validação de schema, `pedido` de outro `cliente`, `ciclo` de outro `pedido`), `401 Unauthorized`, `403 Forbidden`. 🟢

---

### 2.3 `GET / PUT / PATCH / DELETE /api/v1/schedule/agendamentos/{id}/`
Consulta, atualiza ou remove um agendamento específico (`views.py:74-77, 120-147`). 🟢

- **`GET` (`retrieve`):** Retorna `AgendamentoDetailSerializer` (`200 OK` ou `404 Not Found`). 🟢
- **`PATCH` (`partial_update`):**
  - **Permissão:** Usuário da empresa (`is_empresa` / `EMPRESA_ADMIN` / `EMPRESA_TECNICO`) ou `agendamento.organizador == request.user` (`403 Forbidden` caso contrário, `views.py:128-130`). 🟢
  - **Request (`application/json`):** serializer dedicado de atualização na spec alvo para `titulo`, `descricao`, `data_inicio`, `data_fim`, `duracao_minutos`, `google_meet_link` (`questions.md#pergunta-17.1`, corrigindo `EC-SCH-02`). 🟢
  - **Response `200 OK`:** `AgendamentoDetailSerializer`. 🟢
- **`PUT` e `DELETE` (Spec alvo):** Bloqueados no `AgendamentoViewSet` (`questions.md#pergunta-17.1`, corrigindo `EC-SCH-01` onde o legado herdava `ModelViewSet` sem `ScheduleService`). 🟢

---

### 2.4 `POST /api/v1/schedule/agendamentos/{id}/cancelar/`
Cancela um agendamento ativo, cancela lembretes pendentes, exclui o evento no Google Calendar e registra auditoria/notificações (`views.py:149-162`). 🟢

- **Permissão:** `IsAuthenticated` + restrição de autorização (empresa ou organizador) e exigência de justificativa mínima + idempotência na spec alvo (`questions.md#pergunta-17.1`, corrigindo `EC-SCH-03`). 🟢
- **Request (`application/json`):**
  ```json
  {
    "motivo": "Cliente solicitou remarcação para a próxima semana."
  }
  ```
- **Response `200 OK`:** `AgendamentoDetailSerializer` com `status: "cancelado"`, `motivo_cancelamento` preenchido e lembretes pendentes com `status: "cancelado"`. 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.5 `GET /api/v1/schedule/agendamentos/proxima/`
Retorna o próximo compromisso agendado futuro acessível ao usuário (`views.py:164-175`). 🟢

- **Permissão:** `IsAuthenticated` (sobre `self.get_queryset()`). 🟢
- **Response `200 OK`:** `AgendamentoDetailSerializer` (primeiro registro com `status="agendado"` e `data_fim >= now` ordenado por `data_inicio`) ou `null` (`Response(None, status=200)`). 🟢
- **Erros:** `401 Unauthorized`. 🟢

---

### 2.6 `GET / PATCH /api/v1/schedule/configuracao/diagnostico/`
Consulta ou atualiza o singleton `ConfiguracaoSchedule` (`id=1`) e o link de inscrição na agenda Google (`views.py:187-231`, `serializers.py:132-149`). 🟢

- **Permissão:**
  - `GET`: qualquer usuário autenticado (`service_account_email` vem como `null` se não for `EMPRESA_ADMIN`/`is_superuser`). 🟢
  - `PATCH`: apenas `EMPRESA_ADMIN` ou `is_superuser` (`403 Forbidden` caso contrário). 🟢
- **Request (`PATCH`, `AtualizarConfiguracaoScheduleSerializer`):**
  ```json
  {
    "calendar_id": "suporte@empresa.com.br"
  }
  ```
- **Response `200 OK` (`ConfiguracaoScheduleSerializer`):**
  ```json
  {
    "calendar_id": "suporte@empresa.com.br",
    "google_subscribe_url": "https://calendar.google.com/calendar/render?cid=suporte%40empresa.com.br",
    "modo_operacao": "ativo",
    "service_account_configurada": true,
    "service_account_email": "shm-bot@projeto.iam.gserviceaccount.com",
    "atualizado_em": "2026-12-16T01:02:00-03:00",
    "atualizado_por_nome": "André Souza"
  }
  ```
- **Erros:** `400 Bad Request` (`calendar_id` vazio/ausente), `401 Unauthorized`, `403 Forbidden`. 🟢

---

### 2.7 `POST /api/v1/schedule/configuracao/testar-conexao/`
Executa healthcheck ativo na Google Calendar API v3 usando o `calendar_id` salvo em `ConfiguracaoSchedule` (`views.py:233-248`, `google_service.py:63-140`). 🟢

- **Permissão:** `EMPRESA_ADMIN` ou `is_superuser` (`403 Forbidden` caso contrário). 🟢
- **Request:** Corpo vazio. 🟢
- **Responses `200 OK` (4 cenários possíveis):**
  - **Modo Simulação (sem credenciais):**
    ```json
    {
      "sucesso": true,
      "status_conexao": "mock_desenvolvimento",
      "modo": "simulacao",
      "latencia_ms": 0,
      "calendar_id": "suporte-SHM",
      "service_account_email": null,
      "mensagem": "Ambiente sem credenciais Google Service Account configuradas. O sistema está operando no modo de simulação determinística de salas Google Meet."
    }
    ```
  - **Conectado (Google HTTP 200):**
    ```json
    {
      "sucesso": true,
      "status_conexao": "conectado",
      "modo": "ativo",
      "latencia_ms": 184,
      "calendar_id": "suporte@empresa.com.br",
      "service_account_email": "shm-bot@projeto.iam.gserviceaccount.com",
      "detalhes": {
        "summary": "Suporte SHM",
        "timeZone": "America/Sao_Paulo",
        "accessRole": "writer"
      },
      "mensagem": "Comunicação com a Google Calendar API realizada com sucesso! A Service Account possui permissão de acesso à agenda."
    }
    ```
  - **Erro HTTP Google (ex.: 403 / 404):** retorna `sucesso: false`, `status_conexao: "erro"`, `modo: "erro"`, `erro_codigo`, `erro_detalhe` e `sugestao`. 🟢
  - **Timeout (`8s`) / Exceção:** retorna `sucesso: false`, `status_conexao: "timeout"` (`erro_codigo: 408`) ou `"erro"`, `modo: "erro"` e `erro_detalhe`. 🟢

---

## 3. Contratos de Serviço Interno, Google Calendar API v3 e CLI

### 3.1 `ScheduleService` (`backend/apps/schedule/services.py:28-845`) 🟢
- `criar_agendamento(...) -> Agendamento`: transacional; valida `pedido`/`ciclo`, cria participantes + organizador, cria 3 lembretes (`24h`, `30m`, `15m`), grava `TimelineEvent(AGENDAMENTO_CRIADO)` (se `pedido`), sincroniza Google Calendar, dispara `SCHEDULE_AGENDAMENTO_CRIADO` (in-app + e-mail) e grava `ForensicAuditLog` N2 (`SCHEDULE_AGENDAMENTO_CRIADO`).
- `atualizar_agendamento(...) -> Agendamento`: transacional; atualiza dados, recalcula lembretes `PENDENTE`/`IGNORADO` + timeline + `SCHEDULE_AGENDAMENTO_REMARCADO` + `ForensicAuditLog` N2 se `data_inicio` mudou (ou `SCHEDULE_AGENDAMENTO_ATUALIZADO` caso contrário) e chama `GoogleCalendarService.atualizar_evento` se `google_sincronizado=True`.
- `cancelar_agendamento(...) -> Agendamento`: transacional; marca `CANCELADO`, cancela lembretes `PENDENTE`, grava `TimelineEvent(AGENDAMENTO_CANCELADO)`, chama `GoogleCalendarService.cancelar_evento`, dispara `SCHEDULE_AGENDAMENTO_CANCELADO` e grava `ForensicAuditLog` N2 (`SCHEDULE_AGENDAMENTO_CANCELADO`).
- `processar_lembretes_pendentes() -> int`: adquire lock por lembrete (`select_for_update()`), ignora encerrados (`now >= data_fim`), despacha `SCHEDULE_LEMBRETE_{24H,30M,15M}` e atualiza `status=ENVIADO` + `disparado_em`.

### 3.2 `GoogleCalendarService` e API Externa (`backend/apps/schedule/google_service.py:11-420`) 🟢
- **Base URL Externa:** `https://www.googleapis.com/calendar/v3/calendars` com escopo OAuth2 `https://www.googleapis.com/auth/calendar`.
- **Chamadas HTTP executadas:**
  - `GET /{calendar_id}` (timeout `8s`) em `testar_conexao()`.
  - `POST /{calendar_id}/events?conferenceDataVersion=1` (timeout `10s`) em `criar_evento()` enviando `summary`, `description`, `start.dateTime`, `end.dateTime`, `attendees` e `conferenceData.createRequest` (`requestId = str(agendamento.id)`, `conferenceSolutionKey.type = "hangoutsMeet"`). Em HTTP 400 (`conference`) ou HTTP 403 (`attendees`/`delegation`/`forbiddenforserviceaccounts`), reenvia `POST /{calendar_id}/events` sem `conferenceData`/`attendees` e com participantes/link na `description`/`location`.
  - `PATCH /{calendar_id}/events/{google_event_id}` (timeout `10s`) em `atualizar_evento()`.
  - `DELETE /{calendar_id}/events/{google_event_id}` (timeout `10s`) em `cancelar_evento()`.
  - `GET /{calendar_id}/events` (timeout `10s`) + `DELETE /{calendar_id}/events/{evt_id}` (timeout `8s`) em `limpar_eventos_shm()`.

### 3.3 Comando CLI e Eventos Emitidos 🟢
- **CLI (`backend/apps/schedule/management/commands/processar_lembretes_schedule.py:7-16`):** `python manage.py processar_lembretes_schedule` (sem argumentos; chama `ScheduleService.processar_lembretes_pendentes()`).
- **Eventos consumidos na matriz de notificações (`notificacoes/config_service.py:478-575`):** `SCHEDULE_AGENDAMENTO_CRIADO`, `SCHEDULE_AGENDAMENTO_REMARCADO`, `SCHEDULE_LEMBRETE_24H`, `SCHEDULE_LEMBRETE_30M`, `SCHEDULE_LEMBRETE_15M`, `SCHEDULE_AGENDAMENTO_CANCELADO`.
- **Eventos de Auditoria Forense N2 (`ForensicAuditService`):** `SCHEDULE_AGENDAMENTO_CRIADO`, `SCHEDULE_AGENDAMENTO_REMARCADO`, `SCHEDULE_AGENDAMENTO_ATUALIZADO`, `SCHEDULE_AGENDAMENTO_CANCELADO`.

---

## 4. Contrato de Integração com Frontend (`frontend/src/api/client.ts:445-463`) 🟢

| Método `api.schedule` | Chamada HTTP | Tipo de Retorno |
|---|---|---|
| `list(params?)` | `GET /schedule/agendamentos/` | `Promise<Agendamento[]>` (via `normalizeArray`) |
| `get(id)` | `GET /schedule/agendamentos/${id}/` | `Promise<Agendamento>` |
| `create(data)` | `POST /schedule/agendamentos/` | `Promise<Agendamento>` |
| `update(id, data)` | `PATCH /schedule/agendamentos/${id}/` | `Promise<Agendamento>` |
| `cancelar(id, motivo)` | `POST /schedule/agendamentos/${id}/cancelar/` | `Promise<Agendamento>` |
| `proxima()` | `GET /schedule/agendamentos/proxima/` | `Promise<Agendamento \| null>` |
| `obterConfiguracao()` | `GET /schedule/configuracao/diagnostico/` | `Promise<ConfiguracaoScheduleDiagnostico>` |
| `atualizarConfiguracao(data)` | `PATCH /schedule/configuracao/diagnostico/` | `Promise<ConfiguracaoScheduleDiagnostico>` |
| `testarConexaoGoogle()` | `POST /schedule/configuracao/testar-conexao/` | `Promise<TesteConexaoGoogleResult>` |
