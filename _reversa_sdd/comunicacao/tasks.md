# Módulo `comunicacao` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências base disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `drf-spectacular >=0.28.0`). 🟢
- [ ] Módulos dependentes disponíveis: `core` (`TimeStampedModel`, `IsEmpresaUser`, `validar_arquivo_anexo`, `caminho_anexo_comentario`, `agendar_sincronizacao_arquivo`, `agendar_expurgo_arquivo_drive`, `calcular_hash_sha256`, `RegistroSincronizacaoDrive`, `custom_exception_handler`), `ciclos` (`Ciclo`), `tarefas` (`Tarefa`, `StatusTarefa`), `notificacoes` (`NotificacaoService.notificar_novo_comentario`) e `accounts` (`AUTH_USER_MODEL`). 🟢
- [ ] `DEFAULT_PERMISSION_CLASSES = IsAuthenticated`, `PAGE_SIZE = 20` e `custom_exception_handler` configurados em `backend/config/settings.py:185-196`. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar models `Comentario`, `AnexoComentario` e `ReacaoComentario` e migrations `0001`–`0004`**
  - Origem no legado: `backend/apps/comunicacao/models.py:1-48, 102-131`, `backend/apps/comunicacao/migrations/0001_initial.py` a `0004_*.py`
  - Critério de pronto: Tabelas `shm_comentario`, `shm_anexo_comentario` e `shm_reacao_comentario` criadas com PKs `UUID` (`Comentario`, `AnexoComentario`) e `BigAutoField` (`ReacaoComentario`), `TimeStampedModel`, `ordering = ["criado_em"]`, auto-relacionamento `parent` (`CASCADE`), `autor` (`PROTECT`), `upload_to=caminho_anexo_comentario`, `hash_sha256` (64 chars) e `unique_together = ("comentario", "autor", "tipo")`.
  - Confiança: 🟢

- [ ] **T-02 — Implementar signals `post_save` e `post_delete` em `AnexoComentario` para storage híbrido e SHA-256**
  - Origem no legado: `backend/apps/comunicacao/models.py:51-99`, `backend/apps/core/storage/paths.py:37-85`
  - Critério de pronto: `disparar_sincronizacao_anexo_comentario` calcula `hash_sha256` (quando ausente, via `.update()` sem re-disparar signal), resolve `cliente` via `ciclo.pedido.cliente` e chama `agendar_sincronizacao_arquivo`; `remover_arquivo_fisico_anexo_comentario` consulta `RegistroSincronizacaoDrive`, chama `agendar_expurgo_arquivo_drive` quando houver `gdrive_file_id` e apaga o arquivo físico local (`instance.arquivo.delete(save=False)`).
  - Confiança: 🟢

- [ ] **T-03 — Implementar `ComentarioService.criar_comentario` com validação de anexos e despacho resiliente de notificações**
  - Origem no legado: `backend/apps/comunicacao/services.py:10-46`, `backend/apps/core/validators.py:34-62`, `backend/apps/notificacoes/services.py:119-180`
  - Critério de pronto: Método `@transaction.atomic` valida máximo de 3 arquivos e chama `validar_arquivo_anexo` (<= 25 MB e extensões permitidas), salva comentário com `autor`, cria `AnexoComentario` para cada arquivo e chama `NotificacaoService.notificar_novo_comentario` capturando exceções com `logger.warning`.
  - Confiança: 🟢

- [ ] **T-04 — Implementar `ComentarioService.toggle_reacao` e `ComentarioService.converter_em_tarefa`**
  - Origem no legado: `backend/apps/comunicacao/services.py:49-93`
  - Critério de pronto: `toggle_reacao` realiza `get_or_create` / `delete` idempotente e retorna `(acao, tipo, total_reacoes, user_reacted)`; `converter_em_tarefa` exige `comentario.ciclo`, assume `Decimal("1.00")` como default de horas e `comentario.texto` como fallback de descrição, criando `Tarefa(status=StatusTarefa.PREVISTA)` e salvando `comentario.tarefa_convertida` dentro de `transaction.atomic()`.
  - Confiança: 🟢

