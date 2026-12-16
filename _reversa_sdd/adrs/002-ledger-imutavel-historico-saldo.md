# ADR 002: Ledger Imutável Append-Only para Movimentações de Saldo

## Status
Aprovado / Implementado

## Contexto
O controle de saldo de contratos exige auditoria financeira rigorosa e proteção contra adulterações acidentais ou intencionais em bancos de dados.

## Decisão
Implementar a entidade `HistoricoSaldo` como um ledger append-only e imutável. Toda alteração de saldo exige transação com bloqueio pessimista (`select_for_update`) e gera um registro com saldo resultante, tipo de operação, carimbo temporal, IP de origem e autor.

## Alternativas Consideradas
- **Coluna mutável `saldo` atualizada via `UPDATE` direto sem histórico detalhado (`🟡 INFERIDO`):** Descartado por impossibilitar reconstrução histórica do saldo e violar requisitos de auditabilidade financeira.
- **Event Sourcing completo em repositório separado (`🟡 INFERIDO`):** Descartado por elevar a complexidade operacional para um monólito Django transacional.

## Consequências
- **Positivas:** Conformidade total para auditorias fiscais e contratuais; impossibilidade de saldo inconsistente sem registro rastreável.