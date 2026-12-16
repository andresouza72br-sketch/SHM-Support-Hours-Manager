# Módulo `tarefas` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências base disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `drf-spectacular >=0.28.0`). 🟢
- [ ] Módulos dependentes disponíveis: `core` (`TimeStampedModel`, `IsEmpresaUser`, `custom_exception_handler`), `ciclos` (`Ciclo` e migration `ciclos.0001_initial`) e `accounts` (`AUTH_USER_MODEL`). 🟢
- [ ] Variáveis e configuração DRF padrão (`DEFAULT_PERMISSION_CLASSES = IsAuthenticated`, `PAGE_SIZE = 20`) carregadas em `backend/config/settings.py:185-196`. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar enum `StatusTarefa` e model `Tarefa` com hooks atômicos**
  - Origem no legado: `backend/apps/tarefas/models.py:1-50`, `backend/apps/tarefas/migrations/0001_initial.py:1-39`
  - Critério de pronto: Tabela `shm_tarefa` criada herdando `TimeStampedModel`, com `StatusTarefa` (`prevista`, `realizada`, `cancelada`; default `prevista`), `ciclo` (`CASCADE`, `related_name="tarefas"`), `operador` (`SET_NULL`, `null=True, blank=True`, `related_name="tarefas_executadas"`), `descricao`, `horas_estimadas` e `horas_realizadas` (`DecimalField(8,2)`, default `Decimal("0.00")`), ordenação `["criado_em"]`, e `save()`/`delete()` executando dentro de `transaction.atomic()` com chamada a `TarefaService.recalcular_horas_ciclo`.
  - Confiança: 🟢

- [ ] **T-02 — Implementar `TarefaService.recalcular_horas_ciclo`**
  - Origem no legado: `backend/apps/tarefas/services.py:15-32`
  - Critério de pronto: Método estático agrega `ciclo.tarefas.filter(status=StatusTarefa.REALIZADA)` usando `Coalesce(Sum("horas_realizadas"), Decimal("0.00"))`, atualiza `ciclo.horas_realizadas`, persiste com `ciclo.save(update_fields=["horas_realizadas", "atualizado_em"])`, registra `logger.info` e retorna `total_realizadas`.
  - Confiança: 🟢

- [ ] **T-03 — Implementar métodos de domínio `criar_tarefa`, `atualizar_tarefa` e `remover_tarefa` em `TarefaService`**
  - Origem no legado: `backend/apps/tarefas/services.py:34-91`
  - Critério de pronto: Métodos decorados com `@transaction.atomic` realizam criação, atualização dinâmica de atributos + `save()`, e remoção + `delete()`, disparando logs informativos estruturados e mantendo `ciclo.horas_realizadas` sincronizado.
  - Confiança: 🟢

- [ ] **T-04 — Implementar `TarefaSerializer`**
  - Origem no legado: `backend/apps/tarefas/serializers.py:1-23`
  - Critério de pronto: `ModelSerializer` expondo `fields="__all__"`, `read_only_fields=["id", "criado_em", "atualizado_em"]`, campos derivados `operador_nome` (`operador.get_full_name`) e `status_display` (`get_status_display`), `DecimalField` com `min_value=Decimal("0.00")` e `default=Decimal("0.00")`, e `validate_descricao` rejeitando string vazia/só espaços e retornando `.strip()`.
  - Confiança: 🟢

- [ ] **T-05 — Implementar `TarefaViewSet` com segregação de permissões e logs de auditoria básica**
  - Origem no legado: `backend/apps/tarefas/views.py:1-36`
  - Critério de pronto: `ModelViewSet` com `queryset = Tarefa.objects.select_related("ciclo", "operador").all()`, `get_permissions()` exigindo `IsEmpresaUser()` em `create`, `update`, `partial_update`, `destroy` e `IsAuthenticated()` em leitura, além de `perform_create` e `perform_destroy` registrando `logger.info` com `id`, `ciclo_id` e `username`.
  - Confiança: 🟢

- [ ] **T-06 — Registrar rotas `/api/v1/tarefas/`, `TarefasConfig` e `TarefaAdmin`**
  - Origem no legado: `backend/apps/tarefas/urls.py:1-7`, `backend/config/urls.py:39`, `backend/apps/tarefas/apps.py:1-5`, `backend/apps/tarefas/admin.py:1-8`
  - Critério de pronto: `DefaultRouter` com `basename="tarefas"` incluído em `/api/v1/tarefas/`, app registrada em `INSTALLED_APPS` (`backend/config/settings.py:56`) e `TarefaAdmin` configurada no Django Admin com `list_display`, `list_filter` e `search_fields`.
  - Confiança: 🟢

- [ ] **T-07 — Validar integrações cruzadas com `ciclos`, `comunicacao`, `schedule` e `frontend`**
  - Origem no legado: `backend/apps/ciclos/serializers.py:3, 20`, `backend/apps/comunicacao/models.py:18, 29`, `backend/apps/comunicacao/services.py:68-93`, `backend/apps/schedule/models.py:44-51`, `frontend/src/api/client.ts:371-375`, `frontend/src/pages/ExecucaoCicloPage.tsx:42-60, 194-200`
  - Critério de pronto: `CicloSerializer` retorna lista `tarefas`; `ComentarioService.converter_em_tarefa` cria `Tarefa(status=PREVISTA)` atomicamente; `Agendamento.tarefa` vincula sem erro; frontend cria, altera e remove apontamentos via `/api/v1/tarefas/`.
  - Confiança: 🟢

