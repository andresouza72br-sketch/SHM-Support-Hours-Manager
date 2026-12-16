# Fluxograma — `ComentarioService.criar_comentario`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/comunicacao/services.py:15-46`, `models.py:51-79`)

```mermaid
flowchart TD
    A["POST /api/v1/comunicacao/comentarios/"] --> B["Extrai arquivos ('arquivos' ou 'anexos')"]
    B --> C{"Possui arquivos?"}
    C -->|"Sim"| D{"len(arquivos) > 3?"}
    D -->|"Sim"| X1["ValidationError -> HTTP 400"]
    D -->|"Não"| E["validar_arquivo_anexo(arq) para cada arquivo"]
    E --> F["serializer.save(autor=request.user)"]
    C -->|"Não"| F
    F --> G{"Possui arquivos?"}
    G -->|"Sim"| H["Para cada arq: cria AnexoComentario -> post_save calcula SHA-256 e agenda Drive"]
    G -->|"Não"| I["Tenta NotificacaoService.notificar_novo_comentario(comentario)"]
    H --> I
    I --> J["Retorna comentario"]
```
