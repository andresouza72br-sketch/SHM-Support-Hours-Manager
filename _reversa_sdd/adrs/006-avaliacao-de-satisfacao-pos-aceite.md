# ADR 006: Avaliação de Satisfação com Rating e Feedback após Aceite

## Status
Aprovado / Implementado

## Contexto
A empresa prestadora necessita de métricas de qualidade do suporte técnico prestado ao final de cada entrega.

## Decisão
Ao concluir o aceite formal do ciclo, gerar automaticamente um convite para o cliente atribuir nota de 1 a 5 estrelas e comentário em `AvaliacaoCiclo`.

## Alternativas Consideradas
- **Pesquisa periódica desvinculada dos atendimentos (`🟡 INFERIDO`):** Descartado por baixa taxa de resposta e perda de contexto técnico sobre qual ciclo gerou satisfação ou insatisfação.
- **Avaliação obrigatória bloqueando o aceite formal (`🟡 INFERIDO`):** Descartado para não travar o faturamento/débito de horas caso o cliente não queira preencher comentário qualitativo no ato do aceite.

## Consequências
- **Positivas:** Coleta estruturada de CSAT por ciclo (`AvaliacaoCiclo`), auditada em `ContratoAuditLog` e notificada via evento `AVALIACAO_ATENDIMENTO`.
- **Trade-offs:** Avaliações permanecem opcionais e vinculadas a um link de validade estendida (`data_termino` do contrato ou 90 dias).