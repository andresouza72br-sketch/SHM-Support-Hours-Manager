# Fluxograma Geral — Módulo `tarefas`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/tarefas/views.py`, `serializers.py`, `models.py`, `services.py`)

```mermaid
flowchart TD
    A["Requisição /api/v1/tarefas/"] --> B{"Operação"}
    B -->|"GET list / retrieve (IsAuthenticated)"| C["Retorna queryset Tarefa (select_related ciclo, operador)"]
    B -->|"POST / PUT / PATCH / DELETE (IsEmpresaUser)"| D["TarefaSerializer valida horas >= 0 e descricao não vazia"]
    D --> E{"POST/PUT/PATCH ou DELETE?"}
    E -->|"POST / PUT / PATCH"| F["Tarefa.save() [@transaction.atomic]"]
    E -->|"DELETE"| G["Tarefa.delete() [@transaction.atomic]"]
    F --> H["TarefaService.recalcular_horas_ciclo(ciclo)"]
    G --> H
    H --> I["Atualiza shm_ciclo.horas_realizadas = SUM(tarefas realizadas)"]
```
