# Módulo `pedidos` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/pedidos/`)
Mapeados em `backend/config/urls.py:37` → `backend/apps/pedidos/urls.py:4-7` via `DefaultRouter`. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/pedidos/` | Query params `page`, `contrato` (múltiplo ou CSV `1,2`) | Lista paginada `PedidoListSerializer` | 200, 401 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| POST | `/api/v1/pedidos/` | `PedidoDetailSerializer` (`contrato`, `assunto`, `descricao`, `prioridade`) + arquivos (`arquivos` ou `anexos`) | `PedidoDetailSerializer` | 201, 400, 401 | `IsAuthenticated` 🟢 |
| GET | `/api/v1/pedidos/{id}/` | `id: integer` | `PedidoDetailSerializer` | 200, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| PUT | `/api/v1/pedidos/{id}/` | `PedidoDetailSerializer` (`contrato`, `assunto`, `descricao`, `prioridade`) | `PedidoDetailSerializer` | 200, 400, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| PATCH | `/api/v1/pedidos/{id}/` | Parcial de `PedidoDetailSerializer` | `PedidoDetailSerializer` | 200, 400, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| DELETE | `/api/v1/pedidos/{id}/` | `id: integer` | — | 204, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| GET | `/api/v1/pedidos/kanban/` | Query param opcional `contrato` | Objeto com 6 colunas (`PedidoListSerializer[]`) | 200, 401 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| POST | `/api/v1/pedidos/{id}/adicionar_anexos/` | `multipart/form-data` (`arquivos` ou `anexos`) | Lista de `AnexoPedidoSerializer` | 201, 400, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| GET | `/api/v1/pedidos/{id}/status_storage/` | `id: integer` | `{status_geral, pasta_drive_url, total_anexos, arquivos}` | 200, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |
| POST | `/api/v1/pedidos/{id}/sincronizar_storage/` | `id: integer` | `{status_geral, pasta_drive_url, total_anexos, arquivos}` | 200, 401, 404 | `IsAuthenticated` + escopo `get_queryset` 🟢 |

### Classes, Models, Serializers, Serviços e Signals

| Símbolo | Assinatura / Tipo | Retorno | Observação |
|---------|-------------------|---------|------------|
| `StatusPedido` | `models.TextChoices` | Enum (`7` estados) | `aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`, `cancelado` (`models.py:14-21`) 🟢 |
| `PrioridadePedido` | `models.TextChoices` | Enum (`4` níveis) | `baixa`, `media`, `alta`, `urgente` (`models.py:23-27`) 🟢 |
| `Pedido` | `TimeStampedModel` (`shm_pedido`) | Model | Protocolo único, `cliente`, `contrato`, `assunto`, `descricao`, `status`, `prioridade`, `criado_por` (`models.py:29-74`) 🟢 |
| `AnexoPedido` | `TimeStampedModel` (`shm_anexo_pedido`) | Model | `pedido`, `arquivo` (`upload_to=caminho_anexo_pedido`), `nome_original`, `tamanho`, `hash_sha256`, `criado_por` (`models.py:76-88`) 🟢 |
| `disparar_sincronizacao_anexo_pedido` | `@receiver(post_save, sender=AnexoPedido)` | `None` | Calcula `SHA-256` se ausente e chama `agendar_sincronizacao_arquivo` (`models.py:91-114`) 🟢 |
| `remover_arquivo_fisico_anexo_pedido` | `@receiver(post_delete, sender=AnexoPedido)` | `None` | Agenda expurgo no Drive e remove arquivo físico local (`models.py:117-134`) 🟢 |
| `PedidoService.gerar_protocolo` | `() -> str` | `str` | Formato `OSYYYYMMNNNN` com incremento sequencial e loop anti-colisão (`services.py:12-31`) 🟢 |
| `PedidoService.resolver_cliente_para_pedido` | `(usuario, contrato=None)` | `Cliente \| None` | Prioriza `usuario.cliente` se `usuario.is_cliente`, senão `contrato.cliente` (`services.py:34-40`) 🟢 |
| `PedidoService.criar_pedido` | `(contrato, assunto, descricao, usuario, prioridade="media", cliente=None, arquivos=None) -> Pedido` | `Pedido` | `@transaction.atomic`; valida até 10 anexos, gera protocolo, cria pedido/anexos e notifica (`services.py:43-93`) 🟢 |
| `PedidoService.adicionar_anexos_ao_pedido` | `(pedido: Pedido, arquivos: list, usuario) -> list` | `list[AnexoPedido]` | `@transaction.atomic`; garante teto acumulado `<= 10` e valida cada arquivo (`services.py:96-117`) 🟢 |
| `PedidoService.sincronizar_status_pedido` | `(pedido: Pedido) -> None` | `None` | `@transaction.atomic`; deriva `pedido.status` por precedência dos ciclos (`services.py:120-141`) 🟢 |
| `AnexoPedidoSerializer` | `ModelSerializer` | `dict` | Expõe `url`, `drive_status` e `drive_url` consultando `RegistroSincronizacaoDrive` (`serializers.py:4-21`) 🟢 |
| `PedidoListSerializer` | `ModelSerializer` | `dict` | Inclui `cliente_nome`, `contrato_numero`, displays e `ciclos_resumo` (`serializers.py:23-60`) 🟢 |
| `PedidoDetailSerializer` | `ModelSerializer` | `dict` | `fields = "__all__"`, `contrato_saldo`, `anexos`, `ciclos`, `criado_por_*` (`serializers.py:62-84`) 🟢 |
| `PedidoViewSet` | `viewsets.ModelViewSet` | ViewSet | CRUD + `kanban`, `adicionar_anexos`, `status_storage`, `sincronizar_storage` (`views.py:31-158`) 🟢 |

## Fluxos Principais

### 1. Abertura de Pedido com Anexos, Hash SHA-256 e Notificação
1. O cliente HTTP envia `POST /api/v1/pedidos/` (JSON ou `multipart/form-data`) com `contrato`, `assunto`, `descricao`, `prioridade` (opcional) e arquivos em `arquivos` (ou fallback `anexos`) (`views.py:44-46`). 🟢
2. `PedidoViewSet.perform_create` extrai `validated_data` de `PedidoDetailSerializer` e delega para `PedidoService.criar_pedido(...)` (`views.py:39-59`). 🟢
3. Dentro de `@transaction.atomic`, `criar_pedido` verifica se `len(arquivos) > 10` e executa `validar_arquivo_anexo(arq)` para cada anexo (`services.py:57-61`). Em caso de `DjangoValidationError`, `perform_create` converte para `DRFValidationError({"detail": msg})` (HTTP 400) (`views.py:56-58`). 🟢
4. Se `cliente` não foi informado, `resolver_cliente_para_pedido` resolve o titular a partir de `usuario.cliente` (quando `usuario.is_cliente`) ou `contrato.cliente` (`services.py:63-64`). 🟢
5. `gerar_protocolo()` consulta o último protocolo do prefixo `OS{YYYY}{MM}`, incrementa o sufixo numérico de 4 dígitos e confirma unicidade (`services.py:12-31, 66`). 🟢
6. `Pedido.objects.create(...)` persiste o registro com `status=StatusPedido.ABERTO` (`services.py:67-76`). 🟢
7. Para cada arquivo, cria `AnexoPedido` (`services.py:78-86`). O signal `post_save` grava o arquivo via `caminho_anexo_pedido`, calcula `hash_sha256` (chunks de 64 KB), persiste com `.update(hash_sha256=...)` e chama `agendar_sincronizacao_arquivo(...)` para registrar em `RegistroSincronizacaoDrive` e agendar thread após `transaction.on_commit` (`models.py:91-114`). 🟢
8. Por fim, `criar_pedido` chama `NotificacaoService.notificar_novo_pedido(pedido)` em bloco `try/except`: cria `TimelineEvent(PEDIDO_CRIADO)` e dispara notificações in-app/e-mail com supressão do autor sem abortar a transação em caso de erro (`services.py:88-92`, `notificacoes/services.py:46-81`). 🟢

### 2. Sincronização Determinística de Status por Ciclos (`sincronizar_status_pedido`)
1. Sempre que um ciclo é criado, orçado, enviado para aprovação, aprovado, iniciado, enviado para aceite, aceito, cancelado ou excluído, `apps/ciclos` chama `PedidoService.sincronizar_status_pedido(pedido)` (`ciclos/services.py:44, 56, 98, 120, 141, 155, 326, 378` e `ciclos/views.py:23`). 🟢
2. O método consulta `ciclos = Ciclo.objects.filter(pedido=pedido)` e aplica a árvore de decisão por precedência (`services.py:123-137`). 🟢
3. Se `novo_status != pedido.status`, atualiza somente `["status", "atualizado_em"]` (`services.py:139-141`). 🟢

### 3. Listagem Multi-Tenant, Filtragem e Visão Kanban
1. `PedidoViewSet.get_queryset()` parte do queryset otimizado com `select_related("cliente", "contrato", "criado_por")` e `prefetch_related("ciclos", "anexos")` (`views.py:32, 118-120`). 🟢
2. Se o query param `contrato` estiver presente (`getlist("contrato")`), faz split por `,`, coleta tokens numéricos (`isdigit()`) e filtra `contrato_id__in=ids` (`views.py:121-129`). 🟢
3. Aplica isolamento multi-tenant: se `user.is_empresa`, mantém todos; se `user.cliente_id`, filtra `cliente_id=user.cliente_id`; caso contrário retorna `qs.none()` (`views.py:130-140`). 🟢
4. Anota `status_order=STATUS_ORDER` e `priority_order=PRIORITY_ORDER`, ordenando por `("status_order", "priority_order", "-criado_em")` (`views.py:10-29, 131-139`). 🟢
5. Na action `GET /api/v1/pedidos/kanban/`, serializa todo o queryset filtrado com `PedidoListSerializer` (sem paginação) e distribui cada item na chave correspondente entre as 6 colunas fixas (`aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`) (`views.py:142-158`). 🟢

### 4. Adição Incremental de Anexos, Storage Status e Expurgo
1. `POST /api/v1/pedidos/{id}/adicionar_anexos/` aceita lista em `arquivos` ou `anexos` e aciona `PedidoService.adicionar_anexos_ao_pedido`, que soma `pedido.anexos.count() + len(arquivos)` (teto `10`), valida cada arquivo via `validar_arquivo_anexo` e cria cada `AnexoPedido` (disparando `post_save` de SHA-256 e Drive) (`views.py:61-76`, `services.py:96-117`). 🟢
2. `GET /api/v1/pedidos/{id}/status_storage/` serializa os anexos (cada item consulta `RegistroSincronizacaoDrive`), lê `pedido.cliente.gdrive_folder_url` e calcula `status_geral` (`sincronizado` se todos sincronizados ou lista vazia; senão `erro` se algum erro; senão `pendente`) (`views.py:78-96`). 🟢
3. `POST /api/v1/pedidos/{id}/sincronizar_storage/` assegura a pasta do cliente no Google Drive e invoca `_executar_sincronizacao_em_thread(str(reg.id))` para cada anexo que já possua `RegistroSincronizacaoDrive`, retornando em seguida `self.status_storage(...)` (`views.py:98-116`). 🟢
4. Na exclusão de um `AnexoPedido` (ou do `Pedido` via `CASCADE`), `post_delete` consulta `RegistroSincronizacaoDrive`, agenda expurgo remoto (`agendar_expurgo_arquivo_drive`) e apaga o arquivo físico da VPS (`models.py:117-134`). 🟢

## Fluxos Alternativos e de Erro
- **Fallback de campo multipart:** Tanto `perform_create` quanto `adicionar_anexos` aceitam `arquivos` como chave primária e `anexos` como fallback (`views.py:44-46, 65-67`). 🟢
- **Lista de arquivos vazia em `adicionar_anexos`:** Retorna `HTTP 400 {"detail": "Nenhum arquivo enviado."}` antes de invocar o serviço (`views.py:68-69`). 🟢
- **Falha de validação em `criar_pedido` ou `adicionar_anexos`:** `DjangoValidationError` é capturada na view e convertida em `DRFValidationError` (em `perform_create`) ou `Response(..., status=400)` (em `adicionar_anexos`) (`views.py:56-58, 72-74`). 🟢
- **Falha na notificação de novo pedido:** Capturada por `try/except` com `logger.warning`, preservando a criação do pedido e dos anexos (`services.py:88-92`). 🟢
- **Exceção no `post_save` / `post_delete` de `AnexoPedido`:** Capturada por `except Exception: pass` para não interromper o request/deleção, ficando a recuperação dependente do comando `manage.py sincronizar_storage_drive` (`models.py:113-114, 133-134`). 🟢
- **Pedido sem anexos em `status_storage`:** `todos_sincronizados` avalia `True if not anexos_data` e retorna `status_geral: "sincronizado"` com `total_anexos: 0` (`views.py:86-96`). 🟢

## Dependências

### Dependências Consumidas por `pedidos`
- `apps.core.models.TimeStampedModel` e `RegistroSincronizacaoDrive` — auditoria temporal e rastreamento de sync no Drive (`models.py:6, 120`, `serializers.py:14, 19`, `views.py:102`). 🟢
- `apps.core.validators.validar_arquivo_anexo` — validação de tamanho e extensões de upload (`services.py:6`). 🟢
- `apps.core.storage` — `caminho_anexo_pedido`, `agendar_sincronizacao_arquivo`, `agendar_expurgo_arquivo_drive`, `calcular_hash_sha256`, `_executar_sincronizacao_em_thread`, `GoogleDriveStorageService` (`models.py:7-12`, `views.py:101`). 🟢
- `apps.clientes.Cliente` — titular do pedido (`PROTECT`) e pasta raiz no Google Drive (`models.py:31-36`, `views.py:84, 104-106`). 🟢
- `apps.contratos.Contrato` — contrato de suporte vinculado (`PROTECT`) e saldo exibido no detalhe (`models.py:37-42`, `serializers.py:65`). 🟢
- `apps.accounts.User` (`AUTH_USER_MODEL`) — autoria (`criado_por`, `SET_NULL`) e flags `is_empresa` / `is_cliente` / `cliente_id` (`models.py:59-65, 82`, `services.py:36`, `views.py:130-135`). 🟢
- `apps.ciclos` (`Ciclo`, `StatusCiclo`, `CicloSerializer`) — via import tardio para sincronização de status e serialização detalhada (`services.py:122`, `serializers.py:83`). 🟢
- `apps.notificacoes.services.NotificacaoService` — via import tardio em `criar_pedido` para registro na timeline e alertas (`services.py:89-90`). 🟢

### Módulos que Dependem de `pedidos`
- `apps.ciclos` — `Ciclo.pedido` (`FK`), `Ciclo.anexos_pedido` (`M2M` com `AnexoPedido`) e 9 chamadas a `PedidoService.sincronizar_status_pedido` (`ciclos/models.py:70`, `ciclos/services.py`, `ciclos/views.py`). 🟢
- `apps.contratos.services` — importa `Pedido`/`StatusPedido` e agrega ciclos em andamento no Raio-X do Extrato Oficial (`contratos/services.py:574`). 🟢
- `apps.schedule.serializers` — referência de agendamentos vinculados a pedidos (`schedule/serializers.py:14`). 🟢
- `apps.core.management.commands.sincronizar_storage_drive` e `seed_demo_data` — backfill de `RegistroSincronizacaoDrive` para `AnexoPedido` e carga de dados demo. 🟢
- `frontend` — páginas e componentes `KanbanBoard`, `NovoPedidoModal`, `NovoPedidoPage` e `PedidoDetailPage` (ADR 022). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Status do pedido derivado deterministicamente por precedência dos ciclos em vez de transição manual direta | `backend/apps/pedidos/services.py:120-141`, `serializers.py:77` | 🟢 |
| Storage híbrido local-first em VPS com espelhamento assíncrono em Google Drive e cálculo de `SHA-256` no `post_save` (ADR 015) | `backend/apps/pedidos/models.py:91-134`, `apps/core/storage/` | 🟢 |
| Importação tardia (lazy imports) de `apps.ciclos` e `apps.notificacoes` dentro dos métodos para evitar dependência circular | `backend/apps/pedidos/services.py:89, 122`, `serializers.py:83`, `views.py:101` | 🟢 |
| Ordenação operacional customizada no ORM via `Case/When` (`STATUS_ORDER` e `PRIORITY_ORDER`) | `backend/apps/pedidos/views.py:10-29, 131-139` | 🟢 |
| Isolamento multi-tenant centralizado no `get_queryset()` do `PedidoViewSet` para todas as ações (CRUD e actions) | `backend/apps/pedidos/views.py:118-140` | 🟢 |
| Conversão explícita de `DjangoValidationError` da camada de serviço para `DRFValidationError` / `HTTP 400` na view | `backend/apps/pedidos/views.py:40-41, 56-58, 72-74` | 🟢 |
| Abertura de novos pedidos no frontend via modal sobreposto no Kanban preservando filtros `searchParams` (ADR 022) | `_reversa_sdd/adrs/022-modal-novo-pedido-kanban-e-design-system.md` | 🟢 |

## Estado Interno e Schema de Dados

### Modelos e Tabelas (`backend/apps/pedidos/models.py`)
- **`shm_pedido` (`Pedido`):**
  - `id` (`BigAutoField`, PK), `criado_em` (`DateTimeField`, indexado), `atualizado_em` (`DateTimeField`). 🟢
  - `protocolo` (`CharField(20)`, `unique=True`, `db_index=True`). 🟢
  - `cliente` (`FK -> clientes.Cliente`, `on_delete=PROTECT`, `related_name="pedidos"`). 🟢
  - `contrato` (`FK -> contratos.Contrato`, `on_delete=PROTECT`, `related_name="pedidos"`). 🟢
  - `assunto` (`CharField(200)`), `descricao` (`TextField`). 🟢
  - `status` (`CharField(25)`, `choices=StatusPedido`, `default="aberto"`, `db_index=True`). 🟢
  - `prioridade` (`CharField(10)`, `choices=PrioridadePedido`, `default="media"`, `db_index=True`). 🟢
  - `criado_por` (`FK -> accounts.User`, `on_delete=SET_NULL`, `null=True`, `blank=True`, `related_name="pedidos_criados"`). 🟢
  - `Meta.ordering = ["-criado_em"]`. 🟢
- **`shm_anexo_pedido` (`AnexoPedido`):**
  - `id` (`BigAutoField`, PK), `criado_em`, `atualizado_em`. 🟢
  - `pedido` (`FK -> pedidos.Pedido`, `on_delete=CASCADE`, `related_name="anexos"`). 🟢
  - `arquivo` (`FileField`, `upload_to=caminho_anexo_pedido`). 🟢
  - `nome_original` (`CharField(255)`), `tamanho` (`IntegerField`, `default=0`). 🟢
  - `hash_sha256` (`CharField(64)`, `blank=True`, `default=""`). 🟢
  - `criado_por` (`FK -> accounts.User`, `on_delete=SET_NULL`, `null=True`, `blank=True`). 🟢

> **Nota sobre migrações:** Apesar de se chamar `0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more.py`, a migration `0002` **não remove** `Pedido.contrato`; apenas adiciona `AnexoPedido.hash_sha256`, altera `AnexoPedido.arquivo` para usar `caminho_anexo_pedido`, torna `Pedido.criado_por` anulável (`SET_NULL`) e indexa `Pedido.prioridade`. 🟢

### Máquina de Estados (`StatusPedido`)

```mermaid
stateDiagram-v2
    [*] --> aberto: PedidoService.criar_pedido
    aberto --> em_orcamento: Ciclo em orcado (sem aprovacoes/aceites/execucao)
    aberto --> aguardando_aprovacao: Ciclo em aguardando_aprovacao
    em_orcamento --> aguardando_aprovacao: Ciclo em aguardando_aprovacao
    aguardando_aprovacao --> em_execucao: Ciclo em aprovado ou em_execucao
    em_execucao --> aguardando_aceite: Ciclo em aguardando_aceite
    aguardando_aceite --> concluido: Todos os ciclos em aceito ou cancelado (ao menos 1 aceito)
    em_execucao --> concluido: Todos os ciclos em aceito ou cancelado (ao menos 1 aceito)
    aguardando_aceite --> cancelado: Todos os ciclos em cancelado
    em_execucao --> cancelado: Todos os ciclos em cancelado
    em_orcamento --> aberto: Ciclo(s) removidos ou sem estado ativo (fallback)
