# Módulo `tarefas` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `tarefas` implementa o apontamento operacional de atividades e horas técnicas executadas dentro de um **Ciclo de Atendimento** no **SHM — Support Hours Manager** (`backend/apps/tarefas/`). 🟢  
Cada `Tarefa` (`shm_tarefa`) registra descrição do serviço, horas estimadas, horas realizadas, status (`prevista`, `realizada`, `cancelada`) e operador responsável, mantendo o campo `Ciclo.horas_realizadas` sincronizado automaticamente de forma atômica pela soma exclusiva das tarefas `realizadas`, além de receber tarefas convertidas de comentários (`apps.comunicacao`), servir de vínculo opcional para agendamentos (`apps.schedule`), compor a serialização aninhada em `CicloSerializer` (`apps.ciclos`) e alimentar as telas de execução do frontend (`ExecucaoCicloPage.tsx`, `CicloCarousel.tsx`). 🟢

## Responsabilidades
- Persistir a entidade `Tarefa` (`shm_tarefa`) herdando `TimeStampedModel` com FK `ciclo` (`CASCADE`, `related_name="tarefas"`), `operador` (`SET_NULL`, `null=True, blank=True`, `related_name="tarefas_executadas"`), `descricao`, `horas_estimadas`/`horas_realizadas` (`DecimalField(8,2)`, default `Decimal("0.00")`) e `status` (`StatusTarefa`: `prevista`, `realizada`, `cancelada`; default `prevista`), com ordenação padrão `["criado_em"]` (`backend/apps/tarefas/models.py:6-35`). 🟢
- Recalcular atomicamente `ciclo.horas_realizadas` por meio de `TarefaService.recalcular_horas_ciclo` sempre que uma `Tarefa` é salva (`Tarefa.save`, `models.py:39-43`) ou excluída (`Tarefa.delete`, `models.py:45-50`), agregando `Coalesce(Sum("horas_realizadas"), Decimal("0.00"))` exclusivamente das tarefas com `status="realizada"` e persistindo via `update_fields=["horas_realizadas", "atualizado_em"]` (`backend/apps/tarefas/services.py:16-32`). 🟢
- Prover métodos transacionais na camada de serviço (`criar_tarefa`, `atualizar_tarefa`, `remover_tarefa`) com registro em log estruturado (`backend/apps/tarefas/services.py:35-91`). 🟢
- Validar entradas da API no `TarefaSerializer`, garantindo `horas_estimadas >= Decimal("0.00")`, `horas_realizadas >= Decimal("0.00")` e `descricao` não vazia/somente espaços com normalização `.strip()`, além de expor os campos derivados `operador_nome` e `status_display` (`backend/apps/tarefas/serializers.py:5-23`). 🟢
- Expor API REST CRUD em `/api/v1/tarefas/` (`TarefaViewSet`) com leitura liberada para usuários autenticados (`IsAuthenticated`) e operações de escrita (`create`, `update`, `partial_update`, `destroy`) restritas a `IsEmpresaUser` (`backend/apps/tarefas/views.py:9-36`, `urls.py:1-7`, `backend/config/urls.py:39`). 🟢
- Integrar-se com os módulos `ciclos` (`CicloSerializer.tarefas` e insumo para trava de tolerância +30% e débito no aceite), `comunicacao` (`Comentario.tarefa`, `Comentario.tarefa_convertida` e `ComentarioService.converter_em_tarefa`), `schedule` (`Agendamento.tarefa`) e Django Admin (`TarefaAdmin` em `backend/apps/tarefas/admin.py:4-8`). 🟢

