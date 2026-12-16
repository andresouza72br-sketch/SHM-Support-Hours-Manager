# Módulo `pedidos` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências da unit listadas em `design.md` disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `drf-spectacular >=0.28.0`). 🟢
- [ ] Apps dependentes e compartilhadas disponíveis: `core` (`TimeStampedModel`, `validar_arquivo_anexo`, `apps.core.storage`, `RegistroSincronizacaoDrive`), `accounts` (`AUTH_USER_MODEL`), `clientes` (`Cliente`), `contratos` (`Contrato`), `ciclos` (`Ciclo`, `StatusCiclo`, `CicloSerializer`) e `notificacoes` (`NotificacaoService`). 🟢
- [ ] Diretório `MEDIA_ROOT` configurado e gravável pelo processo da aplicação e credenciais Google Drive corporativo provisionadas (quando espelhamento em nuvem estiver habilitado). 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar enums `StatusPedido`, `PrioridadePedido` e modelo `Pedido`**
  - Origem no legado: `backend/apps/pedidos/models.py:14-74`
  - Critério de pronto: Tabela `shm_pedido` criada herdando `TimeStampedModel`, com `protocolo` (`max_length=20`, `unique=True`, `db_index=True`), `cliente` (`PROTECT`), `contrato` (`PROTECT`), `assunto` (`max_length=200`), `descricao`, `status` (`7` opções, default `aberto`, indexado), `prioridade` (`4` opções, default `media`, indexado), `criado_por` (`SET_NULL`, nullable) e `ordering = ["-criado_em"]`.
  - Confiança: 🟢

- [ ] **T-02 — Implementar modelo `AnexoPedido` com caminho determinístico e campo `hash_sha256`**
  - Origem no legado: `backend/apps/pedidos/models.py:76-88`, `backend/apps/core/storage/paths.py:19-34`
  - Critério de pronto: Tabela `shm_anexo_pedido` criada com FK `pedido` (`CASCADE`, `related_name="anexos"`), `arquivo` usando `upload_to=caminho_anexo_pedido` (`clientes/{cliente_id}/pedidos/{pedido_id}/{ano}/{nome_sanitizado}`), `nome_original`, `tamanho`, `hash_sha256` (`max_length=64`) e `criado_por` (`SET_NULL`).
  - Confiança: 🟢

- [ ] **T-03 — Implementar signals `post_save` e `post_delete` de `AnexoPedido`**
  - Origem no legado: `backend/apps/pedidos/models.py:91-134`
  - Critério de pronto: `post_save` calcula `SHA-256` em chunks de 64 KB quando vazio, persiste via `AnexoPedido.objects.filter(id=instance.id).update(...)` e chama `agendar_sincronizacao_arquivo` (`origem_modelo="pedidos.AnexoPedido"`); `post_delete` agenda expurgo remoto (`agendar_expurgo_arquivo_drive`) e remove o arquivo físico local da VPS.
  - Confiança: 🟢

- [ ] **T-04 — Implementar `PedidoService.gerar_protocolo` e `PedidoService.resolver_cliente_para_pedido`**
  - Origem no legado: `backend/apps/pedidos/services.py:12-40`
  - Critério de pronto: `gerar_protocolo()` usa `timezone.localdate()` com prefixo `OSYYYYMM`, lê o último protocolo mensal, incrementa sufixo com `4` dígitos e garante unicidade em loop `while`; `resolver_cliente_para_pedido` retorna `usuario.cliente` se `usuario.is_cliente` e `usuario.cliente` estiver presente, senão `contrato.cliente`.
  - Confiança: 🟢

- [ ] **T-05 — Implementar `PedidoService.criar_pedido` (`@transaction.atomic`)**
  - Origem no legado: `backend/apps/pedidos/services.py:43-93`, `backend/apps/core/validators.py:34-62`
  - Critério de pronto: Valida limite máximo de `10` anexos e executa `validar_arquivo_anexo` em cada arquivo antes de persistir; resolve `cliente`, gera `protocolo`, cria `Pedido(status=ABERTO)`, cria `AnexoPedido`s e invoca `NotificacaoService.notificar_novo_pedido(pedido)` dentro de `try/except` com `logger.warning`.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `PedidoService.adicionar_anexos_ao_pedido` (`@transaction.atomic`)**
  - Origem no legado: `backend/apps/pedidos/services.py:96-117`
  - Critério de pronto: Verifica `pedido.anexos.count() + len(arquivos) <= 10`, executa `validar_arquivo_anexo` em cada arquivo, cria os `AnexoPedido`s vinculados ao usuário e retorna a lista criada.
  - Confiança: 🟢