```
*(Spec alvo validada em `questions.md#pergunta-7.4`: quando todos os ciclos do pedido estiverem em `cancelado`, `sincronizar_status_pedido` deve transicionar o pedido para `StatusPedido.CANCELADO` — no legado promovia erroneamente para `concluido`.)* 🟢

## Observabilidade
- **Logs de aplicação:** `logger = logging.getLogger(__name__)` (`services.py:8`) registra `logger.warning("Falha ao disparar notificação de novo pedido #%s: %s", pedido.protocolo, e, exc_info=True)` (`services.py:92`). 🟢
- **Auditoria funcional:** `NotificacaoService.notificar_novo_pedido` cria `TimelineEvent(tipo=PEDIDO_CRIADO)` vinculado ao `pedido` (`notificacoes/services.py:61-69`). 🟢
- **Auditoria de storage:** `RegistroSincronizacaoDrive` rastreia `status` (`pendente`, `sincronizando`, `sincronizado`, `erro`), `tentativas`, `ultimo_erro`, `sincronizado_em`, `hash_sha256` e `gdrive_web_view_link`, consultáveis em `GET /status_storage/` (`core/storage/sync.py:24-88`, `views.py:78-96`). 🟢
- **Administração Django:** `PedidoAdmin` (filtros por `status`, `prioridade`, `cliente`; busca por `protocolo`, `assunto`, `descricao`, `cliente__razao_social`; inline `AnexoPedidoInline`) e `AnexoPedidoAdmin` (`admin.py:4-18`). 🟢

