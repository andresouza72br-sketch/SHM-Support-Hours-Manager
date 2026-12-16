# Fluxograma por Função — `TarefaService.recalcular_horas_ciclo`

> Arquivo: `backend/apps/tarefas/models.py:39-50` e `services.py:16-32`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["Tarefa.save() ou Tarefa.delete()"] --> B["Abre transaction.atomic()"]
    B --> C["Persiste ou remove registro em shm_tarefa"]
    C --> D["Chama TarefaService.recalcular_horas_ciclo(ciclo)"]
    D --> E["Filtra ciclo.tarefas com status == 'realizada'"]
    E --> F["Calcula Coalesce(Sum('horas_realizadas'), Decimal('0.00'))"]
    F --> G["Atualiza ciclo.horas_realizadas + ciclo.atualizado_em (update_fields)"]
    G --> H["Registra logger.info e retorna total_realizadas"]
```
