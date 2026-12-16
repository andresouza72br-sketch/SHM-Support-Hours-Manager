# Módulo `comunicacao` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/comunicacao/comentarios/` (`backend/config/urls.py:41`, `backend/apps/comunicacao/urls.py:4-7`) 🟢
- **Autenticação:** `Authorization: Bearer <access_token>` (`JWTAuthentication` ou `SessionAuthentication` em `backend/config/settings.py:185-192`) 🟢
- **Permissões (`backend/apps/comunicacao/views.py:10-24, 68, 87, 104`):**
  - `list`, `retrieve`, `create`: `IsAuthenticated` (leitura com isolamento multi-tenant para cliente com `cliente_id` preenchido). 🟢
  - `update`, `partial_update`, `destroy`, `remover_anexo`: `IsAuthenticated` + `IsAuthorOrReadOnly` (`obj.autor_id == request.user.id`). 🟢
  - `reagir`: `IsAuthenticated`. 🟢
  - `converter_em_tarefa`: `IsEmpresaUser` (`role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")` ou `is_staff`, em `backend/apps/core/permissions.py:10-15`). 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` (`settings.py:194-195`). 🟢
- **Ordenação padrão:** `criado_em` ascendente (`views.py:49`, `models.py:33`). 🟢
- **Formatos aceitos:** `application/json` (padrão) e `multipart/form-data` (em `POST` para envio de anexos nas chaves `arquivos` ou `anexos`). 🟢
- **Tratamento de erros:** `DjangoValidationError` em `ComentarioService.criar_comentario` é convertida em `DRFValidationError({"detail": msg})` (`HTTP 400`) em `views.py:64-66`; demais erros passam por `custom_exception_handler` (`core/exceptions.py:9-26`). 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/comunicacao/comentarios/` e `GET /api/v1/comunicacao/comentarios/{id}/`
Lista paginada (ou detalhe por UUID) de comentários e threads com respostas de 1 nível aninhadas (`ComentarioSerializer`). 🟢

- **Permissão:** `IsAuthenticated` + filtro multi-tenant (`views.py:24, 47-48`) 🟢
- **Query Params (`list`):**
  - `ciclo`: inteiro opcional (filtra `ciclo_id`). 🟢
  - `tarefa`: inteiro opcional (filtra `tarefa_id`). 🟢
  - `include_replies`: string truthy opcional; quando omitido na listagem, retorna apenas `parent__isnull=True` (`views.py:45-46`). 🟢
  - `page`: inteiro opcional (`PAGE_SIZE = 20`). 🟢
- **Response `200 OK` — Lista Paginada (`GET /api/v1/comunicacao/comentarios/?ciclo=12`):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": "5b14d8d0-1a2b-4c3d-9e4f-102030405060",
        "ciclo": 12,
        "tarefa": null,
        "parent": null,
        "autor": 5,
        "autor_nome": "Marcos Silva",
        "autor_role": "Técnico da Empresa",
        "autor_username": "tecnico.marcos",
        "autor_avatar_url": "https://cdn.exemplo/avatar.png",
        "texto": "Iniciando análise dos webhooks de pagamento.",
        "tarefa_convertida": null,
        "anexos": [
          {
            "id": "a1b2c3d4-0000-4000-8000-000000000001",
            "nome_original": "log_webhook.txt",
            "tamanho": 1024,
            "url": "http://localhost:8000/media/clientes/3/ciclos/12/2026/log_webhook.txt",
            "criado_em": "2026-12-16T00:10:00-03:00"
          }
        ],
        "respostas": [
          {
            "id": "6c25e9e1-2b3c-4d4e-af50-203040506070",
            "ciclo": 12,
            "tarefa": null,
            "parent": "5b14d8d0-1a2b-4c3d-9e4f-102030405060",
            "autor": 8,
            "autor_nome": "Marcelo Souza",
            "autor_role": "Gerente do Cliente",
            "autor_username": "gerente.mktdnb",
            "autor_avatar_url": "",
            "texto": "Obrigado, aguardo retorno!",
            "tarefa_convertida": null,
            "anexos": [],
            "reacoes_count": 1,
            "user_reacted": false,
            "criado_em": "2026-12-16T00:12:00-03:00",
            "atualizado_em": "2026-12-16T00:12:00-03:00"
          }
        ],
        "reacoes_count": 2,
        "user_reacted": true,
        "criado_em": "2026-12-16T00:10:00-03:00",
        "atualizado_em": "2026-12-16T00:10:00-03:00"
      }
    ]
  }
  ```
- **Response `200 OK` — Detalhe (`GET /api/v1/comunicacao/comentarios/{uuid}/`):** Objeto único no formato de `results[0]`. 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found` (UUID inexistente ou ciclo de outro cliente para usuário cliente). 🟢

---

