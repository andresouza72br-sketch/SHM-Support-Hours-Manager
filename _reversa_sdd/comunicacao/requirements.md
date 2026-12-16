# Módulo `comunicacao` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `comunicacao` implementa o subsistema colaborativo de mensagens, threads de discussão, reações e anexos de arquivos em ciclos e tarefas do **SHM — Support Hours Manager** (`backend/apps/comunicacao/`). 🟢  
Ele permite que usuários da empresa e dos clientes troquem comentários estruturados em 1 nível de resposta (`parent`), anexem até 3 arquivos (incluindo notas de áudio MP3, imagens, documentos e compactados até 25 MB) com storage híbrido VPS + Google Drive e hash SHA-256, reajam de forma idempotente aos comentários e convertam feedbacks diretamente em tarefas previstas no ciclo (`StatusTarefa.PREVISTA`), integrando-se à central de notificações com supressão automática para o autor (`ADR-009`, `ADR-010`, `ADR-015`). 🟢

## Responsabilidades
- Persistir as entidades do subsistema em `backend/apps/comunicacao/models.py`: `Comentario` (`shm_comentario`, `TimeStampedModel`, PK `UUID`, ordenação `["criado_em"]`, vínculos opcionais `ciclo` CASCADE, `tarefa` SET_NULL, `parent` self CASCADE, `tarefa_convertida` SET_NULL e `autor` PROTECT), `AnexoComentario` (`shm_anexo_comentario`, `TimeStampedModel`, PK `UUID`, `upload_to=caminho_anexo_comentario`, `nome_original`, `tamanho`, `hash_sha256`) e `ReacaoComentario` (`shm_reacao_comentario`, `TimeStampedModel`, PK `BigAutoField`, unicidade `("comentario", "autor", "tipo")`) (`backend/apps/comunicacao/models.py:15-131`). 🟢
- Executar validação e criação transacional de comentários e anexos em `ComentarioService.criar_comentario` (`@transaction.atomic`, limite de 3 arquivos por comentário/resposta, `validar_arquivo_anexo` até 25 MB e despacho resiliente via `NotificacaoService.notificar_novo_comentario`) (`backend/apps/comunicacao/services.py:13-46`). 🟢
- Calcular hash criptográfico SHA-256 e orquestrar sincronização assíncrona/expurgo no storage híbrido (disco local da VPS + Google Drive corporativo) por meio dos Django signals `post_save` (`disparar_sincronizacao_anexo_comentario`) e `post_delete` (`remover_arquivo_fisico_anexo_comentario`) em `AnexoComentario` (`backend/apps/comunicacao/models.py:51-99`, `backend/apps/core/storage/paths.py:37-85`). 🟢
- Prover toggle idempotente de reações (`ComentarioService.toggle_reacao`) e cálculo O(1) em memória de contagem (`reacoes_count`) e estado do usuário (`user_reacted`) via `_prefetched_objects_cache` (`backend/apps/comunicacao/services.py:49-65`, `backend/apps/comunicacao/serializers.py:22-46`). 🟢
- Converter comentários vinculados a um ciclo em tarefas técnicas previstas (`ComentarioService.converter_em_tarefa`) de forma atômica, atualizando `comentario.tarefa_convertida` (`backend/apps/comunicacao/services.py:68-93`). 🟢
- Expor API REST em `/api/v1/comunicacao/comentarios/` (`ComentarioViewSet`) com CRUD condicionado a autoria (`IsAuthorOrReadOnly`), filtros `?ciclo=`, `?tarefa=` e `?include_replies=`, isolamento multi-tenant na leitura e 3 `@action` (`remover_anexo`, `reagir`, `converter_em_tarefa`) (`backend/apps/comunicacao/views.py:10-116`, `urls.py:1-7`, `backend/config/urls.py:41`). 🟢
- Integrar-se com `notificacoes` (`NotificacaoService.notificar_novo_comentario`), `tarefas` (`Tarefa`, `StatusTarefa`), `core` (`TimeStampedModel`, `IsEmpresaUser`, `validar_arquivo_anexo`, storage híbrido e comandos `sincronizar_storage_drive` / `seed_demo_data`) e `frontend` (`clientService.comunicacao`, `CicloCarousel.tsx`, `ExecucaoCicloPage.tsx`). 🟢

