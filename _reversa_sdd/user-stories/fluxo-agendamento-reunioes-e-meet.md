# User Story: Agendamento de Reuniões Técnicas, Integração Google Meet e Lembretes Escalonados

> **Módulos Relacionados:** `schedule`, `notificacoes`, `contratos`, `frontend`  
> **ADRs / Features:** `ADR 013`, `ADR 014`, `ADR 018` (`007-modulo-schedule-google-meet`, `008-config-google-calendar-profile`, `010-separacao-calendar-log-hash-chaining`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Usuário da Empresa (`EMPRESA_ADMIN` / `EMPRESA_TECNICO`) ou Usuário do Cliente (`CLIENTE_GERENTE` / `CLIENTE_ANALISTA`),  
**Quero** agendar reuniões de alinhamento, orçamento, homologação ou suporte emergencial com geração automática de sala Google Meet, disparo escalonado de lembretes (`24h`, `30m`, `15m`) e diagnóstico dedicado do Google Calendar,  
**Para que** os alinhamentos técnicos ocorram com pontualidade, isolamento multi-tenant, notificação controlada e registro na trilha forense `N2`. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` | Visualiza, cria, edita e cancela agendamentos de todos os clientes; visualiza `service_account_email`, altera `calendar_id` (`PATCH /api/v1/schedule/configuracao/diagnostico/`) e testa conexão (`POST .../testar-conexao/`) em `/admin/configuracoes/calendar`. 🟢 |
| **Técnico da Prestadora** | `EMPRESA_TECNICO` | Visualiza, cria, edita e cancela agendamentos; consulta `/diagnostico/` sem acesso ao `service_account_email` e bloqueado (`403`) em `PATCH /diagnostico/` e `POST /testar-conexao/`. 🟢 |
| **Usuários do Cliente** | `CLIENTE_GERENTE` / `CLIENTE_ANALISTA` | Visualizam e criam agendamentos apenas para `user.cliente` (`403` para outro cliente); editam (`PATCH`) apenas quando forem o `organizador` do agendamento; podem cancelar agendamentos do próprio tenant informando `motivo`. 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Criação de Agendamento, Meet e Lembretes

```mermaid
sequenceDiagram
    autonumber
    actor Org as Organizador (Empresa ou Cliente)
    participant SPA as SchedulePage / ModalAgendamento
    participant API as Backend (AgendamentoViewSet)
    participant GCal as GoogleCalendarService (Calendar API v3)
    participant DB as SQLite (Agendamento / Lembretes / Forensic N2)
    participant Notif as NotificacaoService

    Org->>SPA: Abre ModalAgendamento em /schedule (presets, duração padrão 45 min)
    SPA->>API: POST /api/v1/schedule/agendamentos/ (sincronizar_google=true)
    API->>API: Valida tenant (cliente == user.cliente para não-empresa)
    API->>GCal: POST /{calendar_id}/events?conferenceDataVersion=1 (ou modo simulação)
    GCal-->>API: Retorna google_event_id e google_meet_link
    API->>DB: Grava Agendamento (UUIDv4), Participantes e até 3 Lembretes (24h, 30m, 15m)
    API->>DB: Grava TimelineEvent e ForensicAuditLog N2 (SCHEDULE_AGENDAMENTO_CRIADO)
    API->>Notif: Dispara SCHEDULE_AGENDAMENTO_CRIADO (sem auto-alerta in-app para Org)
    API-->>SPA: HTTP 201 Created
```

### 3.2 Passo a Passo Operacional

1. **Agenda e Presets (`SchedulePage.tsx` / `ModalAgendamento.tsx`):** Em `/schedule` (polling de `30000ms`), o usuário alterna entre calendário mensal e abas Próximas vs. Histórico. `ModalAgendamento` oferece **5 presets dinâmicos** (`PRESETS_REUNIAO`), duração padrão de **45 minutos** (aceita `5..480` min) e seleção de participantes em abas (`cliente`, `empresa`, `contrato`, `outros`). Também há widget com `GET /api/v1/schedule/agendamentos/proxima/` (`_reversa_sdd/frontend/design.md:68, 82`, `schedule/contracts.md:273`). 🟢
2. **Criação, Meet e Lembretes (`POST /api/v1/schedule/agendamentos/`):** `ScheduleService.criar_agendamento` valida `pedido`/`ciclo` e tenant, cria até **3 lembretes determinísticos** (`24h`, `30m`, `15m` antes de `data_inicio` — marcando automaticamente como `ignorado` aqueles cuja janela já tenha passado no momento da criação/remarcação), chama `GoogleCalendarService.criar_evento` (com fallback sem `conferenceData`/`attendees` em HTTP 400/403 ou modo simulação quando sem Service Account), grava `TimelineEvent` e `ForensicAuditLog(N2)` e dispara `SCHEDULE_AGENDAMENTO_CRIADO` (`backend/apps/schedule/services.py:28-845`, `google_service.py:11-420`). 🟢
3. **Remarcação e Cancelamento (`PATCH` e `POST .../cancelar/`):** Edição (`PATCH /api/v1/schedule/agendamentos/{id}/`) permite empresa ou `organizador`, recalculando lembretes quando `data_inicio` muda (`SCHEDULE_AGENDAMENTO_REMARCADO`). O cancelamento (`POST .../cancelar/`) exige `motivo` obrigatório, marca o agendamento como `cancelado`, cancela lembretes `pendente`, notifica `SCHEDULE_AGENDAMENTO_CANCELADO` e remove o evento no Google Calendar (`schedule/contracts.md:244-245`). 🟢
4. **Disparo de Lembretes via CLI:** O comando `python manage.py processar_lembretes_schedule` adquire lock (`select_for_update()`), ignora reuniões já encerradas (`now >= data_fim`), despacha `SCHEDULE_LEMBRETE_24H`, `30M` e `15M` e atualiza o lembrete para `enviado` (`schedule/contracts.md:246, 258`). 🟢
5. **Diagnóstico e Configuração Google Calendar:** Em `/admin/configuracoes/calendar` (`ConfiguracoesSistemaPage.tsx`) — além da inscrição pessoal em `/perfil` (`PerfilPage.tsx`) — administradores consultam e editam `GET/PATCH /api/v1/schedule/configuracao/diagnostico/` e testam a conectividade via `POST /api/v1/schedule/configuracao/testar-conexao/` (retornando `conectado`, `mock_desenvolvimento`, `timeout` 8s ou `erro`) (`schedule/contracts.md:200-237`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-10 — Lembretes Escalonados e Cancelamento com Motivo (`🟢 CONFIRMADO`):** Marcos fixos `24h`, `30m` e `15m`; duração permitida `5..480` minutos (default `45`); cancelamento exige `motivo` obrigatório (`backend/apps/schedule/models.py`, `serializers.py:116-129`).
- **RN-14 — Isolamento da Tela de Calendar (`🟢 CONFIRMADO`):** `/admin/configuracoes/calendar` dedica-se exclusivamente à integração Google Calendar (desacoplada do Hash Chaining).
- **Lacunas (status após validação humana de 2026-12-16):**
  1. 🟢 **Resolvida (`questions.md#pergunta-17.2`) — Transições de estado e presença não implementadas:** a spec alvo exige rotinas/endpoints próprios para `em_andamento`/`realizado` e RSVP; payloads detalhados seguem como item moderado em `gaps.md`. Contexto legado: Os enums `StatusAgendamento` (`em_andamento`, `realizado`) e `StatusPresenca` existem nos models, porém não há rotina/endpoint automático para transicionar reuniões de `agendado` → `em_andamento` → `realizado` nem confirmar presença (`_reversa_sdd/domain.md:192`).
  2. 🟢 **Resolvida (`questions.md#pergunta-18.1`) — Scheduler em produção:** spec alvo adota serviço periódico dedicado com tarefa agendada única. Contexto legado: `docker-compose.prod.yml` não declara cron/worker periódico para executar `processar_lembretes_schedule` (`_reversa_sdd/domain.md:191`).
  3. 🔴 **Pendente — Filtros inválidos na listagem (`EC-SCH-10`):** Passar `data_inicio_*` ou `cliente` com formato inválido em `GET /api/v1/schedule/agendamentos/` pode gerar HTTP `500` (`_reversa_sdd/schedule/contracts.md:79`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Agendamento com Google Meet e 3 lembretes (24h, 30m, 15m)
Dado que um usuário autenticado cria um agendamento para daqui a 48 horas com sincronizar_google=true
Quando envia POST /api/v1/schedule/agendamentos/ com título, cliente válido e participantes
Então a API retorna HTTP 201 com google_event_id e google_meet_link preenchidos (real ou simulado)
E cria 3 LembreteAgendamento pendentes (24h, 30m e 15m) e registra auditoria forense N2 e notificação SCHEDULE_AGENDAMENTO_CRIADO.

# Cenário 2: Agendamento com menos de 24h marca lembrete de 24h como ignorado
Dado que um usuário cria um agendamento para daqui a 2 horas
Quando POST /api/v1/schedule/agendamentos/ é processado
Então o lembrete de 24h nasce com status "ignorado"
E apenas os lembretes de 30m e 15m permanecem com status "pendente".

# Cenário 3: Cancelamento exigindo motivo obrigatório e cancelando lembretes pendentes
Dado um agendamento ativo com lembretes pendentes
Quando o usuário envia POST /api/v1/schedule/agendamentos/{id}/cancelar/ sem motivo
Então a operação é rejeitada por validação
Mas quando envia motivo válido, o agendamento passa para "cancelado", os lembretes pendentes passam para "cancelado" e o evento Google é cancelado.

# Cenário 4: Isolamento multi-tenant e restrição administrativa do diagnóstico Google Calendar
Dado um usuário CLIENTE_GERENTE tentando criar agendamento para outro cliente_id em POST /api/v1/schedule/agendamentos/
Então a API bloqueia a requisição com HTTP 403 Forbidden
E quando um usuário não-EMPRESA_ADMIN tenta chamar PATCH /api/v1/schedule/configuracao/diagnostico/ ou POST .../testar-conexao/
Então a API retorna HTTP 403 Forbidden.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/schedule/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/schedule/requirements.md) e [_reversa_sdd/schedule/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/schedule/contracts.md)
  - [_reversa_sdd/adrs/013-agendamento-reunioes-google-meet-e-auditoria.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/013-agendamento-reunioes-google-meet-e-auditoria.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/schedule/models.py`, `backend/apps/schedule/services.py`, `backend/apps/schedule/google_service.py`, `backend/apps/schedule/views.py`, `backend/apps/schedule/management/commands/processar_lembretes_schedule.py`
  - `frontend/src/pages/SchedulePage.tsx`, `frontend/src/components/schedule/ModalAgendamento.tsx`, `frontend/src/pages/ConfiguracoesSistemaPage.tsx`, `frontend/src/pages/PerfilPage.tsx`