- [ ] **T-05 — Implementar serializers de comentários, respostas flat e cálculo O(1) de reações**
  - Origem no legado: `backend/apps/comunicacao/serializers.py:1-76`
  - Critério de pronto: `AnexoComentarioSerializer`, `ReacaoComentarioSerializer`, `BaseComentarioSerializer`, `RespostaComentarioSerializer` (1 nível sem recursão) e `ComentarioSerializer` implementados com campos `read_only` (`id`, `autor`, `tarefa_convertida`, `criado_em`, `atualizado_em`) e uso de `_prefetched_objects_cache["reacoes"]` em `get_reacoes_count` e `get_user_reacted`.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `IsAuthorOrReadOnly` e `ComentarioViewSet` com filtros, multi-tenancy e 3 actions**
  - Origem no legado: `backend/apps/comunicacao/views.py:1-116`
  - Critério de pronto: `get_queryset()` aplica `select_related` e `prefetch_related` completos, filtros `?ciclo=`, `?tarefa=`, `parent__isnull=True` (salvo `?include_replies`) e isolamento `ciclo__pedido__cliente_id=user.cliente_id`; `perform_create` lê `arquivos` ou `anexos` e traduz `DjangoValidationError` em `DRFValidationError`; actions `remover_anexo` (`DELETE`/`POST`), `reagir` (`POST`) e `converter_em_tarefa` (`POST` + `IsEmpresaUser`) operacionais.
  - Confiança: 🟢

- [ ] **T-07 — Registrar rotas `/api/v1/comunicacao/comentarios/`, `ComunicacaoConfig` e Django Admin**
  - Origem no legado: `backend/apps/comunicacao/urls.py:1-7`, `backend/config/urls.py:41`, `backend/apps/comunicacao/apps.py:1-5`, `backend/apps/comunicacao/admin.py:1-21`
  - Critério de pronto: `DefaultRouter` expõe `/api/v1/comunicacao/comentarios/`, app `apps.comunicacao` ativo em `INSTALLED_APPS` e `Comentario` (com `AnexoComentarioInline`) e `AnexoComentario` registrados no Admin.
  - Confiança: 🟢

- [ ] **T-08 — Validar integrações cruzadas com `notificacoes`, `tarefas`, `core` (comandos) e `frontend`**
  - Origem no legado: `backend/apps/notificacoes/services.py:119-180`, `backend/apps/core/management/commands/sincronizar_storage_drive.py:64-90`, `backend/apps/core/management/commands/seed_demo_data.py:552-575`, `frontend/src/api/client.ts:376-392`, `frontend/src/components/ciclos/CicloCarousel.tsx`, `frontend/src/pages/ExecucaoCicloPage.tsx`
  - Critério de pronto: `notificar_novo_comentario` envia notificações para envolvidos suprimindo o autor; `sincronizar_storage_drive` varre `AnexoComentario`; frontend consome `list`, `create`, `update`, `delete`, `removerAnexo`, `reagir` e `converterEmTarefa` via `clientService.comunicacao`.
  - Confiança: 🟢

- [ ] **T-09 — Implementar hardening multi-tenant e moderação administrativa (`questions.md#pergunta-6, 9.1`)**
  - Origem no legado: `backend/apps/comunicacao/views.py:10-20, 47-66`
  - Critério de pronto: Retornar `qs.none()` quando usuário não-empresa possuir `cliente_id=None`; validar no `POST` que `ciclo`/`tarefa`/`parent` pertencem ao tenant do usuário e `comentario.ciclo == parent.ciclo`; permitir moderação por `EMPRESA_ADMIN` sobre comentários e anexos de terceiros via API REST.
  - Confiança: 🟢

