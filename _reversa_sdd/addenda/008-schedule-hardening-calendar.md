# Adendo de Convergência — 008 Schedule Hardening (`Pergunta 17.1`)

> Feature: `008-schedule-hardening-calendar` | Data: `2026-12-16` | Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementadas todas as correções da Pergunta 17.1 (`5/5` ações, `12/12` testes verdes): bloqueio de `PUT`/`DELETE` (`405`), `AtualizarAgendamentoSerializer` em `PATCH`, autorização empresa/organizador + justificativa mínima (`>= 5` chars) em `cancelar`, formatação via `timezone.localtime()` em `ScheduleService` e fallback não-Workspace em `GoogleCalendarService.atualizar_evento`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/schedule/requirements.md` | `#rf-01..05` | `delta-de-contrato-externo` | `PUT`/`DELETE` retornam 405; `PATCH` validado por serializer dedicado; `cancelar` exige empresa/organizador e `motivo >= 5`. |
| `_reversa_sdd/schedule/tasks.md` | `#google-calendar` | `regra-alterada` | `timezone.localtime()` nas strings de e-mail/notificação e fallback sem `attendees` em `atualizar_evento`. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/008-schedule-hardening-calendar/regression-watch.md`.

## Fontes

- `_reversa_forward/008-schedule-hardening-calendar/requirements.md`
- `_reversa_forward/008-schedule-hardening-calendar/legacy-impact.md`
- `_reversa_forward/008-schedule-hardening-calendar/regression-watch.md`
- `_reversa_forward/008-schedule-hardening-calendar/progress.jsonl`