## Regras de Negócio
- **RN-TAR-01 — Taxonomia de estados da tarefa (`StatusTarefa`):** O campo `Tarefa.status` (`max_length=15`) assume exclusivamente um dos três valores definidos em `StatusTarefa`: `"prevista"` (`Prevista`, valor padrão), `"realizada"` (`Realizada`) ou `"cancelada"` (`Cancelada`) (`backend/apps/tarefas/models.py:6-9, 21`). 🟢
- **RN-TAR-02 — Recálculo automático e atômico de `Ciclo.horas_realizadas`:** Toda chamada a `Tarefa.save()` ou `Tarefa.delete()` abre `transaction.atomic()` e invoca `TarefaService.recalcular_horas_ciclo(ciclo)` (`models.py:39-50`). O método soma apenas `horas_realizadas` das tarefas do ciclo cujo `status == StatusTarefa.REALIZADA` (ignorando `prevista` e `cancelada`), aplica fallback `Decimal("0.00")` via `Coalesce` quando não há tarefas realizadas e salva `ciclo` com `update_fields=["horas_realizadas", "atualizado_em"]` (`services.py:16-32`, `_reversa_sdd/domain.md` RN-21). 🟢
- **RN-TAR-03 — Validação de descrição obrigatória e horas não negativas na API:** No `TarefaSerializer`, `horas_estimadas` e `horas_realizadas` exigem `min_value=Decimal("0.00")` (`default=Decimal("0.00")`), e `validate_descricao` rejeita strings vazias ou compostas apenas por espaços em branco (`ValidationError("A descrição da tarefa não pode ser vazia.")`), retornando `value.strip()` (`backend/apps/tarefas/serializers.py:8-13, 20-23`). 🟢
- **RN-TAR-04 — Segregação de permissões na API (`IsAuthenticated` vs `IsEmpresaUser`):** Em `TarefaViewSet.get_permissions()`, `list` e `retrieve` exigem `permissions.IsAuthenticated()`, enquanto `create`, `update`, `partial_update` e `destroy` exigem `IsEmpresaUser` (`role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")` ou `is_staff`) (`backend/apps/tarefas/views.py:13-16`, `backend/apps/core/permissions.py:10-18`). 🟢
- **RN-TAR-05 — Conversão atômica de comentário em tarefa prevista:** `ComentarioService.converter_em_tarefa` exige que o comentário possua `ciclo` vinculado e, dentro de `transaction.atomic()`, cria `Tarefa(ciclo=comentario.ciclo, descricao=descricao or comentario.texto, horas_estimadas=horas_estimadas or Decimal("1.00"), status=StatusTarefa.PREVISTA, operador=operador)` e preenche `comentario.tarefa_convertida` (`backend/apps/comunicacao/services.py:68-93`). Por nascer como `PREVISTA`, a criação não altera `ciclo.horas_realizadas`. 🟢
- **RN-TAR-06 — Exposição aninhada em `CicloSerializer` e impacto financeiro indireto no aceite:** `CicloSerializer` expõe `tarefas = TarefaSerializer(many=True, read_only=True)` (`backend/apps/ciclos/serializers.py:20`), tornando os apontamentos a fonte de `Ciclo.horas_realizadas`, valor utilizado na trava de tolerância de +30% (`CicloService.validar_tolerancia_horas`) e no débito real de saldo do contrato (`CicloService.aceitar_ciclo` → `SaldoService.consumir`) (`backend/apps/ciclos/services.py:214-325`). 🟢
- **RN-TAR-07 — Políticas referenciais (`CASCADE` vs `SET_NULL`):** A exclusão de um `Ciclo` remove em cascata todas as suas `Tarefa` (`on_delete=models.CASCADE`, `models.py:12-17`). A exclusão de um `User` preserva a tarefa definindo `operador = None` (`on_delete=models.SET_NULL`, `models.py:22-28`). A exclusão de uma `Tarefa` preserva comentários e agendamentos associados definindo `Comentario.tarefa`, `Comentario.tarefa_convertida` e `Agendamento.tarefa` como `None` (`backend/apps/comunicacao/models.py:18, 29`, `backend/apps/schedule/models.py:44-51`). 🟢
- **RN-TAR-08 — Isolamento multi-tenant na leitura (`DT-01`, Spec alvo):** `TarefaViewSet.get_queryset()` deve filtrar por `ciclo__pedido__cliente_id == request.user.cliente_id` quando o usuário for de cliente (no legado em `backend/apps/tarefas/views.py:10`, não havia filtro). *(Validado em `_reversa_sdd/questions.md#pergunta-8.1`, 2026-12-16.)* 🟢
- **RN-TAR-09 — Bloqueio pós-aceite/cancelamento e imutabilidade de `ciclo` (Spec alvo):** O CRUD de `Tarefa` (criação, edição e remoção) deve ser bloqueado quando o `Ciclo` pai estiver em `aceito` ou `cancelado`, e o campo `ciclo` na `Tarefa` deve ser imutável após a criação (`_reversa_sdd/questions.md#pergunta-8.3`, 2026-12-16). 🟢 *(Observação técnica do legado preservada: `recalcular_horas_ciclo` não usa `select_for_update()` e operações ORM em lote ignoram `save`/`delete`.)* 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Listar e detalhar tarefas via `GET /api/v1/tarefas/` e `GET /api/v1/tarefas/{id}/` com paginação (`PAGE_SIZE=20`) e campos derivados `operador_nome` e `status_display` (`views.py:9-16`, `serializers.py:5-18`). 🟢 | Must | Usuário autenticado recebe HTTP 200 com lista paginada ordenada por `criado_em` ou objeto detalhado da tarefa; não autenticado recebe HTTP 401. |
| RF-02 | Criar apontamento de tarefa via `POST /api/v1/tarefas/` restrito a `IsEmpresaUser` (`views.py:13-25`, `ExecucaoCicloPage.tsx:194-200`). 🟢 | Must | HTTP 201 com a tarefa persistida e `ciclo.horas_realizadas` recalculado quando `status == "realizada"`; HTTP 403 para usuários de cliente; HTTP 400 se `descricao` vazia ou horas `< 0`. |
| RF-03 | Atualizar tarefa e alternar status (`prevista`, `realizada`, `cancelada`) ou horas via `PUT/PATCH /api/v1/tarefas/{id}/` restrito a `IsEmpresaUser` (`views.py:13-16`, `models.py:39-43`). 🟢 | Must | HTTP 200 atualizando a tarefa e recalculando imediatamente `ciclo.horas_realizadas` (incluindo ou removendo as horas da tarefa conforme novo status). |
| RF-04 | Remover tarefa via `DELETE /api/v1/tarefas/{id}/` restrito a `IsEmpresaUser` (`views.py:13-16, 27-36`, `models.py:45-50`). 🟢 | Must | HTTP 204 removendo a tarefa e recalculando `ciclo.horas_realizadas` (voltando para `Decimal("0.00")` quando não restarem tarefas realizadas). |
| RF-05 | Recalcular automaticamente `Ciclo.horas_realizadas` em toda persistência/exclusão individual (`Tarefa.save`/`delete` → `TarefaService.recalcular_horas_ciclo`) (`models.py:39-50`, `services.py:16-32`). 🟢 | Must | `Ciclo.horas_realizadas` reflete exatamente `SUM(horas_realizadas)` das tarefas `status="realizada"` do ciclo após `create`, `save` ou `delete`. |
| RF-06 | Permitir conversão atômica de comentário em tarefa prevista (`ComentarioService.converter_em_tarefa` via `/api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/`) (`comunicacao/services.py:68-93`). 🟢 | Should | Cria `Tarefa` com `status="prevista"` e `horas_estimadas` informado (ou `1.00`), vincula `comentario.tarefa_convertida` e mantém `ciclo.horas_realizadas` inalterado. |
| RF-07 | Expor gestão administrativa de `Tarefa` no Django Admin (`TarefaAdmin`) com busca por `descricao` e `ciclo__pedido__protocolo` (`admin.py:4-8`). 🟢 | Could | Modelo `Tarefa` visível no Admin com `list_display`, `list_filter` (`status`, `operador`) e `search_fields`. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Autenticação obrigatória (`JWTAuthentication` / `SessionAuthentication`) para leitura e autorização restrita (`IsEmpresaUser`) para criação, edição e exclusão | `backend/config/settings.py:185-192`, `backend/apps/tarefas/views.py:13-16`, `backend/apps/core/permissions.py:10-18` | 🟢 |
| Integridade | Atomicidade transacional (`transaction.atomic()`) envolvendo escrita/deleção da tarefa e recálculo de `ciclo.horas_realizadas`, com precisão decimal fixa (`DecimalField(max_digits=8, decimal_places=2)`) | `backend/apps/tarefas/models.py:19-20, 39-50`, `backend/apps/tarefas/services.py:35, 62, 79` | 🟢 |
| Integridade | Proteção contra exclusão acidental de operador (`SET_NULL` em `operador`) e preservação de comentários/agendamentos ao excluir tarefa (`SET_NULL`) | `backend/apps/tarefas/models.py:22-28`, `backend/apps/comunicacao/models.py:18, 29`, `backend/apps/schedule/models.py:44-51` | 🟢 |
| Performance | Redução de consultas N+1 na listagem via `select_related("ciclo", "operador")`, agregação direta em SQL (`Coalesce(Sum("horas_realizadas"), Decimal("0.00"))`) e atualização parcial do ciclo com `update_fields=["horas_realizadas", "atualizado_em"]` | `backend/apps/tarefas/views.py:10`, `backend/apps/tarefas/services.py:21-26` | 🟢 |
| Observabilidade | Logging estruturado (`logger.info`) em recálculo, criação, atualização e remoção no `TarefaService`, e em `perform_create` e `perform_destroy` no `TarefaViewSet` | `backend/apps/tarefas/services.py:27-31, 50-58, 70-75, 87-91`, `backend/apps/tarefas/views.py:20-25, 31-36` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Apontamento de tarefa realizada recalcula horas do ciclo
Dado que existe um Ciclo em execução com horas_realizadas igual a "0.00"
Quando um usuário com perfil EMPRESA_TECNICO envia POST /api/v1/tarefas/ com status "realizada", horas_realizadas "2.50" e descrição válida
Então a API retorna HTTP 201 com os dados da tarefa criada
E o campo ciclo.horas_realizadas é atualizado atomicamente para "2.50".