- [ ] **T-07 — Implementar `PedidoService.sincronizar_status_pedido` (`@transaction.atomic`)**
  - Origem no legado: `backend/apps/pedidos/services.py:120-141`
  - Critério de pronto: Recalcula `pedido.status` respeitando a ordem exata de precedência (`sem ciclos -> aberto`, `aguardando_aprovacao`, `aguardando_aceite`, `em_execucao|aprovado -> em_execucao`, `orcado -> em_orcamento`, `apenas aceito|cancelado -> concluido`, fallback `aberto`) e salva `["status", "atualizado_em"]` somente quando houver mudança.
  - Confiança: 🟢

- [ ] **T-08 — Implementar `AnexoPedidoSerializer`, `PedidoListSerializer` e `PedidoDetailSerializer`**
  - Origem no legado: `backend/apps/pedidos/serializers.py:1-84`
  - Critério de pronto: `AnexoPedidoSerializer` expõe `url`, `drive_status` e `drive_url` a partir de `RegistroSincronizacaoDrive`; `PedidoListSerializer` expõe dados do pedido, displays e `ciclos_resumo`; `PedidoDetailSerializer` expõe `fields="__all__"` com `read_only_fields` (`id`, `protocolo`, `status`, `cliente`, `criado_por`, `criado_em`, `atualizado_em`), `contrato_saldo`, `anexos`, `ciclos` e `criado_por_*`.
  - Confiança: 🟢

- [ ] **T-09 — Implementar `PedidoViewSet` (escopo multi-tenant, filtro `?contrato=`, ordenação e `perform_create`)**
  - Origem no legado: `backend/apps/pedidos/views.py:10-59, 118-140`
  - Critério de pronto: `get_serializer_class` alterna entre `PedidoDetailSerializer` e `PedidoListSerializer`; `get_queryset` aplica `select_related`/`prefetch_related`, filtro `?contrato=` (lista e CSV), isolamento por `is_empresa` vs `user.cliente_id` e ordenação `STATUS_ORDER` → `PRIORITY_ORDER` → `-criado_em`; `perform_create` lê `arquivos` ou `anexos` e converte `DjangoValidationError` em `DRFValidationError`.
  - Confiança: 🟢

- [ ] **T-10 — Implementar actions `kanban`, `adicionar_anexos`, `status_storage` e `sincronizar_storage`**
  - Origem no legado: `backend/apps/pedidos/views.py:61-116, 142-158`
  - Critério de pronto: `GET /kanban/` retorna as 6 colunas sem `cancelado`; `POST /{id}/adicionar_anexos/` valida lista não vazia e teto de 10 anexos retornando `201`; `GET /{id}/status_storage/` retorna `status_geral`, `pasta_drive_url`, `total_anexos` e `arquivos`; `POST /{id}/sincronizar_storage/` assegura pasta do cliente, executa sync dos registros existentes e devolve `status_storage`.
  - Confiança: 🟢

- [ ] **T-11 — Registrar URLs e Django Admin de `pedidos`**
  - Origem no legado: `backend/apps/pedidos/urls.py:1-7`, `backend/config/urls.py:37`, `backend/apps/pedidos/admin.py:1-18`, `backend/apps/pedidos/apps.py:1-5`
  - Critério de pronto: `DefaultRouter` expõe `/api/v1/pedidos/` com nome base `pedidos`; `PedidoAdmin` (com `AnexoPedidoInline`, filtros e busca) e `AnexoPedidoAdmin` registrados no Django Admin.
  - Confiança: 🟢

- [ ] **T-12 — Validar integrações com `ciclos`, `contratos` e comando `sincronizar_storage_drive`**
  - Origem no legado: `backend/apps/ciclos/services.py`, `backend/apps/ciclos/views.py`, `backend/apps/contratos/services.py:574`, `backend/apps/core/management/commands/sincronizar_storage_drive.py:36-55`
  - Critério de pronto: Operações de ciclo disparam `PedidoService.sincronizar_status_pedido`, `AnexoPedido` é vinculável ao `Ciclo` via M2M e `manage.py sincronizar_storage_drive` identifica `pedidos.AnexoPedido` sem registro pendente.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Happy path de criação (`POST /api/v1/pedidos/`) com protocolo e anexos** (ver `requirements.md`, Critérios de Aceitação): validar formato `OSYYYYMMNNNN`, `status="aberto"`, `hash_sha256` preenchido, `RegistroSincronizacaoDrive` criado e evento `PEDIDO_CRIADO` na timeline. 🟢
