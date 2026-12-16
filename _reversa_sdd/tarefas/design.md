# Módulo `tarefas` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/tarefas/`)
Mapeados em `backend/config/urls.py:39` → `backend/apps/tarefas/urls.py:4-7` via `DefaultRouter` (`basename="tarefas"`). 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/tarefas/` | Query param `page` (`PAGE_SIZE=20`) | Lista paginada de `TarefaSerializer` (ordenada por `criado_em`) | 200, 401 | `IsAuthenticated` (`views.py:13-16`) 🟢 |
| POST | `/api/v1/tarefas/` | `TarefaSerializer` (`ciclo`, `descricao`, `horas_estimadas?`, `horas_realizadas?`, `status?`, `operador?`) | `TarefaSerializer` | 201, 400, 401, 403 | `IsEmpresaUser` (`views.py:13-25`) 🟢 |
| GET | `/api/v1/tarefas/{id}/` | `id: integer` (path) | `TarefaSerializer` | 200, 401, 404 | `IsAuthenticated` (`views.py:13-16`) 🟢 |
| PUT | `/api/v1/tarefas/{id}/` | `TarefaSerializer` completo | `TarefaSerializer` | 200, 400, 401, 403, 404 | `IsEmpresaUser` (`views.py:13-16`) 🟢 |
| PATCH | `/api/v1/tarefas/{id}/` | Parcial de `TarefaSerializer` | `TarefaSerializer` | 200, 400, 401, 403, 404 | `IsEmpresaUser` (`views.py:13-16`) 🟢 |
| DELETE | `/api/v1/tarefas/{id}/` | `id: integer` (path) | — | 204, 401, 403, 404 | `IsEmpresaUser` (`views.py:13-16, 27-36`) 🟢 |

### Classes, Models, Serializers, Serviços, Views e Admin

| Símbolo | Assinatura / Tipo | Retorno | Observação |
|---------|-------------------|---------|------------|
| `StatusTarefa` | `models.TextChoices` | Enum (`3` estados) | `PREVISTA="prevista"`, `REALIZADA="realizada"`, `CANCELADA="cancelada"` (`models.py:6-9`) 🟢 |
| `Tarefa` | `TimeStampedModel` (`shm_tarefa`) | Model | FKs `ciclo` (`CASCADE`) e `operador` (`SET_NULL`); `ordering = ["criado_em"]` (`models.py:11-37`) 🟢 |
| `Tarefa.save` | `(*args, **kwargs)` | `None` | Abre `transaction.atomic()`, chama `super().save(...)` e `TarefaService.recalcular_horas_ciclo(self.ciclo)` (`models.py:39-43`) 🟢 |
| `Tarefa.delete` | `(*args, **kwargs)` | `tuple[int, dict]` *(implícito sem `return`)* | Abre `transaction.atomic()`, guarda `ciclo = self.ciclo`, executa `super().delete(...)` e chama `TarefaService.recalcular_horas_ciclo(ciclo)` (`models.py:45-50`) 🟢 |
| `TarefaService.recalcular_horas_ciclo` | `(ciclo)` | `Decimal` | Agrega `Coalesce(Sum("horas_realizadas"), Decimal("0.00"))` para `status="realizada"` e salva `ciclo` com `update_fields=["horas_realizadas", "atualizado_em"]` (`services.py:15-32`) 🟢 |
| `TarefaService.criar_tarefa` | `(ciclo, descricao: str, horas_estimadas: Decimal = Decimal("0.00"), horas_realizadas: Decimal = Decimal("0.00"), status: str = StatusTarefa.PREVISTA, operador=None)` | `Tarefa` | `@transaction.atomic`; cria `Tarefa` via `objects.create` (aciona `save()` e recálculo) e loga criação (`services.py:34-59`) 🟢 |
| `TarefaService.atualizar_tarefa` | `(tarefa: Tarefa, **campos)` | `Tarefa` | `@transaction.atomic`; aplica `setattr` para cada campo, chama `tarefa.save()` e loga atualização (`services.py:61-76`) 🟢 |
| `TarefaService.remover_tarefa` | `(tarefa: Tarefa)` | `None` | `@transaction.atomic`; captura IDs para log e chama `tarefa.delete()` (`services.py:78-91`) 🟢 |
| `TarefaSerializer` | `serializers.ModelSerializer` | `dict` | `fields="__all__"`, `read_only_fields=["id", "criado_em", "atualizado_em"]`, adiciona `operador_nome` e `status_display` (`serializers.py:5-18`) 🟢 |
| `TarefaSerializer.validate_descricao` | `(self, value)` | `str` | Rejeita string vazia/só espaços com `ValidationError` e retorna `value.strip()` (`serializers.py:20-23`) 🟢 |
| `TarefaViewSet` | `viewsets.ModelViewSet` | ViewSet | `queryset = Tarefa.objects.select_related("ciclo", "operador").all()`; `get_permissions`, `perform_create`, `perform_destroy` (`views.py:9-36`) 🟢 |
| `TarefaAdmin` | `admin.ModelAdmin` | ModelAdmin | Registrado para `Tarefa` com `list_display`, `list_filter` e `search_fields` (`admin.py:4-8`) 🟢 |
| `TarefasConfig` | `AppConfig` | Config | `default_auto_field = 'django.db.models.BigAutoField'`, `name = 'apps.tarefas'` (`apps.py:3-5`) 🟢 |

## Fluxo Principal

```mermaid
flowchart TD
    A["Requisição /api/v1/tarefas/"] --> B{"Método HTTP"}
    B -->|"GET list / retrieve"| C["Verifica IsAuthenticated"]
    C --> D["Consulta Tarefa.objects.select_related('ciclo', 'operador')"]
    B -->|"POST / PUT / PATCH / DELETE"| E["Verifica IsEmpresaUser"]
    E -->|"POST / PUT / PATCH"| F["TarefaSerializer valida horas >= 0 e descricao não vazia"]
    F --> G["Tarefa.save() dentro de transaction.atomic()"]
    E -->|"DELETE"| H["Tarefa.delete() guarda ciclo e remove registro em transaction.atomic()"]
    G --> I["TarefaService.recalcular_horas_ciclo(ciclo)"]
    H --> I
    I --> J["Filtra ciclo.tarefas com status == 'realizada'"]
    J --> K["Coalesce(Sum('horas_realizadas'), Decimal('0.00'))"]
    K --> L["Atualiza ciclo.horas_realizadas + ciclo.atualizado_em (update_fields)"]
