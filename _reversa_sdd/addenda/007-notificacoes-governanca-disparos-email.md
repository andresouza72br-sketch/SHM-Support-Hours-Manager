# Adendo de Convergência — 007 Notificações e Contratos (`Pergunta 16`)

> Feature: `007-notificacoes-governanca-disparos-email` | Data: `2026-12-16` | Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementadas todas as regras da Pergunta 16 (`6/6` ações): governança de `enviar_extrato_oficial_email` (`CONTRATO_EXTRATO_OFICIAL`, `ativo=True` e validação de destinatários vinculados) e `notificar_evento_ciclo`; supressão real quando todos os papéis estiverem desativados; escape HTML contra XSS, rodapé dinâmico, envio `CC-only` e `fail_silently=False` em `testar-disparo`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/contratos/requirements.md` | `#rn-cnt-16` | `regra-alterada` | `enviar_extrato_oficial_email` governado por `NotificacaoConfigService`, filtrando `ativo=True` e rejeitando não vinculados. |
| `_reversa_sdd/notificacoes/edge-cases.md` | `#ec-not-05..08` | `regra-alterada` | Supressão sem fallback quando `dests_cfg` vazio, escape HTML, rodapé dinâmico, envio `CC-only` e `fail_silently=False` em `testar-disparo`. |

## Regras sob vigilância

- `W001`, `W002`, `W003` — ver `_reversa_forward/007-notificacoes-governanca-disparos-email/regression-watch.md`.

## Fontes

- `_reversa_forward/007-notificacoes-governanca-disparos-email/requirements.md`
- `_reversa_forward/007-notificacoes-governanca-disparos-email/legacy-impact.md`
- `_reversa_forward/007-notificacoes-governanca-disparos-email/regression-watch.md`
- `_reversa_forward/007-notificacoes-governanca-disparos-email/progress.jsonl`