- [ ] **TT-02 — Sequenciamento mensal e anti-colisão de protocolo**: testar incremento `0001 -> 0002`, virada de mês e ausência de colisão quando já existe protocolo na faixa. 🟢
- [ ] **TT-03 — Validação de anexos e rollback atômico**: testar envio de `11` arquivos, arquivo `> 25 MB`, extensão proibida (`.exe`) e extensão não listada na criação e em `adicionar_anexos` (ex.: `8 + 3 = 11`), confirmando HTTP 400 e ausência de registros parciais. 🟢
- [ ] **TT-04 — Precedência completa de `sincronizar_status_pedido`**: cobrir as 7 ramificações (`sem ciclos`, `aguardando_aprovacao`, `aguardando_aceite`, `em_execucao/aprovado`, `orcado`, `aceito/cancelado`, fallback). 🟢
- [ ] **TT-05 — Isolamento multi-tenant e filtro `?contrato=`**: validar que usuário de cliente só acessa pedidos do próprio `cliente_id` (404 para outros clientes), usuário sem vínculo recebe lista vazia, usuário `is_empresa` acessa todos e `?contrato=1,2` / `?contrato=1&contrato=2` filtra corretamente. 🟢
- [ ] **TT-06 — Ordenação operacional e agrupamento Kanban**: verificar ordenação `STATUS_ORDER -> PRIORITY_ORDER -> -criado_em` e retorno de 6 colunas em `/kanban/` omitindo pedidos `cancelado`. 🟢
- [ ] **TT-07 — Ciclo de vida `post_delete` de `AnexoPedido`**: confirmar disparo de `agendar_expurgo_arquivo_drive` e remoção do arquivo físico em `MEDIA_ROOT` ao excluir anexo ou pedido. 🟢
- [ ] **TT-08 — Resiliência fail-open de notificação**: simular exceção em `NotificacaoService.notificar_novo_pedido` e confirmar que o `Pedido` é criado e retornado com HTTP 201 com registro de warning em log. 🟢
- [ ] **TT-09 — Diagnóstico e re-sincronização de storage**: validar retorno `sincronizado` (com e sem anexos), `pendente` e `erro` em `status_storage`, além de `POST /sincronizar_storage/`. 🟢

## Tarefas de Migração de Dados (se aplicável)

- [ ] **TM-01 — Aplicar migrações `0001_initial` e `0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more`**
  - Origem no legado: `backend/apps/pedidos/migrations/0001_initial.py`, `0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more.py`
  - Critério de pronto: Tabelas `shm_pedido` e `shm_anexo_pedido` com colunas `hash_sha256`, índice de `prioridade` e `criado_por` anulável aplicadas sem erros.
  - Confiança: 🟢

- [ ] **TM-02 — Backfill de registros de storage e hashes para anexos legados**
  - Origem no legado: `backend/apps/core/management/commands/sincronizar_storage_drive.py:36-60`
  - Critério de pronto: Comando `python manage.py sincronizar_storage_drive` executado para criar `RegistroSincronizacaoDrive` e calcular `hash_sha256` de `AnexoPedido`s pré-existentes sem espelhamento.
  - Confiança: 🟢

## Ordem Sugerida
1. `T-01` e `T-02` primeiro para estabelecer o schema relacional (`shm_pedido`, `shm_anexo_pedido`) e dependências com `clientes`, `contratos` e `core.storage.paths`.
2. `T-03` em seguida para conectar os signals de integridade (`SHA-256`) e sincronização/expurgo com `core.storage.sync`.
3. `T-04`, `T-05`, `T-06` e `T-07` para consolidar todas as regras de negócio na camada `PedidoService` antes da exposição HTTP.
4. `T-08`, `T-09`, `T-10` e `T-11` para expor serializers, `PedidoViewSet`, actions customizadas, roteamento e Django Admin.
5. `T-12` e `TT-01`..`TT-09` para validar integrações cruzadas (`ciclos`, `notificacoes`, `contratos`, storage batch) e cobertura completa de testes.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢 / 🟡)
- **Validação cross-tenant de `contrato` (`questions.md#pergunta-7.1`, 2026-12-16):** `PedidoService.criar_pedido` e `PedidoDetailSerializer` devem rejeitar `contrato.cliente_id != user.cliente_id` para usuários de cliente. 🟢
- **Obrigatoriedade de `contrato` `ativo` (`questions.md#pergunta-7.2`, 2026-12-16):** Novos pedidos só podem ser abertos em contratos com status `ativo`. 🟢
- **Imutabilidade pós-encerramento (`questions.md#pergunta-7.3`, 2026-12-16):** Nenhum papel pode executar `PUT`/`PATCH`/`DELETE` em pedidos nem `adicionar_anexos` quando o pedido estiver em `concluido` ou `cancelado`. 🟢
- **Transição para `StatusPedido.CANCELADO` (`questions.md#pergunta-7.4`, 2026-12-16):** Quando todos os ciclos do pedido estiverem em `cancelado`, `sincronizar_status_pedido` deve transicionar o pedido para `StatusPedido.CANCELADO`. 🟢
- **Integridade multi-tenant em `POST /sincronizar_storage/` (`questions.md#pergunta-7.5`, 2026-12-16):** Integridade multi-tenant obrigatória confirmada (🟢); escolha específica do modo síncrono vs fila durável permanece alinhada à migração para fila durável em `core` (`questions.md#pergunta-18.2`, registrado como observação moderada em `gaps.md`). 🟡
