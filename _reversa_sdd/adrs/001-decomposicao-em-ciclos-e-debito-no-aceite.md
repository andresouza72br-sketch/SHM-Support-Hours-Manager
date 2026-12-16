# ADR 001: Decomposição Atômica em Ciclos e Débito de Saldo no Aceite Formal

## Status
Aprovado / Implementado

## Contexto
Sistemas tradicionais de chamados e suporte debitam horas estimadas na abertura do chamado ou exigem fechamento manual no final do mês, gerando atrito financeiro com o cliente tomador quando o escopo muda ou o chamado sofre cancelamento parcial.

## Decisão
1. Decompor cada pedido de suporte em múltiplos ciclos atômicos classificados por especialidade (Corretiva, Evolutiva, Análise, etc.).
2. A aprovação de orçamento pelo cliente autoriza o início do trabalho técnico, mas **não consome saldo**.
3. O débito no ledger do contrato ocorre **exclusivamente no momento em que o cliente assina o Aceite Formal**, debitando as horas reais executadas nas tarefas.

## Alternativas Consideradas
- **Débito imediato na abertura do pedido com estorno posterior (`🟡 INFERIDO`):** Descartado por gerar bloqueio artificial de saldo em demandas ainda não orçadas e multiplicar lançamentos de estorno em caso de cancelamento ou mudança de escopo.
- **Fechamento consolidado mensal em lote (`🟡 INFERIDO`):** Descartado por postergar a visibilidade de consumo de franquia até o fim do mês e aumentar disputas na homologação em lote.

## Consequências
- **Positivas:** Transparência total; eliminação de horas presas em chamados não executados; rastreabilidade precisa.
- **Mitigações:** Exige disciplina técnica no apontamento das tarefas reais.