# Cenário 2: Alteração de status para cancelada ou prevista remove horas da soma do ciclo
Dado que um Ciclo possui duas tarefas realizadas de "2.50"h e "1.50"h (total "4.00"h)
Quando um usuário da empresa envia PATCH /api/v1/tarefas/{id}/ alterando a tarefa de "1.50"h para status "cancelada"
Então a API retorna HTTP 200
E o campo ciclo.horas_realizadas é recalculado automaticamente para "2.50".

# Cenário 3: Remoção da última tarefa realizada zera horas_realizadas do ciclo
Dado que um Ciclo possui apenas uma tarefa realizada de "3.00"h
Quando um usuário da empresa envia DELETE /api/v1/tarefas/{id}/
Então a API retorna HTTP 204
E o campo ciclo.horas_realizadas é atualizado para "0.00" via Coalesce(Sum(...), Decimal("0.00")).

# Cenário 4: Validação de descrição vazia ou horas negativas
Dado que um usuário da empresa está autenticado
Quando envia POST /api/v1/tarefas/ com descricao "   " ou horas_realizadas "-1.00"
Então a API retorna HTTP 400 Bad Request com erro de validação
E nenhuma tarefa é persistida nem há recálculo no ciclo.

# Cenário 5: Bloqueio de escrita por usuário de cliente (RBAC)
Dado que existe um usuário autenticado com perfil CLIENTE_GERENTE ou CLIENTE_COLABORADOR
Quando tenta enviar POST, PATCH ou DELETE para /api/v1/tarefas/
Então a API retorna HTTP 403 Forbidden
E nenhuma alteração é realizada na tabela shm_tarefa.
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-05 — Recálculo automático de `Ciclo.horas_realizadas` | Must | Regra central do modelo de faturamento por horas reais; alimenta diretamente a trava +30% e `SaldoService.consumir` |
| RF-02, RF-03, RF-04 — CRUD de escrita de tarefas com `IsEmpresaUser` | Must | Único fluxo na API e na UI (`ExecucaoCicloPage.tsx`) para apontar, corrigir e estornar horas executadas |
| RF-01 — Listagem e detalhe de tarefas | Must | Necessário para inspeção direta e aninhamento no `CicloSerializer` |
| RF-06 — Conversão de comentário em tarefa prevista | Should | Integração complementar do fluxo colaborativo em `apps.comunicacao`, com criação manual como alternativa |
| RF-07 — Registro no Django Admin (`TarefaAdmin`) | Could | Ferramenta de suporte/backoffice operacional |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/tarefas/__init__.py` | Inicialização do pacote Django app | 🟢 |
| `backend/apps/tarefas/apps.py` | `TarefasConfig` (`name = 'apps.tarefas'`) | 🟢 |
| `backend/apps/tarefas/models.py` | `StatusTarefa`, `Tarefa`, `Tarefa.save`, `Tarefa.delete` | 🟢 |
| `backend/apps/tarefas/services.py` | `TarefaService` (`recalcular_horas_ciclo`, `criar_tarefa`, `atualizar_tarefa`, `remover_tarefa`) | 🟢 |
| `backend/apps/tarefas/serializers.py` | `TarefaSerializer` (`validate_descricao`) | 🟢 |
| `backend/apps/tarefas/views.py` | `TarefaViewSet` (`get_permissions`, `perform_create`, `perform_destroy`) | 🟢 |
| `backend/apps/tarefas/urls.py` | `DefaultRouter` registrando `TarefaViewSet` (`basename="tarefas"`) | 🟢 |
| `backend/apps/tarefas/admin.py` | `TarefaAdmin` | 🟢 |
| `backend/apps/tarefas/migrations/0001_initial.py` | Migration inicial criando tabela `shm_tarefa` | 🟢 |
