# Mapeamento do Legado — Módulo `comunicacao`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/comunicacao/models.py` | 1–131 | `Comentario` (L15–33), `AnexoComentario` (L36–48), `disparar_sincronizacao_anexo_comentario` (L51–79), `remover_arquivo_fisico_anexo_comentario` (L82–99), `ReacaoComentario` (L102–131) |
| `backend/apps/comunicacao/services.py` | 1–93 | `ComentarioService` (`criar_comentario` L15–46, `toggle_reacao` L49–65, `converter_em_tarefa` L68–93) |
| `backend/apps/comunicacao/views.py` | 1–116 | `IsAuthorOrReadOnly` (L10–19), `ComentarioViewSet` (`get_queryset` L26–49, `perform_create` L56–66, `remover_anexo` L68–85, `reagir` L87–102, `converter_em_tarefa` L104–116) |
| `backend/apps/comunicacao/serializers.py` | 1–76 | `AnexoComentarioSerializer` (L5–10), `ReacaoComentarioSerializer` (L13–19), `BaseComentarioSerializer` (L22–46), `RespostaComentarioSerializer` (L49–61), `ComentarioSerializer` (L64–76) |
| `backend/apps/comunicacao/urls.py` | 1–7 | `DefaultRouter` registrando `ComentarioViewSet` em `/api/v1/comunicacao/comentarios/` |
| `backend/apps/comunicacao/admin.py` | 1–21 | `AnexoComentarioInline` (L4–6), `ComentarioAdmin` (L8–17), `AnexoComentarioAdmin` (L19–21) |
| `backend/apps/comunicacao/apps.py` | 1–5 | `ComunicacaoConfig` |
| `backend/apps/comunicacao/migrations/0001_initial.py` | 1–52 | Criação de `Comentario` e `AnexoComentario` |
| `backend/apps/comunicacao/migrations/0002_comentario_parent_reacaocomentario.py` | 1–53 | Adição de `Comentario.parent` e criação de `ReacaoComentario` |
| `backend/apps/comunicacao/migrations/0003_alter_reacaocomentario_atualizado_em_and_more.py` | 1–23 | Ajuste de `criado_em`/`atualizado_em` em `ReacaoComentario` |
| `backend/apps/comunicacao/migrations/0004_alter_reacaocomentario_options_and_more.py` | 1–33 | Adição de `AnexoComentario.hash_sha256`, `upload_to` dinâmico e default `tipo="curtir"` |