## Riscos e Lacunas
- 🟢 **Validação cross-tenant de `contrato` na escrita (`questions.md#pergunta-7.1`, 2026-12-16):** No legado (`views.py:48-55`, `services.py:34-40`), `PedidoViewSet.perform_create` e `PedidoDetailSerializer` não validam `contrato.cliente_id == user.cliente_id`. Spec alvo: rejeitar `contrato` de outro cliente na criação/edição por usuário de cliente.
- 🟢 **Exigência de contrato `ativo` na abertura (`questions.md#pergunta-7.2`, 2026-12-16):** No legado (`services.py:44-76`), era possível abrir pedido em contratos `rascunho`/`aguardando_aceite`/`vencido`/`cancelado`. Spec alvo: permitir abertura de novos pedidos **apenas** em contratos com status `ativo`.
- 🟢 **Imutabilidade de pedidos em estados terminais (`questions.md#pergunta-7.3`, 2026-12-16):** Nenhum papel pode executar `PUT`/`PATCH`/`DELETE` em pedidos nem `adicionar_anexos` após `concluido` ou `cancelado`.
- 🟢 **Transição para `StatusPedido.CANCELADO` (`questions.md#pergunta-7.4`, 2026-12-16):** Quando todos os ciclos do pedido estiverem em `cancelado`, `sincronizar_status_pedido` deve transicionar o pedido para `StatusPedido.CANCELADO` (corrigindo a promoção errônea do legado para `concluido`).
- 🟡 **Execução em `POST /sincronizar_storage/` (`questions.md#pergunta-7.5`, 2026-12-16):** Integridade multi-tenant confirmada como obrigatória (🟢); no legado (`backend/apps/pedidos/views.py:98-116`), a view executa `_executar_sincronizacao_em_thread` de forma síncrona — preserva-se o comportamento síncrono até migração para fila durável (alinhado com `questions.md#pergunta-18.2`).
- 🟢 **Concorrência na geração de protocolo e teto de anexos:** `gerar_protocolo` e `adicionar_anexos_ao_pedido` não usam lock (`select_for_update`) (`backend/apps/pedidos/services.py:12-31, 96-117`), sujeitando-se a corrida sob requisições simultâneas.
- 🟢 **Consultas N+1 em `AnexoPedidoSerializer` e falhas silenciosas nos signals:** Cada anexo dispara 2 queries extras em `RegistroSincronizacaoDrive` (`backend/apps/pedidos/serializers.py:13-25`), e erros em `post_save`/`post_delete` são suprimidos por `except Exception: pass` sem log (`backend/apps/pedidos/models.py:113-114, 133-134`).