## Regras de Negócio
- **RN-COM-01 — Estrutura de threads em 1 nível e ordenação cronológica:** `Comentario.parent` referencia `"self"` (`related_name="respostas"`, `on_delete=CASCADE`), ordenados por `["criado_em"]` (`models.py:21-33`). Na listagem `GET /api/v1/comunicacao/comentarios/`, `ComentarioViewSet.get_queryset()` filtra `parent__isnull=True` por padrão (retornando comentários raiz com `respostas` aninhadas via `RespostaComentarioSerializer`, que é flat sem recursão), a menos que o query param `?include_replies` esteja presente e truthy (`views.py:43-46`, `serializers.py:49-76`). 🟢
- **RN-COM-02 — Autoria imutável e controle `IsAuthorOrReadOnly`:** Qualquer usuário autenticado pode listar, recuperar detalhes e criar comentários (`IsAuthenticated`). A edição (`PUT`/`PATCH`), exclusão (`DELETE`) e remoção individual de anexos (`remover_anexo`) exigem `IsAuthorOrReadOnly`, que libera `SAFE_METHODS` e exige `obj.autor_id == request.user.id` para mutações; o campo `autor` é `read_only` nos serializers e atribuído via `serializer.save(autor=autor)` (`views.py:10-20, 24, 56-68`, `serializers.py:61, 76`, `services.py:25`). 🟢
- **RN-COM-03 — Upload multipart de até 3 anexos com validação de segurança (25 MB):** Em `POST /api/v1/comunicacao/comentarios/`, `perform_create` aceita múltiplos arquivos sob a chave `"arquivos"` ou fallback `"anexos"` (`views.py:59-61`). `ComentarioService.criar_comentario` impõe limite máximo de 3 arquivos por comentário/resposta e executa `validar_arquivo_anexo` em cada arquivo (máximo `25 MB` = `26.214.400` bytes; bloqueio estrito de `EXTENSOES_PROIBIDAS` como `exe`, `sh`, `js`, `apk`; restrição a `EXTENSOES_PERMITIDAS` incluindo documentos, imagens, áudios `mp3`/`wav`/`ogg`/`m4a` e compactados), convertendo `DjangoValidationError` em HTTP 400 (`services.py:17-24`, `views.py:64-66`, `core/validators.py:5-62`). 🟢
- **RN-COM-04 — Storage híbrido VPS/Google Drive, hash SHA-256 e expurgo em cascata (`ADR-015`):** Cada `AnexoComentario` é salvo em `clientes/{cliente_id}/ciclos/{ciclo_id}/{ano}/{nome_limpo}` (ou `clientes/geral/ciclos/geral/{ano}/{nome_limpo}` se sem ciclo) via `caminho_anexo_comentario` (`core/storage/paths.py:37-55`). No `post_save`, `disparar_sincronizacao_anexo_comentario` calcula `hash_sha256` se ausente e chama `agendar_sincronizacao_arquivo("comunicacao.AnexoComentario", ...)`; no `post_delete`, `remover_arquivo_fisico_anexo_comentario` busca `RegistroSincronizacaoDrive`, agenda expurgo no Drive (`agendar_expurgo_arquivo_drive`) e apaga o arquivo físico local (`instance.arquivo.delete(save=False)`), garantindo limpeza tanto na remoção individual quanto na exclusão em cascata do `Comentario` (`models.py:51-99`). 🟢
- **RN-COM-05 — Notificação resiliente com supressão do autor (`ADR-009`, `ADR-010`):** Após persistir o comentário e seus anexos dentro de `@transaction.atomic`, `ComentarioService.criar_comentario` invoca `NotificacaoService.notificar_novo_comentario(comentario)` (`services.py:37-45`). Quando `ciclo` (direto ou via `tarefa.ciclo`) e `ciclo.pedido` existem, o serviço consulta `NotificacaoConfigService.resolver_destinatarios_evento("COMENTARIO_CRIADO", ...)` (com fallback para todos os envolvidos da empresa e cliente), suprime o próprio autor das notificações in-app, gera resumo de até 120 caracteres com URL `/pedidos/{pedido.id}?ciclo={ciclo.id}` e envia in-app/e-mail conforme configuração; falhas nesse despacho são capturadas em `try/except` com `logger.warning`, preservando o comentário criado (`services.py:37-45`, `notificacoes/services.py:119-180`). 🟢
- **RN-COM-06 — Reações idempotentes por `(comentario, autor, tipo)` e leitura O(1):** `ComentarioService.toggle_reacao` usa `ReacaoComentario.objects.get_or_create(comentario=comentario, autor=autor, tipo=tipo)` — criando quando inexistente (`acao="adicionada"`, `user_reacted=True`) e removendo quando já existente (`acao="removida"`, `user_reacted=False`) (`services.py:49-65`, `models.py:126`). Na serialização, `BaseComentarioSerializer` usa `_prefetched_objects_cache["reacoes"]` para computar `reacoes_count` e `user_reacted` sem queries N+1 (`serializers.py:33-46`). 🟢
- **RN-COM-07 — Conversão atômica de comentário em tarefa prevista (`IsEmpresaUser`):** A action `POST /api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/` é restrita a `IsEmpresaUser` (`EMPRESA_ADMIN`, `EMPRESA_TECNICO` ou `is_staff`) e exige `comentario.ciclo` preenchido (`HTTP 400` caso contrário) (`views.py:104-108`, `core/permissions.py:10-15`). `ComentarioService.converter_em_tarefa` utiliza `descricao or comentario.texto`, assume `horas_estimadas = Decimal("1.00")` quando `None`, e dentro de `transaction.atomic()` cria `Tarefa(..., status=StatusTarefa.PREVISTA, operador=operador)` e grava `comentario.tarefa_convertida = tarefa` (`services.py:68-93`). 🟢
- **RN-COM-08 — Isolamento multi-tenant na leitura de clientes vinculados:** Em `ComentarioViewSet.get_queryset()`, quando `not user.is_empresa and user.cliente_id`, a consulta restringe os comentários a `ciclo__pedido__cliente_id=user.cliente_id`, impedindo que clientes vejam threads de ciclos pertencentes a outros clientes (`views.py:47-48`). 🟢
- **RN-COM-09 — Segurança multi-tenant e moderação administrativa (`EC-COM-01`, `EC-COM-02`, `EC-COM-07`, Spec alvo):** (1) Usuários não-empresa sem vínculo (`cliente_id=None`) recebem `qs.none()` na listagem; (2) no `POST /comentarios/`, validar ownership do `ciclo`/`tarefa` (impedindo IDOR entre clientes) e correspondência `comentario.ciclo == parent.ciclo`; (3) conceder a `EMPRESA_ADMIN` permissão de moderação para editar/excluir comentários e remover anexos de terceiros via API REST. *(Validado em `_reversa_sdd/questions.md#pergunta-6, 9.1`, 2026-12-16.)* 🟢
- **RN-COM-10 — Consistência funcional, árvore completa e hardening (`EC-COM-03`, `EC-COM-04`, `EC-COM-05`, `EC-COM-06`, Spec alvo):** (1) Adotar curtida única por usuário/comentário com tipo canônico `"like"` (alinhando o default do model `ReacaoComentario.tipo`); (2) bloquear reconversão duplicada em `converter_em_tarefa` quando `tarefa_convertida` já existe e tratar `InvalidOperation` em `horas_estimadas` (HTTP 400); (3) exibir comentários com profundidade >= 2 na árvore padrão. *(Validado em `_reversa_sdd/questions.md#pergunta-9.2, 9.3, 9.4`, 2026-12-16; substituição de `except Exception: pass` nos signals por logging estruturado mantida como melhoria técnica 🟡.)* 🟢 / 🟡

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Listar e detalhar comentários via `GET /api/v1/comunicacao/comentarios/` e `GET /{id}/` com filtros `?ciclo=`, `?tarefa=` e `?include_replies=`, paginação (`PAGE_SIZE=20`) e threads de 1 nível (`respostas`) (`views.py:26-49`, `serializers.py:49-76`). 🟢 | Must | Usuário autenticado lista comentários raiz ordenados por `criado_em` com `anexos`, `respostas`, `reacoes_count` e `user_reacted` sem N+1; `?include_replies=1` inclui respostas na raiz; cliente vê apenas comentários de `ciclo__pedido__cliente_id == user.cliente_id`. |
| RF-02 | Criar comentários e respostas (`parent`) via `POST /api/v1/comunicacao/comentarios/` com até 3 anexos multipart (`arquivos` ou `anexos`) validados até 25 MB (`views.py:56-66`, `services.py:15-46`). 🟢 | Must | HTTP 201 persistindo `Comentario` com `autor=request.user`, criando `AnexoComentario` válidos, calculando SHA-256, agendando Drive e disparando notificação `COMENTARIO_CRIADO`; HTTP 400 se >3 arquivos, >25 MB ou extensão proibida/não permitida; HTTP 401 se anônimo. |
| RF-03 | Editar (`PUT`/`PATCH`) e excluir (`DELETE`) comentários via `/api/v1/comunicacao/comentarios/{id}/` com restrição estrita ao autor original (`views.py:10-24`, `models.py:82-99`). 🟢 | Must | Autor obtém HTTP 200 na edição e HTTP 204 na exclusão (disparando cascata em `respostas` e `AnexoComentario` com remoção local e no Drive); qualquer outro usuário recebe HTTP 403 Forbidden. |
| RF-04 | Remover anexo específico de um comentário via `POST`/`DELETE /api/v1/comunicacao/comentarios/{id}/remover_anexo/` (`views.py:68-85`, `models.py:82-99`). 🟢 | Must | Autor enviando `anexo_id` (body ou query param) recebe HTTP 200 e o registro + arquivo local/Drive são removidos; HTTP 400 se `anexo_id` ausente; HTTP 404 se não pertence ao comentário; HTTP 403 para não-autor. |
| RF-05 | Alternar reação (like) em um comentário de forma idempotente via `POST /api/v1/comunicacao/comentarios/{id}/reagir/` (`views.py:87-102`, `services.py:49-65`). 🟢 | Must | Usuário autenticado alterna entre `"adicionada"` (`user_reacted=true`) e `"removida"` (`user_reacted=false`), retornando `{acao, tipo, reacoes_count, user_reacted}` com unicidade por `(comentario, autor, tipo)`. |
| RF-06 | Converter comentário vinculado a ciclo em tarefa técnica `PREVISTA` via `POST /api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/` (`views.py:104-116`, `services.py:68-93`). 🟢 | Must | Usuário `IsEmpresaUser` converte comentário com ciclo criando `Tarefa(status=PREVISTA)` e preenchendo `tarefa_convertida` (`HTTP 200`); comentário sem ciclo retorna `HTTP 400`; cliente recebe `HTTP 403`. |
| RF-07 | Notificar usuários envolvidos no pedido/ciclo sobre novos comentários com supressão do autor (`services.py:37-45`, `notificacoes/services.py:119-180`). 🟢 | Must | Novo comentário gera `Notification` in-app (exceto para o autor) e e-mail conforme `NotificacaoConfigService("COMENTARIO_CRIADO")`; falha no despacho apenas loga warning e não desfaz o comentário. |
| RF-08 | Expor gestão de `Comentario` (com `AnexoComentarioInline`) e `AnexoComentario` no Django Admin (`backend/apps/comunicacao/admin.py:4-21`). 🟢 | Should | Admin exibe colunas configuradas, filtro por `autor`/`criado_em` e busca por `texto`/`autor__username`. |
| RF-09 | Fechar brecha de tenant para usuário não-empresa com `cliente_id=None`, validar ownership de `ciclo`/`parent` no `POST` (`comentario.ciclo == parent.ciclo`) e habilitar moderação para `EMPRESA_ADMIN` (`views.py:10-20, 47-66`, `questions.md#pergunta-6, 9.1`). 🟢 | Must | Usuário sem vínculo recebe queryset vazio; `POST` para ciclo/parent de outro cliente retorna 403/400; `EMPRESA_ADMIN` pode moderar comentários/anexos de terceiros. |
| RF-10 | Padronizar reação para curtida única (`"like"`), impedir reconversão duplicada em tarefa, tratar `InvalidOperation` e exibir profundidade >= 2 na árvore padrão (`questions.md#pergunta-9.2, 9.3, 9.4`). 🟢 | Should | Unicidade/toggle de curtida única com tipo `"like"`, HTTP 400 em reconversão ou `horas_estimadas` inválido, e respostas aninhadas >= 2 visíveis na listagem padrão. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Autenticação obrigatória (`JWTAuthentication`/`SessionAuthentication`), restrição `IsAuthorOrReadOnly` para mutações de comentários/anexos, `IsEmpresaUser` para `converter_em_tarefa`, validação de extensões proibidas (`EXTENSOES_PROIBIDAS`) e sanitização de nome de arquivo (`sanitizar_nome_arquivo`) | `backend/config/settings.py:185-192`, `backend/apps/comunicacao/views.py:10-24, 68, 87, 104`, `backend/apps/core/validators.py:21-56`, `backend/apps/core/storage/paths.py:7-16` | 🟢 |
| Integridade e Atomicidade | Transações atômicas via `@transaction.atomic` na criação de comentário + anexos e `with transaction.atomic()` na conversão em tarefa; `unique_together = ("comentario", "autor", "tipo")` em `ReacaoComentario`; `on_delete=PROTECT` em `Comentario.autor`; PK `UUID` em `Comentario` e `AnexoComentario` | `backend/apps/comunicacao/services.py:14, 82`, `backend/apps/comunicacao/models.py:16, 19, 37, 126` | 🟢 |
| Performance | Eliminação de queries N+1 com `select_related("autor", "ciclo", "tarefa", "parent")` e `prefetch_related("anexos", "reacoes", "respostas__autor", "respostas__reacoes", "respostas__anexos")`, além de leitura O(1) via `_prefetched_objects_cache` em `BaseComentarioSerializer` | `backend/apps/comunicacao/views.py:28-36`, `backend/apps/comunicacao/serializers.py:33-46` | 🟢 |
| Resiliência | Isolamento de falhas no despacho de notificações (`try/except` com `logger.warning` e `exc_info=True`), preservando a persistência do comentário e anexos mesmo se o envio in-app/e-mail falhar | `backend/apps/comunicacao/services.py:37-45` | 🟢 |
| Storage Híbrido e Integridade de Arquivo | Limite de `25 MB` por arquivo, limite de `3` anexos por comentário, cálculo de `hash_sha256` em `post_save`, sincronização assíncrona com Google Drive (`RegistroSincronizacaoDrive`) e expurgo coordenado em disco/nuvem no `post_delete` | `backend/apps/comunicacao/services.py:17-24`, `backend/apps/comunicacao/models.py:42, 51-99`, `backend/apps/core/validators.py:5-62` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Criação de comentário com múltiplos anexos válidos e cálculo de SHA-256
Dado que um usuário autenticado (empresa ou cliente) envia POST /api/v1/comunicacao/comentarios/ em multipart
Quando informa ciclo, texto e até 3 arquivos válidos (<= 25 MB, extensões permitidas ex: .mp3 e .pdf) sob a chave "arquivos" ou "anexos"
Então a API retorna HTTP 201 com os anexos serializados em "anexos"
E os arquivos são salvos em clientes/{cliente_id}/ciclos/{ciclo_id}/{ano}/ com hash_sha256 calculado e sincronização Drive agendada.

