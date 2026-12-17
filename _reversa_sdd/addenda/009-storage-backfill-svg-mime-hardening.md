# Adendo de Convergência — 009 Storage Híbrido e Hardening SVG/MIME (`Pergunta 18.2/18.3`)

> Feature: `009-storage-backfill-svg-mime-hardening` | Data: `2026-12-16` | Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementadas as pendências remanescentes da Pergunta 18 (`4/4` ações, `30/30` testes verdes): unificação de `calcular_hash_sha256`, backfill de `ExtratoOficialGerado` e `ContratoDocumento` em `sincronizar_storage_drive`, remoção de `.svg` de anexos gerais, bloqueio anti-XSS em SVGs de branding e validação de magic bytes/executáveis disfarçados em `validar_arquivo_anexo`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/core/tasks.md` | `#storage-hibrido` | `regra-alterada` | `calcular_hash_sha256` unificada e backfill completo incluindo `ExtratoOficialGerado` e `ContratoDocumento`. |
| `_reversa_sdd/core/edge-cases.md` | `#ec-core-03` | `regra-alterada` | `.svg` removido de anexos gerais, anti-XSS em SVG de branding e validação de magic bytes reais. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/009-storage-backfill-svg-mime-hardening/regression-watch.md`.

## Fontes

- `_reversa_forward/009-storage-backfill-svg-mime-hardening/requirements.md`
- `_reversa_forward/009-storage-backfill-svg-mime-hardening/legacy-impact.md`
- `_reversa_forward/009-storage-backfill-svg-mime-hardening/regression-watch.md`
- `_reversa_forward/009-storage-backfill-svg-mime-hardening/progress.jsonl`
