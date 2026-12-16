# Módulo `comunicacao` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/comunicacao/comentarios/`)
Mapeados em `backend/config/urls.py:41` → `backend/apps/comunicacao/urls.py:4-7` via `DefaultRouter` (`basename="comentarios"`). 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/comunicacao/comentarios/` | Query params `ciclo?` (int), `tarefa?` (int), `include_replies?` (truthy), `page?` (`PAGE_SIZE=20`) | Lista paginada de `ComentarioSerializer` (ordenada por `criado_em`, com `respostas` aninhadas) | 200, 401 | `IsAuthenticated` + filtro multi-tenant (`views.py:24-49`) 🟢 |
| POST | `/api/v1/comunicacao/comentarios/` | JSON ou `multipart/form-data`: `{ ciclo?, tarefa?, parent?, texto }` + até 3 arquivos em `arquivos` ou `anexos` | `ComentarioSerializer` completo com `autor`, `anexos` e `respostas: []` | 201, 400, 401 | `IsAuthenticated` (`views.py:24, 56-66`) 🟢 |
| GET | `/api/v1/comunicacao/comentarios/{id}/` | `id: uuid` (path) | `ComentarioSerializer` | 200, 401, 404 | `IsAuthenticated` + filtro multi-tenant (`views.py:24-49`) 🟢 |
| PUT / PATCH | `/api/v1/comunicacao/comentarios/{id}/` | `{ texto, ciclo?, tarefa?, parent? }` | `ComentarioSerializer` atualizado | 200, 400, 401, 403, 404 | `IsAuthenticated` + `IsAuthorOrReadOnly` (`views.py:10-24`) 🟢 |
| DELETE | `/api/v1/comunicacao/comentarios/{id}/` | `id: uuid` (path) | Sem corpo (remove comentário, respostas em cascata e arquivos físicos/Drive) | 204, 401, 403, 404 | `IsAuthenticated` + `IsAuthorOrReadOnly` (`views.py:10-24`) 🟢 |
| POST / DELETE | `/api/v1/comunicacao/comentarios/{id}/remover_anexo/` | `anexo_id` (UUID no body JSON ou query param) | `{ detail, comentario_id, anexo_id }` | 200, 400, 401, 403, 404 | `IsAuthenticated` + `IsAuthorOrReadOnly` (`views.py:68-85`) 🟢 |
| POST | `/api/v1/comunicacao/comentarios/{id}/reagir/` | `{ tipo? }` (default `"like"`) | `{ acao, tipo, reacoes_count, user_reacted }` | 200, 401, 404 | `IsAuthenticated` (`views.py:87-102`) 🟢 |
| POST | `/api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/` | `{ descricao?, horas_estimadas? }` (default `comentario.texto` e `"1.00"`) | `{ detail, tarefa_id }` | 200, 400, 401, 403, 404, 500* | `IsEmpresaUser` (`views.py:104-116`) 🟢 |

> *Observação sobre `500*`: em `converter_em_tarefa`, valores não numéricos em `horas_estimadas` disparam `InvalidOperation` em `Decimal(str(horas_estimadas))` sem tratamento explícito (`services.py:78`, `EC-COM-04`). 🟢*

### Classes, Models, Signals, Serializers, Serviços, Views, Permissions e Admin

| Símbolo | Assinatura / Tipo | Retorno | Observação |
|---------|-------------------|---------|------------|
| `Comentario` | `TimeStampedModel` (`shm_comentario`) | Model (PK `UUID`) | `ordering = ["criado_em"]`; FKs `ciclo` (`CASCADE`), `tarefa` (`SET_NULL`), `autor` (`PROTECT`), `parent` (`self`, `CASCADE`, `related_name="respostas"`), `tarefa_convertida` (`SET_NULL`); `texto` `TextField(max_length=4000)` (`models.py:15-33`) 🟢 |
| `AnexoComentario` | `TimeStampedModel` (`shm_anexo_comentario`) | Model (PK `UUID`) | FK `comentario` (`CASCADE`, `related_name="anexos"`); `arquivo` `FileField(upload_to=caminho_anexo_comentario)`; `nome_original` (255); `tamanho` (`IntegerField`); `hash_sha256` (64) (`models.py:36-48`) 🟢 |
| `disparar_sincronizacao_anexo_comentario` | `@receiver(post_save, sender=AnexoComentario)` | `None` | Calcula `hash_sha256` se ausente (`QuerySet.update` para evitar recursão de signal) e chama `agendar_sincronizacao_arquivo` na pasta do cliente (`models.py:51-79`) 🟢 |
| `remover_arquivo_fisico_anexo_comentario` | `@receiver(post_delete, sender=AnexoComentario)` | `None` | Busca `RegistroSincronizacaoDrive`, chama `agendar_expurgo_arquivo_drive` e executa `instance.arquivo.delete(save=False)` (`models.py:82-99`) 🟢 |
| `ReacaoComentario` | `TimeStampedModel` (`shm_reacao_comentario`) | Model (PK `BigAutoField`) | FKs `comentario` (`CASCADE`, `related_name="reacoes"`) e `autor` (`CASCADE`); `tipo` `CharField(max_length=20, default="curtir")`; `unique_together = ("comentario", "autor", "tipo")` (`models.py:102-131`) 🟢 |
| `ComentarioService.criar_comentario` | `(serializer, autor, arquivos=None)` | `Comentario` | `@transaction.atomic`; valida `<= 3` arquivos e `validar_arquivo_anexo`; salva comentário; cria `AnexoComentario`; chama `NotificacaoService.notificar_novo_comentario` em `try/except` (`services.py:13-46`) 🟢 |
| `ComentarioService.toggle_reacao` | `(comentario, autor, tipo="like")` | `tuple[str, str, int, bool]` | `get_or_create` + delete se já existia; retorna `(acao, tipo, total_reacoes, user_reacted)` (`services.py:49-65`) 🟢 |
| `ComentarioService.converter_em_tarefa` | `(comentario, operador, descricao=None, horas_estimadas=None)` | `Tarefa` | Exige `comentario.ciclo`; default `Decimal("1.00")`; `transaction.atomic()` cria `Tarefa(status=StatusTarefa.PREVISTA)` e vincula `comentario.tarefa_convertida` (`services.py:68-93`) 🟢 |
| `AnexoComentarioSerializer` | `serializers.ModelSerializer` | `dict` | Expõe `id`, `nome_original`, `tamanho`, `url` (`FileField(source="arquivo")`), `criado_em` (`serializers.py:5-10`) 🟢 |
| `ReacaoComentarioSerializer` | `serializers.ModelSerializer` | `dict` | Expõe `id`, `tipo`, `autor`, `autor_nome`, `criado_em` (definido em `serializers.py:13-19`, sem uso ativo em endpoints) 🟢 |
| `BaseComentarioSerializer` | `serializers.ModelSerializer` | Base class | Expõe dados do autor (`autor_nome`, `autor_role`, `autor_username`, `autor_avatar_url`), `anexos` e `SerializerMethodField` O(1) `reacoes_count` e `user_reacted` (`serializers.py:22-46`) 🟢 |
| `RespostaComentarioSerializer` | `BaseComentarioSerializer` | `dict` | Serialização flat de respostas (1 nível, sem `respostas`) (`serializers.py:49-61`) 🟢 |
| `ComentarioSerializer` | `BaseComentarioSerializer` | `dict` | Inclui `respostas = RespostaComentarioSerializer(many=True, read_only=True)` (`serializers.py:64-76`) 🟢 |
| `IsAuthorOrReadOnly` | `permissions.BasePermission` | `bool` | `has_object_permission`: permite `SAFE_METHODS` e restringe escrita a `obj.autor_id == request.user.id` (`views.py:10-19`) 🟢 |
| `ComentarioViewSet` | `viewsets.ModelViewSet` | ViewSet | `select_related` + `prefetch_related` em `get_queryset`, filtros `?ciclo=`, `?tarefa=`, `parent__isnull=True`, multi-tenant e 3 actions (`views.py:22-116`) 🟢 |
| `ComentarioAdmin` / `AnexoComentarioAdmin` | `admin.ModelAdmin` | ModelAdmin | Registrados em `admin.py:8-21` com `AnexoComentarioInline` (`admin.py:4-6`); `ReacaoComentario` não registrado 🟢 |
| `ComunicacaoConfig` | `AppConfig` | Config | `default_auto_field = 'django.db.models.BigAutoField'`, `name = 'apps.comunicacao'` (`apps.py:3-5`) 🟢 |

## Fluxo Principal

```mermaid
flowchart TD
    A["Requisição /api/v1/comunicacao/comentarios/"] --> B{"Operação"}
    B -->|"GET list / retrieve (IsAuthenticated)"| C["get_queryset(): select_related + prefetch_related + ?ciclo= + ?tarefa= + parent__isnull=True + tenant"]
    B -->|"POST create (IsAuthenticated)"| D["perform_create(): extrai FILES('arquivos'|'anexos') -> ComentarioService.criar_comentario"]
    D --> E{"Possui arquivos?"}
    E -->|"Sim"| F["Valida len <= 3 e validar_arquivo_anexo (25 MB / extensões)"]
    E -->|"Não"| G["serializer.save(autor=user)"]
    F --> G
    G --> H["Cria AnexoComentario -> post_save calcula SHA-256 e agenda Drive"]
    H --> I["NotificacaoService.notificar_novo_comentario (suprime autor)"]
    B -->|"PUT/PATCH/DELETE (IsAuthorOrReadOnly)"| J["Valida obj.autor_id == user.id; DELETE dispara post_delete em AnexoComentario"]
    B -->|"POST/DELETE /{id}/remover_anexo/ (IsAuthorOrReadOnly)"| K["Exclui AnexoComentario -> post_delete apaga Drive e arquivo local"]
    B -->|"POST /{id}/reagir/ (IsAuthenticated)"| L["ComentarioService.toggle_reacao (get_or_create / delete idempotente)"]
    B -->|"POST /{id}/converter_em_tarefa/ (IsEmpresaUser)"| M["Valida ciclo -> atomic(): Tarefa PREVISTA + comentario.tarefa_convertida"]