# Cenário 2: Bloqueio de anexos acima do limite de quantidade, tamanho ou extensão proibida
Dado que um usuário autenticado envia POST /api/v1/comunicacao/comentarios/
Quando envia 4 arquivos, ou um arquivo > 25 MB, ou um arquivo de extensão proibida (.exe, .sh, .js)
Então a API retorna HTTP 400 Bad Request com mensagem descritiva em "detail"
E nenhum registro Comentario ou AnexoComentario é persistido devido à transação atômica.

# Cenário 3: Listagem com threads em 1 nível e isolamento multi-tenant
Dado que existem comentários raiz e respostas no ciclo de um Cliente A e comentários no ciclo de um Cliente B
Quando um usuário CLIENTE_ANALISTA do Cliente A consulta GET /api/v1/comunicacao/comentarios/?ciclo=<ciclo_A>
Então a API retorna apenas os comentários raiz do Cliente A ordenados por criado_em, com respostas aninhadas em "respostas"
E não expõe comentários pertencentes ao Cliente B.

# Cenário 4: Edição, exclusão e remoção de anexo restritas ao autor original
Dado que o usuário A criou um comentário com um AnexoComentario
Quando o usuário B (mesmo da mesma empresa ou cliente) envia PATCH, DELETE ou POST /remover_anexo/ para esse comentário
Então a API retorna HTTP 403 Forbidden
E quando o próprio usuário A envia DELETE ou /remover_anexo/, o registro é removido e o arquivo físico local e espelho no Drive são expurgados.

