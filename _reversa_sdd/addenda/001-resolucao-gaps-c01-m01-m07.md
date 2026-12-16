# Adendo de Convergência SDD — 001: Resolução de GAP-C01 e GAP-M01–M07

> **Feature:** `001-resolucao-gaps-c01-m01-m07`  
> **Data:** `2026-12-16`  
> **Cenário:** `legado`

---

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

---

## Resumo da entrega

Esta entrega fechou a única lacuna crítica remanescente da re-extração (`GAP-C01` — regra canônica da trava de `+30%` em ciclos aplicada em `solicitar_aceite` e `aceitar_ciclo`) e todas as 7 lacunas moderadas (`GAP-M01` a `GAP-M07`) registradas em `_reversa_sdd/gaps.md`, incluindo ajustes de UI para os novos fluxos (modal de justificativa de exceção em `solicitar_aceite`, botão `Cancelar Ciclo` na análise e execução, botões `Iniciar`/`Concluir`/`RSVP` na Agenda e exibição da justificativa técnica no Magic Link) e cobertura forense completa (`E001`). Total de **17 ações concluídas** (`T001`–`T016` + emenda `E001`, 0 abertas).

---

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/domain.md` | `#rn-03-trava-de-tolerancia-de-horas-excedentes-30` | `regra-alterada` | A trava de `+30%` com `justificativa_excedente` obrigatória + auditoria forense `N1` é a regra canônica (encerrando divergência com `Q-01`) e passa a ser exigida tanto em `solicitar_aceite` quanto em `aceitar_ciclo`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-21-sincronizacao-automatica-de-pedido-e-recalculo-de-horas-por-tarefas` | `regra-alterada` | `PedidoService.sincronizar_status_pedido` transita o pedido para `StatusPedido.CANCELADO` quando 100% dos ciclos estiverem `cancelado`, reservando `CONCLUIDO` para quando houver ao menos um ciclo `aceito`. |
| `_reversa_sdd/data-dictionary.md` | `#ciclos` (`shm_ciclo`) | `delta-de-dados` | Adicionada coluna aditiva `justificativa_excedente` (`TEXT`, `default=""`, migration `ciclos.0007_ciclo_justificativa_excedente`) para persistir a justificativa técnica de exceção `+30%`. |
| `_reversa_sdd/ciclos/requirements.md` | `#regras-de-negocio` (`RN-CIC-07`, `RN-CIC-15`) | `delta-de-contrato-externo` | `POST /api/v1/ciclos/{id}/solicitar_aceite/` exige `justificativa_excedente` acima de `+30%`; criado `POST /api/v1/ciclos/{id}/cancelar/` (`IsEmpresaUser`); `DELETE /api/v1/ciclos/{id}/` bloqueia ciclo `aceito`, sincroniza o pedido e registra `CICLO_EXCLUIDO` na trilha forense; corrigido import de `ValidationError` em `ciclos/views.py`. |
| `_reversa_sdd/ciclos/requirements.md` | `#responsabilidades` | `regra-nova` | Cancelamento (`CICLO_CANCELADO`), exclusão (`CICLO_EXCLUIDO`) e cancelamento automático de pedido (`PEDIDO_CANCELADO_AUTOMATICAMENTE`) passam a gravar trilha forense (`ForensicAuditService`, nível `N2`), sem poluir `ContratoAuditLog` com falso evento de contrato cancelado (`E001`). |
| `_reversa_sdd/pedidos/design.md` | `#sincronizar_storage` | `delta-de-contrato-externo` | Confirmado modo **síncrono** para `POST /api/v1/pedidos/{id}/sincronizar_storage/` com isolamento multi-tenant coberto por teste (`GAP-M02`). |
| `_reversa_sdd/schedule/contracts.md` | `#agendamentos` | `delta-de-contrato-externo` | Criados endpoints manuais `POST /iniciar/`, `POST /concluir/` (`IsEmpresaUser`) e `POST /rsvp/` (`StatusPresenca`), todos com auditoria forense (`N2`/`N3`); `GET /api/v1/schedule/agendamentos/` valida query params retornando HTTP `400` em vez de `500` (`GAP-M03`, `GAP-M06`). |
| `_reversa_sdd/deployment.md` | `#62-requisitos-operacionais-e-observacoes-de-infraestrutura` | `regra-removida` | Removida a thread daemon de agendamento em processo de `NotificacoesConfig.ready()` (`backend/apps/notificacoes/apps.py`); `seed_notificacoes_config` passa a rodar no `backend/entrypoint.sh` (`GAP-M04`). |
| `_reversa_sdd/deployment.md` | `#62-requisitos-operacionais-e-observacoes-de-infraestrutura` | `componente-novo` | Adicionado container `scheduler` dedicado em `docker-compose.prod.yml` (`backend/scheduler-entrypoint.sh`) executando os 4 comandos periódicos (`5min`, `15min`, `08:00` diária, dia 1 `09:00` mensal) sem broker externo (`GAP-M04`). |
| `_reversa_sdd/core/design.md` | `#storage-hibrido` | `regra-nova` | `sincronizar_storage_drive` ganhou recuperação idempotente de registros presos em `SINCRONIZANDO` além de `--stale-minutes` (padrão `30`) (`GAP-M05`). |
| `_reversa_sdd/architecture.md` | `#5-catalogo-consolidado-de-dividas-tecnicas-riscos-e-lacunas` (`DT-04`, `DT-07`, `DT-08`) | `componente-novo` | Adicionado workflow CI em `.github/workflows/ci.yml` com jobs `backend` (`ruff` + `pytest`) e `frontend` (`tsc --noEmit` + `vite build`) (`GAP-M07`). |
| `_reversa_sdd/frontend/design.md` | `#ciclos`, `#schedule`, `#magic-link` | `regra-nova` | Interface atualizada em `ExecucaoCicloPage.tsx`, `AnalisePedidoPage.tsx`, `SchedulePage.tsx` e `MagicLinkPage.tsx` para expor modal de justificativa `+30%`, `Cancelar Ciclo`, `Iniciar`/`Concluir`/`RSVP` e justificativa técnica no Magic Link. |

---

## Regras sob vigilância

Watch items criados para a próxima re-extração em `_reversa_forward/001-resolucao-gaps-c01-m01-m07/regression-watch.md`:
- `W001`
- `W002`
- `W003`

---

## Fontes

- `_reversa_forward/001-resolucao-gaps-c01-m01-m07/requirements.md`
- `_reversa_forward/001-resolucao-gaps-c01-m01-m07/roadmap.md`
- `_reversa_forward/001-resolucao-gaps-c01-m01-m07/actions.md`
- `_reversa_forward/001-resolucao-gaps-c01-m01-m07/legacy-impact.md`
- `_reversa_forward/001-resolucao-gaps-c01-m01-m07/regression-watch.md`
- `_reversa_forward/001-resolucao-gaps-c01-m01-m07/progress.jsonl`
