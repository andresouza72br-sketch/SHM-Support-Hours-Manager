# Adendo de Convergência — 004 Extrato Oficial do Contrato (`Pergunta 13`)

> Feature: `004-extrato-oficial-contrato`  
> Data: `2026-12-16`  
> Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementadas integralmente as três decisões da Pergunta 13 (`8/8` ações concluídas): separação criptográfica entre `codigo_verificacao` (SHA-256 canônico RFC 8785 do snapshot contábil) impresso no PDF e `hash_sha256` do binário salvo em disco (com header `X-Verification-Code` e passagem única de compilação); preservação de histórico mensal em `MEDIA_ROOT` via sufixo timestamp+UUID no nome do arquivo; e unificação do cálculo de `creditos_migrados`/`debitos_compensados` em `ContratoService.calcular_ajustes_saldo` para `ContratoSerializer` e `obter_dados_extrato`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/contratos/requirements.md` | `#rn-cnt-11` | `regra-alterada` | `ExtratoPdfService` emite em passagem única gravando `codigo_verificacao` (RFC 8785) distinto de `hash_sha256` do binário em disco e usando nome único com timestamp+UUID em `MEDIA_ROOT`. |
| `_reversa_sdd/contratos/requirements.md` | `#rn-cnt-10` | `regra-alterada` | `obter_dados_extrato` e `ContratoSerializer` compartilham `ContratoService.calcular_ajustes_saldo` somando `TRANSFERENCIA_RECEBIMENTO` + `REABASTECIMENTO` em `creditos_migrados`. |
| `_reversa_sdd/contratos/models.py` (`_reversa_sdd/data-dictionary.md`) | `ExtratoOficialGerado` | `delta-de-dados` | Novo campo `codigo_verificacao` (`CharField(64)`, indexado) criado via migration `0011`. |
| `_reversa_sdd/contratos/requirements.md` | `#rf-08` | `delta-de-contrato-externo` | `GET /api/v1/contratos/{id}/extrato_pdf/` passa a retornar `X-Verification-Code` além de `X-SHA256-Checksum`. |

## Regras sob vigilância

- `W001`, `W002`, `W003` — ver `_reversa_forward/004-extrato-oficial-contrato/regression-watch.md`.

## Fontes

- `_reversa_forward/004-extrato-oficial-contrato/requirements.md`
- `_reversa_forward/004-extrato-oficial-contrato/legacy-impact.md`
- `_reversa_forward/004-extrato-oficial-contrato/regression-watch.md`
- `_reversa_forward/004-extrato-oficial-contrato/progress.jsonl`
