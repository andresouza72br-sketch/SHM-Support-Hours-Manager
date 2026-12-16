# Adendo de Convergência — 006 Saldo: Estorno, Imutabilidade, Auditoria e Atomicidade (`Pergunta 15`)

> Feature: `006-saldo-governanca-estorno-atomicidade`  
> Data: `2026-12-16`  
> Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementadas integralmente as quatro decisões da Pergunta 15 (`7/7` ações concluídas): fluxo formal e endpoint `POST /api/v1/saldo/estornar/` (`IsEmpresaAdmin`) com proteção contra estorno duplicado e auditoria forense N1; trava *append-only* em `HistoricoSaldo` (Model/QuerySet) e somente-leitura total no `HistoricoSaldoAdmin`; auditoria forense N1 + `ContratoAuditLog` + IP/User-Agent em `SaldoService.transferir`; e rollback integral em `ContratoService.criar_contrato` (`ADR-007`) somado a validação HTTP `400` padronizada nas actions de `SaldoViewSet`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/saldo/tasks.md` | `#t-10` | `regra-nova` | Endpoint `POST /api/v1/saldo/estornar/` e `SaldoService.estornar` implementados com `IsEmpresaAdmin`, anti-duplicidade e forense N1. |
| `_reversa_sdd/saldo/tasks.md` | `#lacunas-resolvidas-e-requisitos-alvo-validados` | `regra-nova` | `HistoricoSaldo` imutável em Model/QuerySet (`HistoricoSaldoQuerySet`) e `HistoricoSaldoAdmin` somente-leitura. |
| `_reversa_sdd/saldo/tasks.md` | `#t-04` | `regra-alterada` | `SaldoService.transferir` grava `ForensicAuditLog` N1, `ContratoAuditLog` e IP/UA em origem e destino. |
| `_reversa_sdd/contratos/requirements.md` | `#rn-cnt-02` | `regra-alterada` | `ContratoService.criar_contrato` propaga erros de migração/compensação causando rollback completo (`ADR-007`). |
| `_reversa_sdd/saldo/tasks.md` | `#t-07` | `delta-de-contrato-externo` | Actions de `SaldoViewSet` validam `Decimal`, `DoesNotExist`, `quantidade <= 0` em `migrar` e `motivo` em `reabastecer` retornando HTTP `400`. |

## Regras sob vigilância

- `W001`, `W002`, `W003`, `W004` — ver `_reversa_forward/006-saldo-governanca-estorno-atomicidade/regression-watch.md`.

## Fontes

- `_reversa_forward/006-saldo-governanca-estorno-atomicidade/requirements.md`
- `_reversa_forward/006-saldo-governanca-estorno-atomicidade/legacy-impact.md`
- `_reversa_forward/006-saldo-governanca-estorno-atomicidade/regression-watch.md`
- `_reversa_forward/006-saldo-governanca-estorno-atomicidade/progress.jsonl`
