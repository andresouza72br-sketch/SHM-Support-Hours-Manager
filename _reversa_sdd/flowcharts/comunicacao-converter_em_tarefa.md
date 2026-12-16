# Fluxograma — `ComentarioService.converter_em_tarefa`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/comunicacao/services.py:68-93`, `views.py:104-116`)

```mermaid
flowchart TD
    A["POST /api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/ (IsEmpresaUser)"] --> B{"comentario.ciclo existe?"}
    B -->|"Não"| X["HTTP 400 / ValueError: Comentário deve estar vinculado a um ciclo"]
    B -->|"Sim"| C["horas = horas_estimadas ou Decimal('1.00'); desc = descricao ou comentario.texto"]
    C --> D["transaction.atomic(): Tarefa.objects.create(ciclo, descricao, horas_estimadas, PREVISTA, operador)"]
    D --> E["comentario.tarefa_convertida = tarefa; comentario.save()"]
    E --> F["Retorna {detail, tarefa_id}"]
```
