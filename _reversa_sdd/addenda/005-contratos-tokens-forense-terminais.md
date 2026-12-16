# Adendo de Convergência — 005 Contratos: Tokens, Forense N1 e Estados Terminais (`Pergunta 14`)

> Feature: `005-contratos-tokens-forense-terminais`  
> Data: `2026-12-16`  
> Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementadas integralmente as três decisões da Pergunta 14 (`6/6` ações concluídas): ocultação de `aceite_token`, `destinatarios[].token` e `reenviar_aceite.token` em `DEBUG=False` ou para perfis não administrativos; extensão de `ForensicAuditService.registrar_evento` (N1, *fail-closed* com rollback transacional e escrita dupla reflexa em `ContratoAuditLog`) para criação, edição, cancelamento, conclusão, aceite e gestão de documentos; e bloqueio de transições entre estados terminais (`concluido` ↔ `cancelado`) ou com pedidos/ciclos em aberto.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/contratos/requirements.md` | `#rn-cnt-18` | `regra-alterada` | Tokens de aceite/e-mail ocultos quando `DEBUG=False` ou não-admin; 7 operações críticas de contrato gravam `ForensicAuditLog` N1 em modo *fail-closed*. |
| `_reversa_sdd/contratos/requirements.md` | `#rn-cnt-04` | `regra-alterada` | `cancelar` e `concluir` validam `ContratoService.validar_encerramento`, bloqueando `concluido` ↔ `cancelado` e pedidos/ciclos em aberto. |

## Regras sob vigilância

- `W001`, `W002`, `W003` — ver `_reversa_forward/005-contratos-tokens-forense-terminais/regression-watch.md`.

## Fontes

- `_reversa_forward/005-contratos-tokens-forense-terminais/requirements.md`
- `_reversa_forward/005-contratos-tokens-forense-terminais/legacy-impact.md`
- `_reversa_forward/005-contratos-tokens-forense-terminais/regression-watch.md`
- `_reversa_forward/005-contratos-tokens-forense-terminais/progress.jsonl`