### 2.2 `POST /api/v1/comunicacao/comentarios/`
Cria um novo comentário raiz ou resposta (`parent`), aceitando até 3 anexos em `multipart/form-data`. 🟢

- **Permissão:** `IsAuthenticated` (`views.py:24`) 🟢
- **Request (`application/json` ou `multipart/form-data`):**
  - Campos editáveis (`ComentarioSerializer`): `ciclo` (int | null, opcional), `tarefa` (int | null, opcional), `parent` (UUID | null, opcional), `texto` (string, obrigatório, `max_length=4000`). 🟢
  - Arquivos (`multipart/form-data`): até 3 arquivos no campo `arquivos` (ou fallback `anexos`), cada um com `<= 25 MB` e extensão em `EXTENSOES_PERMITIDAS` (`views.py:59-61`, `services.py:17-24`). 🟢
  - Campos `read_only` ignorados se enviados: `id`, `autor`, `tarefa_convertida`, `criado_em`, `atualizado_em` (`serializers.py:76`). 🟢
  ```json
  {
    "ciclo": 12,
    "parent": null,
    "texto": "Segue áudio explicando o comportamento esperado."
  }
  ```
- **Response `201 Created`:** Objeto `ComentarioSerializer` recém-criado (com `anexos` e `respostas: []`). 🟢
- **Erros:**
  - `400 Bad Request`: `texto` vazio/ausente, mais de 3 anexos (`{"detail": "Limite máximo de 3 arquivos por comentário/resposta excedido."}`), arquivo > 25 MB ou extensão proibida/não permitida (`{"detail": "..."}`). 🟢
  - `401 Unauthorized`. 🟢

---

### 2.3 `PUT / PATCH /api/v1/comunicacao/comentarios/{id}/` e `DELETE /api/v1/comunicacao/comentarios/{id}/`
Atualiza ou exclui um comentário existente (apenas pelo autor original). 🟢

- **Permissão:** `IsAuthenticated` + `IsAuthorOrReadOnly` (`obj.autor_id == request.user.id`, `views.py:10-24`) 🟢
- **Request (`PATCH`, `application/json`):**
  ```json
  {
    "texto": "Texto revisado pelo próprio autor."
  }
  ```
- **Response `200 OK` (`PUT`/`PATCH`):** Objeto `ComentarioSerializer` atualizado. *(Não processa upload de novos anexos em `PUT`/`PATCH`.)* 🟢
- **Response `204 No Content` (`DELETE`):** Sem corpo; exclui `Comentario`, cascateia `respostas` e `anexos` e dispara `post_delete` para remover arquivos locais e espelhos no Google Drive (`models.py:82-99`). 🟢
- **Erros:** `400 Bad Request`, `401 Unauthorized`, `403 Forbidden` (usuário diferente do `autor`), `404 Not Found`. 🟢

---

### 2.4 `POST | DELETE /api/v1/comunicacao/comentarios/{id}/remover_anexo/`
Remove um anexo específico de um comentário e expurga o arquivo físico local + cópia no Google Drive. 🟢

- **Permissão:** `IsAuthenticated` + `IsAuthorOrReadOnly` (`views.py:68`) 🟢
- **Request (`application/json` ou query param):**
  - `anexo_id` (UUID obrigatório em `request.data["anexo_id"]` ou `?anexo_id=`, `views.py:71`). 🟢
  ```json
  {
    "anexo_id": "a1b2c3d4-0000-4000-8000-000000000001"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "detail": "Anexo removido do comentário e excluído do storage com sucesso.",
    "comentario_id": "5b14d8d0-1a2b-4c3d-9e4f-102030405060",
    "anexo_id": "a1b2c3d4-0000-4000-8000-000000000001"
  }
  ```
- **Erros:**
  - `400 Bad Request`: `{"detail": "anexo_id é obrigatório."}` (`views.py:73`). 🟢
  - `401 Unauthorized`. 🟢
  - `403 Forbidden`: solicitante não é o autor do comentário. 🟢
  - `404 Not Found`: comentário inexistente ou `{"detail": "Anexo não encontrado neste comentário."}` (`views.py:78`). 🟢

---

### 2.5 `POST /api/v1/comunicacao/comentarios/{id}/reagir/`
Alterna (toggle idempotente) a reação do usuário autenticado sobre o comentário. 🟢

