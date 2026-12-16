# Fluxograma Geral — Módulo `comunicacao`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/comunicacao/views.py`, `services.py`, `models.py`)

```mermaid
flowchart TD
    A["Requisição /api/v1/comunicacao/comentarios/"] --> B{"Operação"}
    B -->|"GET list/retrieve (IsAuthenticated)"| C["Filtra ?ciclo=, ?tarefa=, parent__isnull=True (salvo include_replies) e tenant cliente"]
    B -->|"POST (IsAuthenticated)"| D["ComentarioService.criar_comentario (até 3 anexos <= 25MB + Drive + NotificacaoService)"]
    B -->|"PUT/PATCH/DELETE (IsAuthorOrReadOnly)"| E["Permite apenas ao autor original; DELETE dispara expurgo de anexos"]
    B -->|"POST|DELETE /{id}/remover_anexo/ (IsAuthorOrReadOnly)"| F["Remove AnexoComentario -> post_delete apaga Drive e arquivo local"]
    B -->|"POST /{id}/reagir/ (IsAuthenticated)"| G["ComentarioService.toggle_reacao (idempotente por comentario, autor, tipo)"]
    B -->|"POST /{id}/converter_em_tarefa/ (IsEmpresaUser)"| H["ComentarioService.converter_em_tarefa (cria Tarefa PREVISTA e vincula)"]
```