- [ ] **T-10 — Implementar consistência funcional, árvore >= 2 e observabilidade (`questions.md#pergunta-9.2, 9.3, 9.4`)**
  - Origem no legado: `backend/apps/comunicacao/models.py:51-99, 120`, `backend/apps/comunicacao/services.py:49-93`, `backend/apps/comunicacao/serializers.py:5-10, 33-46`, `backend/apps/comunicacao/admin.py:1-21`
  - Critério de pronto: Unificar reação em curtida única (`tipo="like"` alinhado ao default do model), bloquear reconversão duplicada quando `tarefa_convertida` já existe, capturar `InvalidOperation` em `converter_em_tarefa` (HTTP 400), exibir comentários com profundidade >= 2 na árvore padrão e substituir `except Exception: pass` nos signals por logging estruturado.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Teste de criação de comentários e permissões multi-papel na leitura**
  - Origem no legado: `backend/tests/test_comentarios_e_permissoes.py:96-129`
  - Critério de pronto: `CLIENTE_GERENTE`, `CLIENTE_ANALISTA` e `EMPRESA_TECNICO` comentam no ciclo (`201`) e visualizam os comentários via `GET ?ciclo=`.
- [ ] **TT-02 — Teste de edição e exclusão estritas ao autor original (`IsAuthorOrReadOnly`)**
  - Origem no legado: `backend/tests/test_comentarios_e_permissoes.py:130-184`
  - Critério de pronto: Terceiros (inclusive da mesma empresa ou mesmo cliente) recebem `403` em `PATCH`/`DELETE`; autor original obtém `200`/`204`.
- [ ] **TT-03 — Teste de upload multipart (`arquivos` e `anexos`) e validação de limite/extensão/tamanho**
  - Origem no legado: `backend/tests/test_comentarios_anexos_storage.py:121-169`
  - Critério de pronto: Upload multipart com chaves `anexos` e `arquivos` retorna `201` com `anexos` serializados; enviar >3 arquivos, >25 MB ou extensão proibida retorna `400` sem persistir comentário.
- [ ] **TT-04 — Teste de limpeza física em disco e expurgo no Drive (remoção individual e em cascata)**
  - Origem no legado: `backend/tests/test_comentarios_anexos_storage.py:57-118`
  - Critério de pronto: `anexo.delete()`, `POST/DELETE /remover_anexo/` e `comentario.delete()` apagam os arquivos físicos locais e invocam `agendar_expurgo_arquivo_drive` quando houver `gdrive_file_id`.
- [ ] **TT-05 — Teste de notificação de comentário com supressão do autor**
  - Origem no legado: `backend/tests/test_comentarios_e_permissoes.py:185-227`
  - Critério de pronto: Comentário de usuário da empresa ou cliente notifica todos os envolvidos configurados e nunca cria `Notification` para o próprio autor.
- [ ] **TT-06 — Teste de conversão em tarefa (`converter_em_tarefa`) e RBAC**
  - Origem no legado: `backend/tests/test_comentarios_e_permissoes.py:345-387`
  - Critério de pronto: Cliente recebe `403`, comentário sem ciclo retorna `400` e técnico/admin converte com sucesso (`200`), criando `Tarefa(status=PREVISTA)` e preenchendo `tarefa_convertida`.
- [ ] **TT-07 — Teste de toggle idempotente de reação (`reagir`) e cálculo O(1) de `reacoes_count`/`user_reacted`**
  - Critério de pronto: Primeira chamada a `/reagir/` retorna `adicionada` (`user_reacted=True`) e segunda retorna `removida` (`user_reacted=False`), refletindo corretamente em `GET /comentarios/` sem N+1.
- [ ] **TT-08 — Testes de regressão das regras validadas (`EC-COM-01` a `EC-COM-10`)**
  - Critério de pronto: Validar comportamento de usuário não-empresa com `cliente_id=None` (`qs.none()`), bloqueio de `POST` cross-tenant ou `comentario.ciclo != parent.ciclo`, moderação por `EMPRESA_ADMIN`, `horas_estimadas="abc"` (HTTP 400) e reconversão duplicada em `converter_em_tarefa`, curtida única (`"like"`) e visibilidade de profundidade >= 2. 🟢

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migrations `0001`–`0004`, reconciliar anexos no Drive e auditar `ReacaoComentario.tipo`**
  - Origem no legado: `backend/apps/comunicacao/migrations/0001`–`0004`, `backend/apps/core/management/commands/sincronizar_storage_drive.py:64-90`
  - Critério de pronto: Migrations aplicadas; comando `sincronizar_storage_drive` executado para anexos legados sem `RegistroSincronizacaoDrive`; registros em `shm_reacao_comentario` auditados quanto ao valor de `tipo` (`"like"` vs `"curtir"`).