- **Permissão:** `IsAuthenticated` (`views.py:87`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "tipo": "like"
  }
  ```
  *(Campo `tipo` é opcional; default `"like"` em `views.py:91` e `services.py:49`.)* 🟢
- **Response `200 OK`:**
  ```json
  {
    "acao": "adicionada",
    "tipo": "like",
    "reacoes_count": 3,
    "user_reacted": true
  }
  ```
  *(Na segunda chamada idêntica: `"acao": "removida"`, `"user_reacted": false`.)* 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.6 `POST /api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/`
Converte um comentário vinculado a um ciclo em uma `Tarefa` técnica no status `PREVISTA`. 🟢

- **Permissão:** `IsEmpresaUser` (`EMPRESA_ADMIN`, `EMPRESA_TECNICO` ou `is_staff`, `views.py:104`, `core/permissions.py:10-15`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "descricao": "Ajustar endpoint de callback do webhook",
    "horas_estimadas": "2.50"
  }
  ```
  *(Ambos os campos são opcionais: `descricao` usa `comentario.texto` quando ausente/falsy; `horas_estimadas` usa `"1.00"` quando omitido.)* 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Comentário convertido em tarefa com sucesso.",
    "tarefa_id": 42
  }
  ```
- **Erros:**
  - `400 Bad Request`: `{"detail": "Comentário deve estar vinculado a um ciclo."}` (`views.py:107-108`). 🟢
  - `401 Unauthorized`. 🟢
  - `403 Forbidden`: usuários de cliente (`CLIENTE_GERENTE`, `CLIENTE_ANALISTA`). 🟢
  - `404 Not Found`. 🟢
  - `500 Internal Server Error`: `horas_estimadas` não numérico (`InvalidOperation` não tratada em `services.py:78`). 🟢

---

## 3. Contratos de Serviço Interno e Signals

### 3.1 `ComentarioService` (`backend/apps/comunicacao/services.py:10-93`)
- `criar_comentario(serializer, autor, arquivos=None) -> Comentario`: executa em `@transaction.atomic`; valida até 3 arquivos via `validar_arquivo_anexo`; persiste `Comentario` com `autor`; cria registros `AnexoComentario`; invoca `NotificacaoService.notificar_novo_comentario(comentario)` com captura `try/except` e `logger.warning`. 🟢
- `toggle_reacao(comentario, autor, tipo="like") -> tuple[str, str, int, bool]`: realiza `ReacaoComentario.objects.get_or_create(comentario, autor, tipo)`; se não criado, deleta a reação; retorna `(acao, tipo, total_reacoes, user_reacted)`. 🟢
- `converter_em_tarefa(comentario, operador, descricao=None, horas_estimadas=None) -> Tarefa`: lança `ValueError` se `not comentario.ciclo`; converte `horas_estimadas` para `Decimal` (default `Decimal("1.00")`); em `transaction.atomic()` cria `Tarefa(ciclo=comentario.ciclo, descricao=desc, horas_estimadas=horas, status=StatusTarefa.PREVISTA, operador=operador)` e atualiza `comentario.tarefa_convertida`. 🟢

### 3.2 Signals de `AnexoComentario` (`backend/apps/comunicacao/models.py:51-99`)
- `post_save` (`disparar_sincronizacao_anexo_comentario`): calcula `hash_sha256` se o arquivo existir localmente e `hash_sha256` estiver vazio (persistindo com `.update()`), resolve `cliente = instance.comentario.ciclo.pedido.cliente` quando disponível e agenda `agendar_sincronizacao_arquivo(origem_modelo="comunicacao.AnexoComentario", origem_id=str(instance.id), ...)`. 🟢
- `post_delete` (`remover_arquivo_fisico_anexo_comentario`): localiza `RegistroSincronizacaoDrive(origem_modelo="comunicacao.AnexoComentario", origem_id=str(instance.id))`; se houver `gdrive_file_id`, chama `agendar_expurgo_arquivo_drive(reg.gdrive_file_id)`; em seguida executa `instance.arquivo.delete(save=False)` para apagar o arquivo da VPS. 🟢

---

## 4. Contrato de Integração com Frontend (`frontend/src/api/client.ts:376-392`)
O namespace `clientService.comunicacao` consome os seguintes métodos: 🟢
- `list(cicloId: number)` → `GET /comunicacao/comentarios/?ciclo=${cicloId}` (normalizado com `normalizeArray<Comentario>`). 🟢
- `create(data: FormData | { ciclo: number; texto: string; parent?: string })` → `POST /comunicacao/comentarios/`. 🟢
- `update(id: string, data: { texto: string })` → `PATCH /comunicacao/comentarios/${id}/`. 🟢
- `delete(id: string)` → `DELETE /comunicacao/comentarios/${id}/`. 🟢
- `removerAnexo(comentarioId: string, anexoId: string)` → `POST /comunicacao/comentarios/${comentarioId}/remover_anexo/` (`{ anexo_id }`). 🟢
- `reagir(id: string, tipo: string = 'like')` → `POST /comunicacao/comentarios/${id}/reagir/` (`{ tipo }`). 🟢
- `converterEmTarefa(id: string, data: { descricao: string; horas_estimadas: number })` → `POST /comunicacao/comentarios/${id}/converter_em_tarefa/`. 🟢
