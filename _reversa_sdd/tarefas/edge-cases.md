# Módulo `tarefas` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-TAR-01 — Ausência de isolamento multi-tenant (`get_queryset`) no `TarefaViewSet`
- **Evidência:** `backend/apps/tarefas/views.py:10, 13-16`, `_reversa_sdd/permissions.md` (Seção 4), `_reversa_sdd/architecture.md:111` (`DT-01`) 🟢
- **Comportamento atual:** `TarefaViewSet` define `queryset = Tarefa.objects.select_related("ciclo", "operador").all()` e, para `list` e `retrieve`, aplica apenas `permissions.IsAuthenticated()` sem sobrescrever `get_queryset()`. 🟢
- **Especificação-alvo validada:** `TarefaViewSet.get_queryset()` deve filtrar por `ciclo__pedido__cliente_id == request.user.cliente_id` quando o usuário for de cliente (`_reversa_sdd/questions.md#pergunta-8.1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta / Crítica (vazamento cross-tenant corrigido na spec alvo). 🟢

### EC-TAR-02 — Mutação e exclusão permitidas em tarefas de ciclos já `aceito` ou `cancelado`
- **Evidência:** `backend/apps/tarefas/views.py:9-36`, `backend/apps/tarefas/models.py:39-50`, `backend/apps/tarefas/services.py:16-91`, `backend/apps/ciclos/services.py:240-326` 🟢
- **Comportamento atual:** No legado, nem `TarefaViewSet`, nem `TarefaSerializer`, nem `TarefaService` verificam `ciclo.status` antes de criar, editar ou excluir uma `Tarefa`. 🟢
- **Especificação-alvo validada:** O CRUD de `Tarefa` (criação, edição e remoção) deve ser bloqueado quando o `Ciclo` pai estiver em `aceito` ou `cancelado` (`_reversa_sdd/questions.md#pergunta-8.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta / Crítica (proteção contra dessincronização com `HistoricoSaldo`). 🟢

### EC-TAR-03 — Alteração da FK `ciclo` via `PUT`/`PATCH` deixa o ciclo de origem desatualizado
- **Evidência:** `backend/apps/tarefas/models.py:39-43`, `backend/apps/tarefas/serializers.py:15-18`, `backend/apps/tarefas/services.py:62-76` 🟢
- **Comportamento atual:** `TarefaSerializer` expõe `ciclo` como gravável em atualizações (`read_only_fields` contém apenas `["id", "criado_em", "atualizado_em"]`). 🟢
- **Especificação-alvo validada:** O campo `ciclo` na `Tarefa` deve ser imutável após a criação (`_reversa_sdd/questions.md#pergunta-8.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (inconsistência evitada pela imutabilidade de `ciclo` na spec alvo). 🟢

### EC-TAR-04 — Bypass do recálculo em operações ORM em lote
- **Evidência:** `backend/apps/tarefas/models.py:39-50`, `backend/apps/tarefas/services.py:16-32` 🟢
- **Comportamento atual:** O disparo automático de `TarefaService.recalcular_horas_ciclo` depende exclusivamente dos métodos de instância `Tarefa.save()` e `Tarefa.delete()`. Qualquer operação em lote no Django ORM (`Tarefa.objects.filter(...).update(...)`, `bulk_create`, `bulk_update`, `QuerySet.delete()`) — ou exclusão em cascata vinda de `Ciclo` — ignora `save()`/`delete()`, não recalculando `ciclo.horas_realizadas`. 🟢
- **Severidade / Impacto:** Média (risco de divergência se scripts ou futuras rotinas usarem operações em lote). 🟢

### EC-TAR-05 — Ausência de lock pessimista (`select_for_update()`) em `recalcular_horas_ciclo`
- **Evidência:** `backend/apps/tarefas/services.py:16-32`, `backend/apps/tarefas/models.py:39-50` 🟢
- **Comportamento atual:** Embora `Tarefa.save()` e `Tarefa.delete()` abram `transaction.atomic()`, `recalcular_horas_ciclo(ciclo)` executa `SUM` e `ciclo.save(update_fields=...)` sem bloquear a linha de `shm_ciclo` via `Ciclo.objects.select_for_update()`. Sob duas requisições concorrentes apontando tarefas no mesmo ciclo, ambas podem ler estados parciais e a última gravação sobrescrever `ciclo.horas_realizadas` com valor defasado (*lost update*). 🟢
- **Severidade / Impacto:** Média (race condition sob apontamentos simultâneos no mesmo ciclo). 🟢

### EC-TAR-06 — `TarefaViewSet` não delega ao `TarefaService` e aceita `operador` arbitrário ou nulo
- **Evidência:** `backend/apps/tarefas/views.py:18-36`, `backend/apps/tarefas/services.py:35-91`, `backend/apps/tarefas/serializers.py:17-18`, `frontend/src/pages/ExecucaoCicloPage.tsx:199` 🟢
- **Comportamento atual:** `TarefaViewSet` usa `ModelViewSet` padrão (`serializer.save()` e `super().perform_destroy`) sem chamar `TarefaService.criar_tarefa`, `atualizar_tarefa` ou `remover_tarefa` (mantendo esses métodos usados apenas fora da API). Além disso, `perform_create` não força `operador=request.user` quando omitido e aceita qualquer `operador` válido enviado no JSON (inclusive `null` ou outro usuário), enquanto `perform_update` não emite nenhum `logger.info`. 🟢
- **Severidade / Impacto:** Média (divergência entre camada de serviço e API, e perda de padronização de autoria/auditoria em updates). 🟢

### EC-TAR-07 — Ausência de filtros por `ciclo`, `status` ou `operador` em `GET /api/v1/tarefas/`
- **Evidência:** `backend/apps/tarefas/views.py:9-12` 🟢
- **Comportamento atual:** `TarefaViewSet` não declara `filter_backends`, `filterset_fields` nem lê `self.request.query_params`. Chamar `GET /api/v1/tarefas/?ciclo=21` retorna todas as tarefas paginadas (`PAGE_SIZE=20`) ignorando o filtro solicitado. *(Por isso, o frontend lê tarefas aninhadas diretamente via `CicloSerializer`.)* 🟢
- **Severidade / Impacto:** Média (comportamento inesperado caso consumidores da API tentem filtrar por query string). 🟢

### EC-TAR-08 — Validações de horas não negativas e descrição não vazia restritas ao serializer
- **Evidência:** `backend/apps/tarefas/models.py:18-20`, `backend/apps/tarefas/services.py:35-76`, `backend/apps/tarefas/serializers.py:8-13, 20-23` 🟢
- **Comportamento atual:** `min_value=Decimal("0.00")` e `validate_descricao` estão implementados apenas em `TarefaSerializer`. Chamadas internas via `TarefaService.criar_tarefa` ou `Tarefa.objects.create` permitem gravar `horas_realizadas < 0`, `horas_estimadas < 0` ou `descricao` em branco, pois o model não possui `MinValueValidator(Decimal("0.00"))` nem `clean()` obrigatório. 🟢
- **Severidade / Impacto:** Baixa / Média (possível entrada de valores negativos por chamadas internas fora do DRF). 🟢

### EC-TAR-09 — Ausência de validação cruzada entre `status` e `horas_realizadas`
- **Evidência:** `backend/apps/tarefas/serializers.py:5-23`, `backend/apps/tarefas/models.py:19-21` 🟢
- **Comportamento atual:** O serializer aceita combinações semanticamente inconsistentes como `status="prevista"` com `horas_realizadas="5.00"` (horas que ficam armazenadas mas não somam no ciclo) ou `status="realizada"` com `horas_realizadas="0.00"`. 🟢
- **Severidade / Impacto:** Baixa (confusão visual se um operador preencher horas realizadas esquecendo de mudar o status de `prevista` para `realizada`). 🟢

### EC-TAR-10 — `operador_nome` vazio sem fallback e desvinculação silenciosa por `SET_NULL`
- **Evidência:** `backend/apps/tarefas/serializers.py:6`, `backend/apps/tarefas/models.py:22-28`, `backend/apps/comunicacao/models.py:18, 29`, `backend/apps/schedule/models.py:44-51` 🟢
- **Comportamento atual:** `operador_nome` usa `source="operador.get_full_name"`, retornando string vazia `""` quando o usuário não tem `first_name`/`last_name` preenchidos (sem fallback para `username`) e `null` quando `operador` é `None`. Adicionalmente, ao excluir uma `Tarefa`, os vínculos em `Comentario.tarefa`, `Comentario.tarefa_convertida` e `Agendamento.tarefa` são silenciosamente definidos como `NULL` por `on_delete=models.SET_NULL`. 🟢
- **Severidade / Impacto:** Baixa (exibição sem nome no frontend ou perda silenciosa da referência de origem em comentários convertidos). 🟢
