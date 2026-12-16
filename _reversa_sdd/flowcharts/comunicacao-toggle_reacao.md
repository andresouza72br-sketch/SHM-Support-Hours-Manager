# Fluxograma — `ComentarioService.toggle_reacao`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/comunicacao/services.py:49-65`)

```mermaid
flowchart TD
    A["POST /api/v1/comunicacao/comentarios/{id}/reagir/"] --> B["tipo = request.data.get('tipo', 'like')"]
    B --> C["ReacaoComentario.objects.get_or_create(comentario, autor, tipo)"]
    C --> D{"created == True?"}
    D -->|"Sim"| E["acao = 'adicionada'; user_reacted = True"]
    D -->|"Não"| F["reacao.delete(); acao = 'removida'; user_reacted = False"]
    E --> G["total = comentario.reacoes.count()"]
    F --> G
    G --> H["Retorna {acao, tipo, reacoes_count, user_reacted}"]
```
