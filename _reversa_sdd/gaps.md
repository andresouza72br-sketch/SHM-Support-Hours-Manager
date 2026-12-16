# Lacunas Remanescentes — SHM - Support Hours Manager

> Gerado pelo **Reversa Reviewer** em 2026-12-16 (`doc_level: detalhado`) — substitui a versão de 2026-10-08
> Base: re-extração completa de 2026-12-15 + 19 respostas de [`questions.md`](file:///home/andre/Work/active/shm/_reversa_sdd/questions.md)
> Escala de severidade: **Crítico** (bloqueia a definição canônica de uma regra de domínio) · **Moderado** (decisão técnica ou contrato incompleto, não bloqueia reimplementação) · **Cosmético** (melhoria sem impacto funcional)

---

## Resumo

| Severidade | Quantidade |
|------------|-----------:|
| 🔴 Crítico | 1 |
| 🟡 Moderado | 7 |
| ⚪ Cosmético | 2 |
| **Total** | **10** |

---

## 🔴 Crítico

### GAP-C01 — Regra canônica da trava de +30% (justificativa vs. aditivo)
- **Origem:** `questions.md#pergunta-12.1` — respondida apenas no sub-item 12.2.
- **Conflito:** a decisão histórica `Q-01` / `ADR-008` exige aditivo/reorçamento acima de +30%. Já o código atual (`backend/apps/ciclos/services.py:221-236`) aceita formalizar o aceite com `justificativa_excedente` + auditoria forense N1.
- **Já decidido:** a trava também vale em `solicitar_aceite` (12.2). 🟢
- **Specs afetadas:** `ciclos/requirements.md` (RN-CIC-07), `domain.md` §5, `adrs/008-trava-tolerancia-ciclos.md`, `architecture.md` (DT-07), `user-stories/fluxo-trava-tolerancia-ciclos.md`.
- **Ação:** o usuário precisa escolher a regra que vale. Até lá, as specs mantêm o comportamento do código atual.

---

## 🟡 Moderado

| ID | Origem | Lacuna | Specs afetadas |
|----|--------|--------|----------------|
| **GAP-M01** | `questions.md#pergunta-12.3` (sem resposta) | Fluxo formal de serviço para `StatusCiclo.CANCELADO` e `perform_destroy` com recálculo do status do pedido. Hoje o estado só é atingido via CRUD/Admin. | `ciclos/design.md`, `ciclos/tasks.md`, `state-machines.md` |
| **GAP-M02** | `questions.md#pergunta-7.5` (resposta não conclusiva) | `POST /pedidos/{id}/sincronizar_storage/`: continua síncrono ou passa a rodar em background? A integridade multi-tenant foi confirmada. Por enquanto vale o modo síncrono do legado, até a migração para fila durável (GAP-M05). | `pedidos/design.md`, `pedidos/tasks.md` |
| **GAP-M03** | `questions.md#pergunta-17.2` | Implementação de `StatusAgendamento` (`em_andamento`, `realizado`) e RSVP (`StatusPresenca`) confirmada, mas faltam contratos HTTP, payloads e gatilhos (manual × automático por horário). | `schedule/design.md`, `schedule/tasks.md`, `state-machines.md` |
| **GAP-M04** | `questions.md#pergunta-18.1` | Serviço periódico dedicado com tarefa agendada única confirmado, mas a tecnologia não foi escolhida (container `cron` × Celery Beat × outro) e faltam as frequências dos 4 comandos. | `deployment.md`, `core/tasks.md`, `notificacoes/tasks.md`, `schedule/tasks.md` |
| **GAP-M05** | `questions.md#pergunta-18.2` | Migração das threads daemon do Storage Híbrido para fila durável confirmada, mas a tecnologia não foi escolhida (Celery/RQ × job de recuperação de registros em `SINCRONIZANDO`). | `core/design.md`, `core/tasks.md` |
| **GAP-M06** | `schedule/edge-cases.md` (`EC-SCH-10`) | Filtros inválidos em `GET /api/v1/schedule/agendamentos/` (`data_inicio_*`, `cliente`) podem devolver HTTP 500. Não fez parte das perguntas; o comportamento esperado provável (HTTP 400) ainda não foi validado. | `schedule/contracts.md`, `user-stories/fluxo-agendamento-reunioes-e-meet.md` |
| **GAP-M07** | `architecture.md` (DT-04) | O repositório não tem pipeline CI/CD (`.github/workflows/`). Não há decisão registrada. | `architecture.md`, `deployment.md` |

---

## ⚪ Cosmético

| ID | Origem | Lacuna | Sugestão |
|----|--------|--------|----------|
| **GAP-X01** | `gaps.md` v2026-10-08 (GAP-02) | Sem rate limit por IP nos endpoints públicos de Magic Link (login, ciclo, aceite). | Adotar `django-ratelimit` ou throttling do DRF (`AnonRateThrottle`). |
| **GAP-X02** | `gaps.md` v2026-10-08 (GAP-04) | Bundle inicial da SPA sem lazy-loading das rotas. | `React.lazy()` + `Suspense` nas rotas secundárias, junto com a modularização dos componentes > 1.200 linhas (`questions.md#pergunta-19.2`). |

---

## Lacunas da versão anterior já resolvidas

| ID anterior | Resolução |
|-------------|-----------|
| GAP-01 (armazenamento local `MEDIA_ROOT`) | Mitigado pela feature `011-storage-hibrido-vps-drive`. 🟢 |
| GAP-03 (estorno manual de saldo) | A spec alvo define fluxo de serviço, endpoint e permissão para `ESTORNO` (`questions.md#pergunta-15.1`). 🟢 |

---

## Lacunas resolvidas nesta revisão (referência)

Todas as perguntas 1–11, 13–16 e 19 foram resolvidas por completo, assim como os itens 12.2, 17.1 e 18.3. Elas viraram requisitos-alvo 🟢 nas specs das units, marcados com a referência `questions.md#pergunta-N`.
