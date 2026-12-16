# Mapeamento do Legado — Módulo `tarefas`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/tarefas/models.py` | 1–50 | `StatusTarefa` (L6–9), `Tarefa` (L11–50, `save` L39–43, `delete` L45–50) |
| `backend/apps/tarefas/services.py` | 1–91 | `TarefaService` (`recalcular_horas_ciclo` L16–32, `criar_tarefa` L35–59, `atualizar_tarefa` L62–76, `remover_tarefa` L79–91) |
| `backend/apps/tarefas/views.py` | 1–36 | `TarefaViewSet` (`get_permissions` L13–16, `perform_create` L18–25, `perform_destroy` L27–36) |
| `backend/apps/tarefas/serializers.py` | 1–23 | `TarefaSerializer` (`validate_descricao` L20–23) |
| `backend/apps/tarefas/urls.py` | 1–7 | `DefaultRouter` registrando `TarefaViewSet` em `/api/v1/tarefas/` |
| `backend/apps/tarefas/admin.py` | 1–8 | `TarefaAdmin` |
| `backend/apps/tarefas/apps.py` | 1–5 | `TarefasConfig` |
| `backend/apps/tarefas/migrations/0001_initial.py` | 1–39 | Criação inicial da tabela `shm_tarefa` |