```

1. **Listagem e Detalhe (`GET /api/v1/comunicacao/comentarios/` e `/{id}/`):** `get_queryset()` aplica `select_related("autor", "ciclo", "tarefa", "parent")` e `prefetch_related("anexos", "reacoes", "respostas__autor", "respostas__reacoes", "respostas__anexos")`, filtra opcionalmente por `ciclo_id` e `tarefa_id`, restringe `list` a `parent__isnull=True` (exceto se `?include_replies` for truthy), isola clientes por `ciclo__pedido__cliente_id=user.cliente_id` e ordena por `criado_em` (`views.py:26-49`). `BaseComentarioSerializer` consome `_prefetched_objects_cache` para calcular `reacoes_count` e `user_reacted` em O(1) (`serializers.py:33-46`). 🟢
2. **Criação com Anexos, Storage Híbrido e Notificação (`POST /api/v1/comunicacao/comentarios/`):** `perform_create` coleta arquivos de `request.FILES.getlist("arquivos")` ou fallback `"anexos"` e chama `ComentarioService.criar_comentario` (`views.py:56-66`). Dentro de `@transaction.atomic`, o serviço valida até 3 arquivos com `validar_arquivo_anexo` (<= 25 MB, extensões seguras), salva o `Comentario` com `autor`, cria os `AnexoComentario` (acionando `post_save` para calcular `hash_sha256` e agendar upload no Google Drive via `agendar_sincronizacao_arquivo`) e despacha `NotificacaoService.notificar_novo_comentario` (`services.py:13-46`, `models.py:51-79`). 🟢
3. **Edição e Exclusão (`PUT`/`PATCH`/`DELETE /{id}/`) e Remoção de Anexo (`/{id}/remover_anexo/`):** `IsAuthorOrReadOnly` autoriza mutações apenas quando `obj.autor_id == request.user.id` (`views.py:10-19`). Em `DELETE`, o Django dispara cascata para `respostas` (`parent` CASCADE) e `anexos` (`comentario` CASCADE), acionando `post_delete` (`remover_arquivo_fisico_anexo_comentario`) para expurgar cada arquivo no Drive e no disco local da VPS; `remover_anexo` executa o mesmo ciclo para um `anexo_id` específico (`views.py:68-85`, `models.py:82-99`). 🟢
4. **Reação Idempotente (`POST /{id}/reagir/`):** Recebe `tipo` (default `"like"`), chama `ComentarioService.toggle_reacao`, cria ou deleta `ReacaoComentario` único por `(comentario, autor, tipo)` e devolve `{acao, tipo, reacoes_count, user_reacted}` (`views.py:87-102`, `services.py:49-65`). 🟢
5. **Conversão em Tarefa (`POST /{id}/converter_em_tarefa/`):** Restrito a `IsEmpresaUser`; verifica `comentario.ciclo`, assume `horas_estimadas` (default `"1.00"`) e `descricao` (fallback `comentario.texto`), cria `Tarefa` com status `PREVISTA` e vincula `comentario.tarefa_convertida` dentro de `transaction.atomic()` (`views.py:104-116`, `services.py:68-93`). 🟢

## Fluxos Alternativos
- **Upload via chave alternativa `"anexos"` vs `"arquivos"`:** Se `request.FILES.getlist("arquivos")` estiver vazio, `perform_create` recorre a `request.FILES.getlist("anexos")`, mantendo compatibilidade entre clientes HTTP e testes (`views.py:59-61`, `test_comentarios_anexos_storage.py:129-156`). 🟢
- **Erro de validação de anexo (`400 Bad Request`):** Caso `len(arquivos) > 3` ou `validar_arquivo_anexo` lance `DjangoValidationError`, `perform_create` converte a exceção em `DRFValidationError({"detail": msg})` e a transação atômica reverte a criação do comentário (`services.py:18-23`, `views.py:64-66`). 🟢
- **Falha no despacho de notificação:** Qualquer exceção levantada por `NotificacaoService.notificar_novo_comentario` é capturada em `try/except Exception` e logada com `logger.warning(..., exc_info=True)`, sem impedir a criação do comentário (`services.py:37-45`). 🟢
- **Comentário sem `ciclo` em `converter_em_tarefa` ou `notificar_novo_comentario`:** A action `converter_em_tarefa` retorna HTTP 400 (`"Comentário deve estar vinculado a um ciclo."`) na view e `ValueError` no service (`views.py:107-108`, `services.py:70-71`). Já `notificar_novo_comentario` retorna silenciosamente (`None`) quando nem `comentario.ciclo` nem `comentario.tarefa.ciclo` existem (`notificacoes/services.py:125-127`). 🟢
- **Anexo ausente ou de outro comentário em `remover_anexo`:** Se `anexo_id` não for enviado, retorna HTTP 400; se o UUID não pertencer ao comentário alvo, retorna HTTP 404 (`views.py:71-78`). 🟢

## Dependências
- **`core`:** `TimeStampedModel` (`models.py:7`), `IsEmpresaUser` (`views.py:7`, `core/permissions.py:10-15`), `validar_arquivo_anexo` (`services.py:19`, `core/validators.py:34-62`), `caminho_anexo_comentario`, `agendar_sincronizacao_arquivo`, `agendar_expurgo_arquivo_drive`, `calcular_hash_sha256` (`models.py:8-13`, `core/storage/paths.py:37-85`), `RegistroSincronizacaoDrive` (`models.py:85`). 🟢
- **`ciclos`:** FK `ciclo` em `Comentario` (`models.py:17`) e relacionamento `ciclo__pedido__cliente_id` para isolamento multi-tenant, roteamento de storage (`caminho_anexo_comentario`) e contexto de notificações. 🟢
- **`tarefas`:** FKs `tarefa` e `tarefa_convertida` em `Comentario` (`models.py:18, 29`); `Tarefa` e `StatusTarefa.PREVISTA` criados em `ComentarioService.converter_em_tarefa` (`services.py:5, 83-89`). 🟢
- **`notificacoes`:** `NotificacaoService.notificar_novo_comentario` (`services.py:38-39`, `notificacoes/services.py:119-180`) com evento `COMENTARIO_CRIADO` e `NotificacaoConfigService`. 🟢
- **`accounts`:** `settings.AUTH_USER_MODEL` (FKs `autor` em `Comentario` e `ReacaoComentario`). 🟢
- **Consumidores externos do módulo:** `core/management/commands/sincronizar_storage_drive.py:7, 64-90`, `core/management/commands/seed_demo_data.py:22, 552-575`, `frontend/src/api/client.ts:376-392` (`clientService.comunicacao`), `frontend/src/components/ciclos/CicloCarousel.tsx:376-408, 903-1058, 1654` e `frontend/src/pages/ExecucaoCicloPage.tsx:33-40`. 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Auto-relacionamento `parent` com serializer flat (`RespostaComentarioSerializer`) limitando a UI e listagem a threads de 1 nível | `models.py:21-28`, `views.py:45-46`, `serializers.py:49-65` | 🟢 |
| Controle de mutação estrito ao autor via `IsAuthorOrReadOnly` e atribuição server-side do `autor` | `views.py:10-20, 56-68`, `serializers.py:61, 76` | 🟢 |
| Otimização de leitura de reações em memória (`_prefetched_objects_cache`) associada a `prefetch_related` para zerar N+1 | `views.py:28-36`, `serializers.py:33-46` | 🟢 |
| Storage híbrido desacoplado via Django signals (`post_save` / `post_delete`) em `AnexoComentario` garantindo limpeza física e na nuvem mesmo em cascata | `models.py:51-99`, `test_comentarios_anexos_storage.py:57-118` | 🟢 |
| Uso de `.update(hash_sha256=...)` no `post_save` em vez de `instance.save()` para evitar recursão infinita de signals | `models.py:61` | 🟢 |
| Isolamento de falha de notificação em `try/except` dentro da criação de comentário para priorizar entrega da mensagem | `services.py:37-45` | 🟢 |

## Estado Interno
- **Tabela `shm_comentario` (`models.py:15-33`, `migrations/0001_initial.py:21-36`, `migrations/0002_comentario_parent_reacaocomentario.py:14-25`):** 🟢
  - `id`: `UUIDField` PK (`default=uuid.uuid4, editable=False`)
  - `ciclo_id`: `ForeignKey("ciclos.Ciclo", on_delete=CASCADE, null=True, blank=True, related_name="comentarios")`
  - `tarefa_id`: `ForeignKey("tarefas.Tarefa", on_delete=SET_NULL, null=True, blank=True, related_name="comentarios")`
  - `autor_id`: `ForeignKey(AUTH_USER_MODEL, on_delete=PROTECT, related_name="comentarios")`
  - `texto`: `TextField(max_length=4000)`
  - `parent_id`: `ForeignKey("self", on_delete=CASCADE, null=True, blank=True, related_name="respostas")` *(adicionado na migration `0002`)*
  - `tarefa_convertida_id`: `ForeignKey("tarefas.Tarefa", on_delete=SET_NULL, null=True, blank=True, related_name="comentarios_origem")`
  - `criado_em`, `atualizado_em`: herdados de `TimeStampedModel`
  - **Ordenação padrão (`Meta.ordering`):** `["criado_em"]`. 🟢
- **Tabela `shm_anexo_comentario` (`models.py:36-48`, `migrations/0001_initial.py:38-51`, `migrations/0004_*.py:18-27`):** 🟢
  - `id`: `UUIDField` PK (`default=uuid.uuid4, editable=False`)
  - `comentario_id`: `ForeignKey(Comentario, on_delete=CASCADE, related_name="anexos")`
  - `arquivo`: `FileField(upload_to=caminho_anexo_comentario)` *(alterado de `"anexos/comentarios/%Y/%m/"` para `caminho_anexo_comentario` na migration `0004`)*
  - `nome_original`: `CharField(max_length=255)`
  - `tamanho`: `IntegerField(default=0)`
  - `hash_sha256`: `CharField(max_length=64, blank=True, default="")` *(adicionado na migration `0004`)*
  - `criado_em`, `atualizado_em`: herdados de `TimeStampedModel`
- **Tabela `shm_reacao_comentario` (`models.py:102-131`, `migrations/0002_*.py:27-52`, `migrations/0003_*.py:13-22`, `migrations/0004_*.py:14-17, 28-32`):** 🟢
  - `id`: `BigAutoField` PK
  - `comentario_id`: `ForeignKey(Comentario, on_delete=CASCADE, related_name="reacoes")`
  - `autor_id`: `ForeignKey(AUTH_USER_MODEL, on_delete=CASCADE, related_name="reacoes_comentarios")`
  - `tipo`: `CharField(max_length=20, default="curtir")` *(alterado de `"like"` para `"curtir"` na migration `0004`)*
  - `criado_em`, `atualizado_em`: herdados de `TimeStampedModel`
  - **Restrição:** `unique_together = ("comentario", "autor", "tipo")`. 🟢

## Observabilidade
- **Logging em `backend/apps/comunicacao/services.py`:** apenas `logger.warning("Falha ao despachar notificação para comentário %s", comentario.id, exc_info=True)` (`services.py:41-45`). Não há logs informativos para criação, edição, remoção de anexos, reações ou conversão em tarefa. 🟢
- **Silenciamento de exceções nos signals (`models.py:66-67, 78-79, 98-99`):** `disparar_sincronizacao_anexo_comentario` e `remover_arquivo_fisico_anexo_comentario` usam `except Exception: pass` ao resolver o cliente, calcular SHA-256, agendar sincronização no Drive ou apagar o arquivo físico local, omitindo registro em log (`EC-COM-06`). 🟢
