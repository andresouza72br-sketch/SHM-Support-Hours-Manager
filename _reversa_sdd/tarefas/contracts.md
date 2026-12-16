# Módulo `tarefas` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/tarefas/` (`backend/config/urls.py:39`, `backend/apps/tarefas/urls.py:4-7`) 🟢
- **Autenticação:** Header `Authorization: Bearer <access_token>` (`JWTAuthentication` ou `SessionAuthentication` configurados globalmente em `backend/config/settings.py:185-192`) 🟢
- **Permissões (`backend/apps/tarefas/views.py:13-16`):**
  - Leitura (`list`, `retrieve`): `IsAuthenticated` *(sem filtro multi-tenant em `get_queryset()` no legado — ver `EC-TAR-01`)* 🟢
  - Escrita (`create`, `update`, `partial_update`, `destroy`): `IsEmpresaUser` (`role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")` ou `is_staff`, em `backend/apps/core/permissions.py:10-18`) 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` em `GET /api/v1/tarefas/` (`backend/config/settings.py:194-195`) 🟢
- **Ordenação padrão:** `criado_em` ascendente (`Meta.ordering = ["criado_em"]` em `backend/apps/tarefas/models.py:32`) 🟢
- **Filtros de query string:** Nenhum backend filter (`filter_backends`, `filterset_fields` ou `get_queryset()` customizado) está configurado em `TarefaViewSet` (`backend/apps/tarefas/views.py:9-12`) 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/tarefas/` e `GET /api/v1/tarefas/{id}/`
Retorna lista paginada ou detalhe de uma tarefa (`TarefaSerializer`). 🟢

- **Permissão:** `IsAuthenticated` (`views.py:16`) 🟢
- **Response `200 OK` — Lista Paginada (`GET /api/v1/tarefas/`):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 14,
        "operador_nome": "Operador Técnico",
        "status_display": "Realizada",
        "horas_estimadas": "2.00",
        "horas_realizadas": "2.50",
        "criado_em": "2026-12-15T15:10:00-03:00",
        "atualizado_em": "2026-12-15T15:10:00-03:00",
        "descricao": "Análise dos logs de erro e otimização de query",
        "status": "realizada",
        "ciclo": 21,
        "operador": 2
      }
    ]
  }
  ```
- **Response `200 OK` — Detalhe (`GET /api/v1/tarefas/{id}/`):** Objeto único no formato acima (`results[0]`). 🟢
- **Erros:** `401 Unauthorized` (sem credenciais), `404 Not Found` (em `{id}` inexistente). 🟢

---

### 2.2 `POST /api/v1/tarefas/`
Cria uma nova tarefa vinculada a um ciclo e recalcula atomicamente `ciclo.horas_realizadas` caso `status == "realizada"`. 🟢

- **Permissão:** `IsEmpresaUser` (`views.py:14-15`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "ciclo": 21,
    "descricao": "Execução de testes integrados de fechamento",
    "horas_estimadas": "2.00",
    "horas_realizadas": "2.50",
    "status": "realizada",
    "operador": 2
  }
  ```
  - Campos opcionais no serializer (`serializers.py:8-18`, `models.py:19-28`): `horas_estimadas` (default `"0.00"`), `horas_realizadas` (default `"0.00"`), `status` (default `"prevista"`), `operador` (`null` permitido). 🟢
  - Payload efetivamente enviado pelo frontend (`frontend/src/pages/ExecucaoCicloPage.tsx:194-200`): `{ "ciclo": ciclo.id, "descricao": string, "horas_realizadas": number, "status": "realizada", "operador": user?.id }`. 🟢
- **Response `201 Created`:** Objeto `TarefaSerializer` criado (mesmo formato do `GET /api/v1/tarefas/{id}/`). 🟢
- **Erros:**
  - `400 Bad Request`: `descricao` vazia/só espaços (`"A descrição da tarefa não pode ser vazia."`), `horas_estimadas < 0.00`, `horas_realizadas < 0.00`, `status` inválido ou `ciclo` ausente/inexistente. 🟢
  - `401 Unauthorized` / `403 Forbidden`: usuário sem login ou sem papel `IsEmpresaUser`. 🟢

---

### 2.3 `PUT /api/v1/tarefas/{id}/` e `PATCH /api/v1/tarefas/{id}/`
Atualiza integralmente (`PUT`) ou parcialmente (`PATCH`) os campos da tarefa e dispara `Tarefa.save()` → `TarefaService.recalcular_horas_ciclo(self.ciclo)`. 🟢

- **Permissão:** `IsEmpresaUser` (`views.py:14-15`) 🟢
- **Request `PATCH` (`application/json`, exemplo de mudança de status ou horas):**
  ```json
  {
    "status": "cancelada",
    "horas_realizadas": "0.00"
  }
  ```