```

1. **Apontamento / Criação de Tarefa (`POST /api/v1/tarefas/`):** `TarefaViewSet.get_permissions()` exige `IsEmpresaUser` (`views.py:13-16`). `TarefaSerializer` valida `horas_estimadas >= 0.00`, `horas_realizadas >= 0.00` e `descricao` não vazia (`serializers.py:8-23`). `perform_create` executa `serializer.save()` e registra `logger.info` (`views.py:18-25`). Internamente, `Tarefa.save()` abre `transaction.atomic()`, persiste o registro em `shm_tarefa` e chama `TarefaService.recalcular_horas_ciclo(self.ciclo)` (`models.py:39-43`). 🟢
2. **Edição e Mudança de Status (`PUT` / `PATCH /api/v1/tarefas/{id}/`):** Após autorização por `IsEmpresaUser` e validação pelo `TarefaSerializer`, o DRF invoca `perform_update` padrão → `serializer.save()` → `Tarefa.save()`, executando o mesmo recálculo atômico em `ciclo.horas_realizadas` (`views.py:13-16`, `models.py:39-43`). 🟢
3. **Exclusão de Tarefa (`DELETE /api/v1/tarefas/{id}/`):** `TarefaViewSet.perform_destroy` captura `tarefa_id` e `ciclo_id`, chama `super().perform_destroy(instance)` e registra `logger.info` (`views.py:27-36`). `Tarefa.delete()` abre `transaction.atomic()`, guarda `ciclo = self.ciclo`, executa `super().delete()` e chama `TarefaService.recalcular_horas_ciclo(ciclo)` (`models.py:45-50`). 🟢
4. **Conversão de Comentário em Tarefa (`apps.comunicacao`):** `ComentarioService.converter_em_tarefa` cria atomicamente `Tarefa` com `status=StatusTarefa.PREVISTA` e `horas_estimadas=horas` (default `Decimal("1.00")`) e vincula em `comentario.tarefa_convertida` (`backend/apps/comunicacao/services.py:68-93`). 🟢

## Fluxos Alternativos
- **Falha de validação (`400 Bad Request`):** Envio de `descricao` vazia/só espaços, `horas_estimadas < 0`, `horas_realizadas < 0`, `status` fora de `StatusTarefa` ou `ciclo` inexistente retorna erro DRF antes de invocar `Tarefa.save()` (`serializers.py:8-23`, `backend/apps/core/exceptions.py`). 🟢
- **Falha de autenticação ou permissão (`401` / `403`):** Requisição sem token válido retorna `401 Unauthorized`; usuário `CLIENTE_GERENTE` ou `CLIENTE_COLABORADOR` tentando `POST`/`PUT`/`PATCH`/`DELETE` recebe `403 Forbidden` via `IsEmpresaUser` (`views.py:13-16`). 🟢
- **Tarefas com status `prevista` ou `cancelada`:** São persistidas normalmente em `shm_tarefa` e disparam `recalcular_horas_ciclo`, porém são excluídas do filtro `.filter(status=StatusTarefa.REALIZADA)`, não somando em `ciclo.horas_realizadas` (`services.py:21-23`). 🟢
- **Ciclo sem nenhuma tarefa realizada:** Quando todas as tarefas realizadas são canceladas ou removidas, `Coalesce(Sum("horas_realizadas"), Decimal("0.00"))` garante o retorno `Decimal("0.00")`, evitando `None` no campo não nulo `ciclo.horas_realizadas` (`services.py:21-26`). 🟢
- **Exclusão do `Ciclo` ou do `User` operador:** Deletar um `Ciclo` remove todas as suas `Tarefa` via `CASCADE` (`models.py:12-17`); deletar o usuário `operador` mantém a `Tarefa` no histórico com `operador = NULL` via `SET_NULL` (`models.py:22-28`). 🟢

## Dependências
- **`core`:** `TimeStampedModel` (campos `criado_em` e `atualizado_em`), `IsEmpresaUser` (controle RBAC de escrita em `views.py:5, 15`), `custom_exception_handler` (`settings.py:196`). 🟢
- **`ciclos`:** Modelo alvo `ciclos.Ciclo` (FK `CASCADE` em `models.py:13`) e consumidor `CicloSerializer` (`ciclos/serializers.py:3, 20`) que embute `tarefas` em todo payload de ciclo. 🟢
- **`accounts`:** `settings.AUTH_USER_MODEL` (FK `operador` com `SET_NULL` em `models.py:23`) e método `operador.get_full_name` usado em `TarefaSerializer.operador_nome` (`serializers.py:6`). 🟢
- **Consumidores externos do módulo:** `comunicacao` (`Comentario.tarefa`, `Comentario.tarefa_convertida`, `ComentarioService.converter_em_tarefa`), `schedule` (`Agendamento.tarefa`), `frontend` (`clientService.tarefas`, `ExecucaoCicloPage.tsx`, `CicloCarousel.tsx`). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Recálculo acoplado aos hooks `save()` e `delete()` do Model em vez de Django `signals` | `backend/apps/tarefas/models.py:39-50` | 🟢 |
| Uso de `Coalesce(Sum("horas_realizadas"), Decimal("0.00"))` para evitar `None` quando o ciclo não possui tarefas realizadas | `backend/apps/tarefas/services.py:21-23` | 🟢 |
| Uso de `ciclo.save(update_fields=["horas_realizadas", "atualizado_em"])` para atualização cirúrgica sem disparar regravação completa do ciclo | `backend/apps/tarefas/services.py:26` | 🟢 |
| `operador` com `on_delete=models.SET_NULL` preservando apontamentos de horas mesmo se o técnico for excluído | `backend/apps/tarefas/models.py:22-28` | 🟢 |
| Import tardio (`from apps.tarefas.services import TarefaService`) dentro de `save()` e `delete()` para evitar import circular entre `models.py` e `services.py` | `backend/apps/tarefas/models.py:42, 49` | 🟢 |
| `TarefaViewSet` persiste diretamente via `ModelViewSet` (`serializer.save()` / `super().perform_destroy`) sem chamar `TarefaService.criar_tarefa`/`atualizar_tarefa`/`remover_tarefa` | `backend/apps/tarefas/views.py:18-36`, `services.py:35-91` | 🟢 |

## Estado Interno
- **Tabela `shm_tarefa` (`backend/apps/tarefas/models.py:11-35`, `migrations/0001_initial.py:19-37`):** 🟢
  - `id`: `BigAutoField` PK
  - `criado_em`: `DateTimeField(auto_now_add=True, db_index=True)` (herdado de `TimeStampedModel`)
  - `atualizado_em`: `DateTimeField(auto_now=True)` (herdado de `TimeStampedModel`)
  - `ciclo_id`: `ForeignKey("ciclos.Ciclo", on_delete=CASCADE, related_name="tarefas")`
  - `descricao`: `TextField`
  - `horas_estimadas`: `DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))`
  - `horas_realizadas`: `DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))`
  - `status`: `CharField(max_length=15, choices=StatusTarefa.choices, default="prevista")`
  - `operador_id`: `ForeignKey(AUTH_USER_MODEL, on_delete=SET_NULL, null=True, blank=True, related_name="tarefas_executadas")`
  - **Ordenação padrão (`Meta.ordering`):** `["criado_em"]`. 🟢
- **Máquina de estados (`StatusTarefa`):** `prevista` (inicial) → `realizada` (computada em `ciclo.horas_realizadas`) / `cancelada` (não computada); no código atual todas as transições entre os 3 estados são livres via `PUT`/`PATCH` ou `atualizar_tarefa`, sem guarda de transição (`_reversa_sdd/state-machines.md:170-189`). 🟢

## Observabilidade
- **`services.py:27-31` (`recalcular_horas_ciclo`):** `logger.info("Horas do ciclo #%s recalculadas com sucesso: %sh realizadas", ciclo.id, total_realizadas)`. 🟢
- **`services.py:50-58` (`criar_tarefa`):** `logger.info("Tarefa #%s criada no ciclo #%s: %s (status=%s, estimadas=%sh, realizadas=%sh)", ...)`. 🟢
- **`services.py:70-75` (`atualizar_tarefa`):** `logger.info("Tarefa #%s atualizada (campos: %s, novo_status=%s)", ...)`. 🟢
- **`services.py:87-91` (`remover_tarefa`):** `logger.info("Tarefa #%s removida do ciclo #%s", tarefa_id, ciclo_id)`. 🟢
- **`views.py:20-25` (`perform_create`):** `logger.info("API Tarefa criada: id=%s no ciclo=%s pelo usuario=%s", ...)`. 🟢
- **`views.py:31-36` (`perform_destroy`):** `logger.info("API Tarefa removida: id=%s do ciclo=%s pelo usuario=%s", ...)`. 🟢
- **Ausência de log e trilha forense:** `TarefaViewSet` não implementa `perform_update` com log de alteração (ao contrário de `perform_create` e `perform_destroy`), e mutações em tarefas não geram `ContratoAuditLog` nem eventos de notificação próprios (`views.py:9-36`). 🟢

## Riscos e Lacunas
- 🟢 **Isolamento multi-tenant obrigatório em `GET /api/v1/tarefas/` (`EC-TAR-01`, `DT-01`, `questions.md#pergunta-8.1`):** No legado (`views.py:10`), `TarefaViewSet` não filtra `queryset`; na spec alvo, deve filtrar `get_queryset()` por `ciclo__pedido__cliente_id == user.cliente_id` quando usuário de cliente.
- 🟢 **Bloqueio pós-aceite/cancelamento do ciclo (`EC-TAR-02`, `questions.md#pergunta-8.3`):** O CRUD de `Tarefa` (criação, edição e remoção) deve ser bloqueado quando o `Ciclo` pai estiver em `aceito` ou `cancelado`.
- 🟢 **Imutabilidade do campo `ciclo` (`EC-TAR-03`, `questions.md#pergunta-8.3`):** O campo `ciclo` na `Tarefa` deve ser imutável após a criação (impedindo mudança via `PUT`/`PATCH`).
- 🟢 **Concorrência sem `select_for_update()` (`EC-TAR-05`):** `recalcular_horas_ciclo` lê e grava `ciclo.horas_realizadas` sem lock pessimista (`backend/apps/tarefas/services.py:16-32`), expondo apontamentos simultâneos no mesmo ciclo a *lost update*.
- 🟢 **Bypass em operações ORM em lote (`EC-TAR-04`):** A sincronização automática ocorre em `Tarefa.save()`/`Tarefa.delete()` (`backend/apps/tarefas/models.py:39-50`), logo `QuerySet.update()`, `bulk_create()`, `bulk_update()` e `QuerySet.delete()` não recalculam o ciclo.
- 🟢 **Desalinhamento entre `TarefaViewSet` e `TarefaService` (`EC-TAR-06`):** Os métodos `criar_tarefa`, `atualizar_tarefa` e `remover_tarefa` existem em `backend/apps/tarefas/services.py:35-91`, mas não são chamados pela API (`backend/apps/tarefas/views.py:18-36`).