# Cenário 5: Toggle idempotente de reação em comentário
Dado que um usuário autenticado ainda não reagiu a um comentário
Quando envia POST /api/v1/comunicacao/comentarios/{id}/reagir/ (default tipo="like") e depois repete a mesma chamada
Então a primeira chamada retorna HTTP 200 com acao="adicionada", user_reacted=true e reacoes_count incrementado
E a segunda chamada retorna HTTP 200 com acao="removida", user_reacted=false e reacoes_count decrementado.

# Cenário 6: Conversão atômica de comentário em tarefa prevista e controle RBAC
Dado que existe um comentário vinculado a um ciclo
Quando um usuário EMPRESA_TECNICO envia POST /api/v1/comunicacao/comentarios/{id}/converter_em_tarefa/
Então a API retorna HTTP 200 criando Tarefa com status PREVISTA e vinculando comentario.tarefa_convertida
E se o comentário não tiver ciclo retorna HTTP 400, enquanto um usuário cliente recebe HTTP 403 Forbidden.

# Cenário 7: Notificação de novo comentário com supressão do autor
Dado que um comentário é criado em um ciclo cujo pedido possui usuários de empresa e cliente
Quando ComentarioService.criar_comentario conclui a persistência
Então NotificacaoService.notificar_novo_comentario gera notificações in-app para os envolvidos configurados, suprimindo o próprio autor.
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01, RF-02, RF-03 — CRUD de comentários, threads e anexos multipart | Must | Fluxo central de comunicação entre cliente e empresa exibido em `CicloCarousel.tsx` e `ExecucaoCicloPage.tsx` |
| RF-04 — Remoção individual e em cascata de anexos (VPS + Drive) | Must | Garante conformidade de storage híbrido e ausência de arquivos órfãos (`test_comentarios_anexos_storage.py`) |
| RF-05 — Toggle idempotente de reações (`reagir`) | Must | Interação ativa na UI de ciclos (`CicloCarousel.tsx:376`) com otimização O(1) |
| RF-06 — Conversão de comentário em tarefa (`converter_em_tarefa`) | Must | Integração direta entre feedback do cliente e backlog operacional do módulo `tarefas` |
| RF-07 — Disparo de notificação `COMENTARIO_CRIADO` sem autonotificação | Must | Garante ciência imediata dos participantes (`test_comentarios_e_permissoes.py:185`) |
| RF-09 — Correção de isolamento multi-tenant (`cliente_id=None`, `POST` IDOR) e moderação `EMPRESA_ADMIN` | Must | Risco de vazamento e criação cruzada mitigados + moderação habilitada (`questions.md#pergunta-6, 9.1`). 🟢 |
| RF-08 — Administração via Django Admin | Should | Suporte operacional para inspeção de comentários e anexos |
| RF-10 — Padronização de curtida única (`"like"`), bloqueio de reconversão e árvore >= 2 | Should | Elimina inconsistências entre model/API, erros 500 e ocultação de respostas (`questions.md#pergunta-9.2, 9.3, 9.4`). 🟢 |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/comunicacao/__init__.py` | Inicialização do pacote Django app | 🟢 |
| `backend/apps/comunicacao/apps.py` | `ComunicacaoConfig` (`name = 'apps.comunicacao'`) | 🟢 |
| `backend/apps/comunicacao/models.py` | `Comentario`, `AnexoComentario`, `ReacaoComentario`, `disparar_sincronizacao_anexo_comentario`, `remover_arquivo_fisico_anexo_comentario` | 🟢 |
| `backend/apps/comunicacao/services.py` | `ComentarioService` (`criar_comentario`, `toggle_reacao`, `converter_em_tarefa`) | 🟢 |
| `backend/apps/comunicacao/serializers.py` | `AnexoComentarioSerializer`, `ReacaoComentarioSerializer`, `BaseComentarioSerializer`, `RespostaComentarioSerializer`, `ComentarioSerializer` | 🟢 |
| `backend/apps/comunicacao/views.py` | `IsAuthorOrReadOnly`, `ComentarioViewSet` (`get_queryset`, `get_serializer_context`, `perform_create`, `remover_anexo`, `reagir`, `converter_em_tarefa`) | 🟢 |
| `backend/apps/comunicacao/urls.py` | `DefaultRouter` (`comentarios` → `ComentarioViewSet`) | 🟢 |
| `backend/apps/comunicacao/admin.py` | `AnexoComentarioInline`, `ComentarioAdmin`, `AnexoComentarioAdmin` | 🟢 |
| `backend/apps/comunicacao/migrations/0001_initial.py` | Criação inicial de `Comentario` e `AnexoComentario` | 🟢 |
| `backend/apps/comunicacao/migrations/0002_comentario_parent_reacaocomentario.py` | Campo `parent` em `Comentario` e criação de `ReacaoComentario` | 🟢 |
| `backend/apps/comunicacao/migrations/0003_alter_reacaocomentario_atualizado_em_and_more.py` | Campos de timestamp em `ReacaoComentario` | 🟢 |
| `backend/apps/comunicacao/migrations/0004_alter_reacaocomentario_options_and_more.py` | `hash_sha256`, `upload_to=caminho_anexo_comentario` e `tipo` default `"curtir"` | 🟢 |