- **Response `200 OK`:** Objeto `TarefaSerializer` atualizado. 🟢
- **Erros:** `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`. 🟢

---

### 2.4 `DELETE /api/v1/tarefas/{id}/`
Exclui a tarefa e recalcula `ciclo.horas_realizadas` dentro de `transaction.atomic()`. 🟢

- **Permissão:** `IsEmpresaUser` (`views.py:14-15`) 🟢
- **Response `204 No Content`:** Corpo vazio. 🟢
- **Erros:** `401 Unauthorized`, `403 Forbidden`, `404 Not Found`. 🟢

---

## 3. Contratos Internos (Model & Service Layer)

| Componente / Método | Assinatura e Contrato | Efeito Colateral |
|---------------------|-----------------------|------------------|
| `Tarefa.save(*args, **kwargs)` | Executa `super().save(*args, **kwargs)` e `TarefaService.recalcular_horas_ciclo(self.ciclo)` dentro de `transaction.atomic()` (`models.py:39-43`) | Atualiza `shm_ciclo.horas_realizadas` e `shm_ciclo.atualizado_em` 🟢 |
| `Tarefa.delete(*args, **kwargs)` | Captura `ciclo = self.ciclo`, executa `super().delete(*args, **kwargs)` e `TarefaService.recalcular_horas_ciclo(ciclo)` dentro de `transaction.atomic()` (`models.py:45-50`) | Recalcula `shm_ciclo.horas_realizadas`; define `NULL` em `Comentario.tarefa`, `Comentario.tarefa_convertida` e `Agendamento.tarefa` via `SET_NULL` 🟢 |
| `TarefaService.recalcular_horas_ciclo(ciclo)` | Agrega `SUM(horas_realizadas)` apenas onde `status == "realizada"`, com fallback `Decimal("0.00")`; retorna `Decimal` (`services.py:16-32`) | Executa `ciclo.save(update_fields=["horas_realizadas", "atualizado_em"])` e `logger.info` 🟢 |
| `TarefaService.criar_tarefa(...)` | `@transaction.atomic`; cria `Tarefa` e retorna instância (`services.py:35-59`) | Dispara `Tarefa.save()` + `logger.info` 🟢 |
| `TarefaService.atualizar_tarefa(tarefa, **campos)` | `@transaction.atomic`; aplica `setattr` para cada chave em `campos`, chama `tarefa.save()` e retorna `Tarefa` (`services.py:62-76`) | Dispara `Tarefa.save()` + `logger.info` 🟢 |
| `TarefaService.remover_tarefa(tarefa)` | `@transaction.atomic`; chama `tarefa.delete()` e retorna `None` (`services.py:79-91`) | Dispara `Tarefa.delete()` + `logger.info` 🟢 |

---

## 4. Contratos de Integração Cruzada
- **`ciclos` (`backend/apps/ciclos/serializers.py:3, 20`):** `CicloSerializer` inclui `tarefas = TarefaSerializer(many=True, read_only=True)`, expondo a lista ordenada de tarefas em todos os endpoints de ciclos (incluindo `GET /api/v1/ciclos/publico/<uuid:token>/`). 🟢
- **`comunicacao` (`backend/apps/comunicacao/models.py:18, 29`, `services.py:68-93`):**
  - `Comentario.tarefa` (`SET_NULL`, `related_name="comentarios"`) permite vincular comentários a uma tarefa específica. 🟢
  - `Comentario.tarefa_convertida` (`SET_NULL`, `related_name="comentarios_origem"`) registra a tarefa criada por `POST /api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/`, que chama `ComentarioService.converter_em_tarefa` criando `Tarefa` com `status=StatusTarefa.PREVISTA` e `horas_estimadas` (default `Decimal("1.00")`). 🟢
- **`schedule` (`backend/apps/schedule/models.py:44-51`, `services.py:443-444`):** `Agendamento.tarefa` (`SET_NULL`, `related_name="agendamentos"`) permite vincular reuniões/compromissos a uma tarefa técnica opcional. 🟢
- **Frontend (`frontend/src/api/client.ts:371-375`, `types/index.ts:251-261`, `ExecucaoCicloPage.tsx:42-60, 194-200`, `CicloCarousel.tsx:1295-1298`):**
  - `clientService.tarefas.create`, `update` (`PATCH`) e `delete` consomem diretamente `/tarefas/`, `/tarefas/${id}/` e invalidam queries de ciclos/pedidos após mutação em `ExecucaoCicloPage.tsx`. *(Nota: `clientService.tarefas` não implementa método `list` próprio porque o frontend lê `ciclo.tarefas` aninhado via `CicloSerializer`.)* 🟢