- [ ] **T-08 — Implementar hardening multi-tenant e integridade de ciclo (`questions.md#pergunta-8.1, 8.3`)**
  - Origem no legado: `backend/apps/tarefas/views.py:10, 13-16`, `backend/apps/tarefas/models.py:39-50`, `backend/apps/tarefas/services.py:16-32`, `backend/apps/tarefas/serializers.py:15-18`
  - Critério de pronto: `TarefaViewSet` filtra `get_queryset()` por `ciclo__pedido__cliente_id == user.cliente_id` para clientes; bloqueia criação, edição e remoção de tarefas quando `Ciclo` pai estiver em `aceito` ou `cancelado`; torna `ciclo` imutável após criação (`PUT`/`PATCH`); aplica `select_for_update()` no ciclo em `recalcular_horas_ciclo`.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Teste do happy path de criação e soma automática em `Ciclo.horas_realizadas`**
  - Origem no legado: `backend/tests/test_workflow_e_ciclos.py:97-113`
  - Critério de pronto: Criar 2+ tarefas com `status="realizada"` (via API `POST /api/v1/tarefas/` como `EMPRESA_TECNICO` e via ORM/service) e validar que `ciclo.horas_realizadas` iguala exatamente a soma decimal das tarefas realizadas.
- [ ] **TT-02 — Teste de alteração de status (`realizada` ↔ `prevista` / `cancelada`)**
  - Critério de pronto: Via `PATCH /api/v1/tarefas/{id}/`, alterar tarefa de `realizada` para `cancelada` e de `prevista` para `realizada`, confirmando recálculo imediato de `ciclo.horas_realizadas`.
- [ ] **TT-03 — Teste de remoção de tarefa e retorno para `0.00`**
  - Critério de pronto: Remover via `DELETE /api/v1/tarefas/{id}/` todas as tarefas realizadas do ciclo e validar HTTP 204 e `ciclo.horas_realizadas == Decimal("0.00")`.
- [ ] **TT-04 — Teste de validações de entrada (`400 Bad Request`)**
  - Critério de pronto: Validar que `descricao` vazia/só espaços, `horas_estimadas < 0` e `horas_realizadas < 0` retornam HTTP 400 sem persistir registro.
- [ ] **TT-05 — Teste de controle de acesso RBAC (`403 Forbidden` / `401 Unauthorized`)**
  - Critério de pronto: Confirmar que usuário anônimo recebe HTTP 401 no `GET` e que `CLIENTE_GERENTE`/`CLIENTE_COLABORADOR` recebe HTTP 403 ao tentar `POST`, `PUT`, `PATCH` ou `DELETE`.
- [ ] **TT-06 — Teste de conversão de comentário em tarefa (`comunicacao`)**
  - Origem no legado: `backend/tests/test_comentarios_e_permissoes.py:346-386`
  - Critério de pronto: Converter comentário vinculado a ciclo gera `Tarefa` com `status=PREVISTA`, `comentario.tarefa_convertida` preenchido e mantém `ciclo.horas_realizadas` inalterado.
- [ ] **TT-07 — Teste de regressão de segurança e integridade (multi-tenant, ciclo aceito/cancelado e `ciclo` imutável)**
  - Critério de pronto: Registrar em teste automatizado o comportamento validado (`EC-TAR-01`, `EC-TAR-02`, `EC-TAR-03`). 🟢

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migration inicial e auditar consistência de `shm_ciclo.horas_realizadas`**
  - Origem no legado: `backend/apps/tarefas/migrations/0001_initial.py:1-39`
  - Critério de pronto: Tabela `shm_tarefa` criada após `ciclos.0001_initial` e query de reconciliação confirma que nenhum registro em `shm_ciclo` diverge de `COALESCE(SUM(shm_tarefa.horas_realizadas) FILTER (WHERE status = 'realizada'), 0.00)` (especialmente após exclusões ou updates em lote legados).

## Ordem Sugerida
1. Implementar **T-01** e **T-02** em conjunto (o `save()`/`delete()` de `Tarefa` depende de `TarefaService.recalcular_horas_ciclo` e vice-versa via import tardio).
2. Implementar **T-03** e **T-04** (`TarefaService` completo e `TarefaSerializer`).
3. Implementar **T-05** e **T-06** (`TarefaViewSet`, URLs e Admin).
4. Executar **TT-01** a **TT-06** e validar integrações em **T-07**.
5. Resolver as decisões humanas pendentes (**T-08**) e executar **TT-07** e **TM-01**.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢)
- **Isolamento multi-tenant (`questions.md#pergunta-8.1`, 2026-12-16):** `GET /api/v1/tarefas/` e `GET /api/v1/tarefas/{id}/` devem filtrar por `ciclo__pedido__cliente_id` quando o solicitante for usuário de cliente (`EC-TAR-01` / `DT-01`). 🟢
- **Bloqueio pós-aceite/cancelamento e imutabilidade de `ciclo` (`questions.md#pergunta-8.3`, 2026-12-16):** Criação, edição e remoção de `Tarefa` devem ser bloqueadas quando `Ciclo` pai estiver em `aceito` ou `cancelado`, e o campo `ciclo` deve ser imutável após a criação (`EC-TAR-02`, `EC-TAR-03`). 🟢
