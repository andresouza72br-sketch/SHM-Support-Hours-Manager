# Módulo `pedidos` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `pedidos` é responsável pelo ciclo de vida dos **Pedidos de Suporte (Ordens de Serviço)** do **SHM — Support Hours Manager** (`backend/apps/pedidos/`). 🟢  
Centraliza a abertura de demandas técnicas vinculadas a clientes e contratos, a geração de protocolos sequenciais mensais únicos (`OSYYYYMMNNNN`), o gerenciamento de até 10 anexos por pedido com armazenamento híbrido local-first na VPS e espelhamento no Google Drive com hash `SHA-256`, a exposição da visão operacional Kanban em 6 colunas e a sincronização determinística do status do pedido a partir da precedência dos ciclos vinculados (`apps.ciclos`). 🟢

## Responsabilidades
- Persistir as entidades `Pedido` (`shm_pedido`) e `AnexoPedido` (`shm_anexo_pedido`) herdando `TimeStampedModel` (`criado_em`, `atualizado_em`) (`backend/apps/pedidos/models.py:29-88`). 🟢
- Gerar protocolos sequenciais mensais únicos no formato `OSYYYYMMNNNN` (`backend/apps/pedidos/services.py:12-31`). 🟢
- Resolver o cliente titular do pedido a partir do usuário autenticado (quando `is_cliente`) ou do contrato informado (`backend/apps/pedidos/services.py:34-40`). 🟢
- Validar e persistir anexos na abertura do pedido ou incrementalmente, garantindo teto máximo de 10 arquivos por pedido, limite de 25 MB por arquivo e lista restrita de extensões permitidas (`backend/apps/pedidos/services.py:57-61, 78-86, 97-117`, `backend/apps/core/validators.py:5-62`). 🟢
- Calcular hash criptográfico `SHA-256` em chunks de 64 KB no `post_save` de `AnexoPedido`, agendar espelhamento assíncrono no Google Drive corporativo e executar expurgo em cascata (Drive + disco local da VPS) no `post_delete` (`backend/apps/pedidos/models.py:91-134`, `backend/apps/core/storage/paths.py:58-85`). 🟢
- Sincronizar deterministicamente `Pedido.status` com base no estado agregado de todos os `Ciclo`s vinculados ao pedido (`backend/apps/pedidos/services.py:120-141`). 🟢
- Expor API REST em `/api/v1/pedidos/` com CRUD completo, filtro multi-contrato (`?contrato=`), ordenação composta operacional (`STATUS_ORDER`, `PRIORITY_ORDER`, `-criado_em`), endpoint agrupado `/kanban/`, upload incremental `/adicionar_anexos/` e diagnóstico/re-sincronização de storage (`/status_storage/`, `/sincronizar_storage/`) (`backend/apps/pedidos/views.py:10-158`, `backend/apps/pedidos/urls.py:1-7`). 🟢
- Disparar evento `PEDIDO_CRIADO` na timeline e notificações configuráveis (in-app e e-mail) em modo fail-open na criação de novos pedidos (`backend/apps/pedidos/services.py:88-92`, `backend/apps/notificacoes/services.py:46-81`). 🟢

## Regras de Negócio
- **RN-PED-01 — Protocolo sequencial mensal único (`OSYYYYMMNNNN`):** Todo pedido recebe automaticamente um protocolo único gerado com `timezone.localdate()` no formato `OS{ano}{mês:02d}{seq:04d}`, incrementando a partir do maior sufixo numérico do prefixo mensal corrente e avançando em loop `while` enquanto houver colisão no banco (`backend/apps/pedidos/models.py:30`, `backend/apps/pedidos/services.py:12-31`). 🟢
- **RN-PED-02 — Estados e prioridades canônicos:** `Pedido.status` assume um dos 7 valores de `StatusPedido` (`aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`, `cancelado`; default `aberto`), e `Pedido.prioridade` assume um dos 4 valores de `PrioridadePedido` (`baixa`, `media`, `alta`, `urgente`; default `media`) (`backend/apps/pedidos/models.py:14-27, 45-58`). 🟢
- **RN-PED-03 — Resolução do cliente titular (`resolver_cliente_para_pedido`):** Se `cliente` não for informado explicitamente ao serviço, usa `usuario.cliente` quando `usuario.is_cliente` é verdadeiro e `usuario.cliente` está preenchido; caso contrário, utiliza `contrato.cliente` (`backend/apps/pedidos/services.py:34-40, 63-64`). 🟢
- **RN-PED-04 — Teto máximo de 10 anexos por pedido:** Um pedido não pode ultrapassar 10 objetos `AnexoPedido` — validado na criação (`len(arquivos) > 10`) e na adição incremental (`pedido.anexos.count() + len(arquivos) > 10`), lançando `ValidationError` em caso de excesso (`backend/apps/pedidos/services.py:57-59, 101-105`). 🟢
- **RN-PED-05 — Governança de segurança dos arquivos anexos:** Cada arquivo submetido na criação ou em `adicionar_anexos` passa por `validar_arquivo_anexo`: bloqueia estritamente 14 extensões executáveis (`exe, bat, cmd, sh, bin, com, scr, vbs, js, msi, jar, apk, app, pif`), aceita apenas 25 extensões autorizadas (`pdf, docx, doc, xlsx, xls, csv, txt, odt, ods, rtf, png, jpg, jpeg, webp, gif, svg, mp3, wav, ogg, m4a, zip, rar, 7z, tar, gz`) e rejeita arquivos acima de `25 MB` (`26.214.400 bytes`) (`backend/apps/pedidos/services.py:60-61, 108`, `backend/apps/core/validators.py:5-62`). 🟢
- **RN-PED-06 — Armazenamento híbrido local-first e integridade SHA-256:** Anexos são gravados no disco da VPS em caminho determinístico `clientes/{cliente_id}/pedidos/{pedido_id}/{ano}/{nome_sanitizado}`. No `post_save`, o hash `SHA-256` é calculado em streaming (chunks de 64 KB) quando vazio e gravado via `QuerySet.update()`, seguindo-se o agendamento de sincronização assíncrona no Google Drive (`origem_modelo="pedidos.AnexoPedido"`) (`backend/apps/pedidos/models.py:78, 91-114`, `backend/apps/core/storage/paths.py:19-34, 58-85`). 🟢
- **RN-PED-07 — Expurgo em cascata de anexos (`post_delete`):** Ao remover um `AnexoPedido` (individualmente ou por cascata de `Pedido`), o signal `post_delete` agenda a remoção do espelho no Google Drive (se houver `RegistroSincronizacaoDrive.gdrive_file_id`) e exclui o arquivo físico no disco da VPS (`backend/apps/pedidos/models.py:117-134`). 🟢
- **RN-PED-08 — Sincronização determinística de status por precedência dos ciclos:** `PedidoService.sincronizar_status_pedido(pedido)` recalcula `pedido.status` avaliando `Ciclo.objects.filter(pedido=pedido)` na seguinte ordem estrita de precedência:
  1. Sem ciclos → `aberto`
  2. Algum ciclo `aguardando_aprovacao` → `aguardando_aprovacao`
  3. Algum ciclo `aguardando_aceite` → `aguardando_aceite`
  4. Algum ciclo `em_execucao` ou `aprovado` → `em_execucao`
  5. Algum ciclo `orcado` → `em_orcamento`
  6. Nenhum ciclo fora de `{aceito, cancelado}` → `concluido`
  7. Fallback → `aberto`
  Atualiza o banco apenas quando `pedido.status != novo_status` (`backend/apps/pedidos/services.py:120-141`). 🟢
- **RN-PED-09 — Isolamento multi-tenant de visibilidade (`get_queryset`):** Usuários `is_empresa` (`EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `is_superuser`) visualizam todos os pedidos; usuários com `user.cliente_id` visualizam apenas pedidos onde `cliente_id == user.cliente_id`; usuários sem perfil empresa nem `cliente_id` recebem conjunto vazio (`qs.none()`) (`backend/apps/pedidos/views.py:130-140`). 🟢
- **RN-PED-10 — Ordenação operacional padrão:** As listagens de pedidos ordenam prioritariamente por `STATUS_ORDER` (`em_execucao=1, aberto=2, em_orcamento=3, aguardando_aprovacao=4, aguardando_aceite=5, concluido=6, cancelado=7`), depois por `PRIORITY_ORDER` (`urgente=1, alta=2, media=3, baixa=4`) e por fim decrescentemente por `-criado_em` (`backend/apps/pedidos/views.py:10-29, 131-139`). 🟢
- **RN-PED-11 — Agrupamento Kanban em 6 colunas:** O endpoint `/api/v1/pedidos/kanban/` agrupa os pedidos visíveis exatamente nas chaves `aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite` e `concluido`, omitindo pedidos com status `cancelado` (`backend/apps/pedidos/views.py:142-158`). 🟢
- **RN-PED-12 — Notificação fail-open na abertura do pedido:** Após persistir o pedido e seus anexos iniciais, `criar_pedido` invoca `NotificacaoService.notificar_novo_pedido(pedido)` (que registra `TimelineEvent(PEDIDO_CRIADO)` e dispara alertas in-app/e-mail com supressão do autor) dentro de `try/except`, registrando apenas `logger.warning` em caso de falha sem reverter a criação (`backend/apps/pedidos/services.py:88-92`, `backend/apps/notificacoes/services.py:46-81`). 🟢
- **RN-PED-13 — Validação de titularidade multi-tenant e vigência ativa do contrato (Spec alvo):** Na criação/edição de pedido por usuário de cliente, `PedidoService.criar_pedido` e `PedidoDetailSerializer` **devem rejeitar** `contrato` cujo `contrato.cliente_id != user.cliente_id`, e novos pedidos **só podem** ser abertos em contratos com `status == "ativo"` (no legado em `backend/apps/pedidos/services.py:44-76`, não havia essa checagem). *(Validado em `_reversa_sdd/questions.md#pergunta-7.1, 7.2`, 2026-12-16.)* 🟢
- **RN-PED-14 — Imutabilidade em estados terminais e transição para `cancelado` (Spec alvo):** Nenhum papel pode executar `PUT`/`PATCH`/`DELETE` em pedidos nem `adicionar_anexos` após o pedido atingir `concluido` ou `cancelado`; além disso, quando todos os ciclos do pedido estiverem em `cancelado`, `sincronizar_status_pedido` **deve** transicionar o pedido para `StatusPedido.CANCELADO` (no legado em `backend/apps/pedidos/services.py:134-135`, promovia para `concluido`). `POST /sincronizar_storage/` deve preservar integridade multi-tenant (🟢), mantendo execução síncrona até migração para fila durável (🟡, `questions.md#pergunta-7.3, 7.4, 7.5`). 🟢 / 🟡

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Criação de pedido de suporte com protocolo automático `OSYYYYMMNNNN`, definição do cliente titular, até 10 anexos multipart (`arquivos` ou `anexos`) e disparo de notificação (`POST /api/v1/pedidos/`). 🟢 | Must | HTTP 201 retornando `PedidoDetailSerializer` com `status="aberto"`, `protocolo` único e `anexos` persistidos; HTTP 400 se exceder 10 arquivos, 25 MB ou extensão inválida. |
| RF-02 | Listagem paginada de pedidos com isolamento multi-tenant, filtro por um ou mais contratos (`?contrato=1,2` ou `?contrato=1&contrato=2`) e ordenação operacional (`STATUS_ORDER`, `PRIORITY_ORDER`, `-criado_em`) (`GET /api/v1/pedidos/`). 🟢 | Must | HTTP 200 paginado (`PAGE_SIZE=20`); usuário cliente enxerga apenas seu `cliente_id`; usuário empresa enxerga todos. |
| RF-03 | Painel Kanban agrupado nas 6 colunas operacionais (`aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`) com suporte a filtro `?contrato=` (`GET /api/v1/pedidos/kanban/`). 🟢 | Must | HTTP 200 com objeto contendo exatamente as 6 chaves ordenadas pelo queryset; pedidos `cancelado` não aparecem nas colunas. |
| RF-04 | Consulta detalhada de pedido incluindo dados do contrato (`contrato_saldo`), lista completa de anexos com status/URL do Google Drive, lista completa de ciclos e metadados do autor (`GET /api/v1/pedidos/{id}/`). 🟢 | Must | HTTP 200 com `PedidoDetailSerializer` para usuário autorizado; HTTP 404 para pedido de outro cliente. |
| RF-05 | Atualização (`PUT`/`PATCH`) e exclusão (`DELETE`) de pedidos respeitando o escopo de visibilidade do `get_queryset` (`PedidoViewSet`). 🟢 | Should | HTTP 200 na atualização de campos mutáveis (`contrato`, `assunto`, `descricao`, `prioridade`); HTTP 204 na exclusão (com cascata em `AnexoPedido` e `Ciclo`). |
| RF-06 | Adição incremental de novos anexos a um pedido existente respeitando o teto acumulado de 10 arquivos (`POST /api/v1/pedidos/{id}/adicionar_anexos/`). 🟢 | Must | HTTP 201 com lista de `AnexoPedidoSerializer`; HTTP 400 se nenhum arquivo for enviado, se `total_atual + novos > 10` ou se arquivo violar `validar_arquivo_anexo`. |
| RF-07 | Recálculo e persistência automática de `Pedido.status` sempre que houver alteração em ciclos vinculados (`PedidoService.sincronizar_status_pedido`). 🟢 | Must | `pedido.status` atualizado deterministicamente conforme precedência dos ciclos e `atualizado_em` renovado apenas quando houver mudança. |
| RF-08 | Cálculo de hash `SHA-256`, armazenamento local determinístico, espelhamento assíncrono no Google Drive e expurgo em cascata ao excluir anexo (`post_save` / `post_delete`). 🟢 | Must | Arquivo gravado em `clientes/{cliente_id}/pedidos/{pedido_id}/{ano}/...`, `hash_sha256` preenchido, `RegistroSincronizacaoDrive` criado/atualizado e arquivo remoto/local removido no delete. |
| RF-09 | Diagnóstico do estado de sincronização dos anexos do pedido com o Google Drive (`GET /api/v1/pedidos/{id}/status_storage/`). 🟢 | Should | HTTP 200 retornando `status_geral` (`sincronizado`, `pendente` ou `erro`), `pasta_drive_url`, `total_anexos` e `arquivos`. |
| RF-10 | Disparo manual de re-sincronização de storage para a pasta do cliente e anexos do pedido (`POST /api/v1/pedidos/{id}/sincronizar_storage/`). 🟢 | Could | HTTP 200 executando `obter_ou_criar_pasta_cliente` e `_executar_sincronizacao_em_thread` para registros existentes, retornando payload atualizado de `status_storage`. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Autenticação obrigatória em todas as rotas da API de pedidos (`IsAuthenticated` padrão global no DRF) | `backend/config/settings.py:190-192` | 🟢 |
| Segurança | Isolamento multi-tenant de dados por `user.cliente_id` para usuários não-empresa em todas as ações do `PedidoViewSet` | `backend/apps/pedidos/views.py:130-140` | 🟢 |
| Segurança | Bloqueio estrito de executáveis (14 extensões proibidas), whitelist de 25 extensões e sanitização de nomes de arquivo no upload | `backend/apps/core/validators.py:9-62`, `backend/apps/core/storage/paths.py:7-16` | 🟢 |
| Segurança / Integridade | Proteção contra exaustão de disco/upload limitando anexos a 25 MB por arquivo e 10 arquivos por pedido | `backend/apps/core/validators.py:5, 58-62`, `backend/apps/pedidos/services.py:57-59, 101-105` | 🟢 |
| Integridade | Atomicidade transacional nas operações de criação de pedido, adição de anexos e sincronização de status (`@transaction.atomic`) | `backend/apps/pedidos/services.py:43, 96, 120` | 🟢 |
| Integridade | Integridade referencial protegida com `on_delete=models.PROTECT` em `cliente` e `contrato`, impedindo exclusão acidental de cliente/contrato com pedidos | `backend/apps/pedidos/models.py:31-42` | 🟢 |
| Integridade | Verificação criptográfica de anexos por `SHA-256` calculado em streaming com chunks de 64 KB | `backend/apps/pedidos/models.py:99-101`, `backend/apps/core/storage/paths.py:58-85` | 🟢 |
| Performance | Redução de consultas na listagem/detalhe via `select_related("cliente", "contrato", "criado_por")` e `prefetch_related("ciclos", "anexos")` | `backend/apps/pedidos/views.py:32` | 🟢 |
| Performance | Paginação padrão DRF de 20 itens por página em `GET /api/v1/pedidos/` (não aplicada à action `/kanban/`) | `backend/config/settings.py:194-195`, `backend/apps/pedidos/views.py:142-158` | 🟢 |
| Disponibilidade / Resiliência | Desacoplamento fail-open na notificação de criação (`try/except` com log) e no espelhamento assíncrono ao Google Drive sem bloquear a persistência local | `backend/apps/pedidos/services.py:88-92`, `backend/apps/pedidos/models.py:104-114` | 🟢 |
| Auditoria / Rastreabilidade | Registro temporal automático (`criado_em`, `atualizado_em`), autoria em `Pedido`/`AnexoPedido` e evento `PEDIDO_CRIADO` na timeline | `backend/apps/pedidos/models.py:29, 59-65, 76, 82`, `backend/apps/notificacoes/services.py:61-69` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Abertura de pedido com sucesso e geração de protocolo
Dado que existe um usuário autenticado vinculado ao Cliente A e um Contrato ativo
Quando ele envia POST /api/v1/pedidos/ com contrato, assunto, descrição, prioridade "alta" e 2 arquivos PDF válidos (menores que 25 MB)
Então a API responde HTTP 201 com o protocolo no formato "OSYYYYMMNNNN"
E o pedido é criado com status "aberto", cliente igual ao do usuário e 2 registros AnexoPedido com hash SHA-256 calculado
E o evento PEDIDO_CRIADO é registrado na timeline sem impedir o retorno em eventual falha de envio de e-mail.

# Cenário 2: Rejeição por excesso de anexos ou arquivo inválido
Dado que um usuário autenticado tenta abrir um pedido enviando 11 arquivos ou um arquivo ".exe" ou um arquivo de 26 MB
Quando envia POST /api/v1/pedidos/
Então a API responde HTTP 400 com mensagem descritiva do limite ou bloqueio de segurança
E nenhum registro de Pedido ou AnexoPedido é persistido no banco (rollback atômico).

# Cenário 3: Adição incremental de anexos respeitando teto de 10
Dado que um pedido já possui 8 anexos vinculados
Quando o usuário envia POST /api/v1/pedidos/{id}/adicionar_anexos/ com 3 arquivos válidos
Então a API responde HTTP 400 informando que o pedido já possui 8 anexo(s) e ultrapassaria o limite máximo de 10
E os 8 anexos originais permanecem inalterados.

# Cenário 4: Isolamento multi-tenant na listagem e no Kanban
Dado que existem pedidos do Cliente A e do Cliente B no banco de dados
Quando um usuário do Cliente A acessa GET /api/v1/pedidos/ ou GET /api/v1/pedidos/kanban/
Então apenas os pedidos pertencentes ao Cliente A são retornados, ordenados por STATUS_ORDER, PRIORITY_ORDER e -criado_em
E ao tentar acessar GET /api/v1/pedidos/{id_do_cliente_B}/ a API responde HTTP 404.

# Cenário 5: Sincronização automática de status por precedência de ciclos
Dado que um pedido possui dois ciclos: um no status "orcado" e outro no status "aguardando_aprovacao"
Quando PedidoService.sincronizar_status_pedido(pedido) é executado
Então o status do pedido é atualizado para "aguardando_aprovacao" devido à maior precedência desse estado
E quando todos os ciclos do pedido passam para "aceito", o status do pedido é atualizado para "concluido".

# Cenário 6: Diagnóstico e re-sincronização de storage
Dado que um pedido possui anexos registrados e um deles está com status "erro" em RegistroSincronizacaoDrive
Quando um usuário autorizado consulta GET /api/v1/pedidos/{id}/status_storage/
Então a resposta HTTP 200 retorna status_geral "erro" e a lista detalhada dos anexos com drive_status e drive_url
E ao chamar POST /api/v1/pedidos/{id}/sincronizar_storage/, a pasta do cliente no Drive é verificada e os anexos registrados são reprocessados.
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 (Criação de pedido, protocolo e anexos) | Must | Porta de entrada obrigatória de todas as demandas do SHM; alimenta `ciclos`, `notificacoes` e `contratos` |
| RF-07 (Sincronização automática de status por ciclos) | Must | Chamado em 9 pontos de `apps/ciclos` (`services.py` e `views.py`); garante coerência do Kanban e painéis |
| RF-02 / RF-03 / RF-04 (Listagem, Kanban e Detalhe) | Must | Base operacional diária da SPA React (dashboard Kanban e página de detalhes do pedido) |
| RF-06 / RF-08 (Adição de anexos, SHA-256 e Storage híbrido) | Must | Fluxo central de evidências com integridade forense e espelhamento no Google Drive (ADR 015) |
| RF-05 (Atualização e exclusão CRUD padrão) | Should | Suportado pelo `ModelViewSet`, porém demanda revisão de RBAC e validação contratual |
| RF-09 (Diagnóstico `status_storage`) | Should | Visibilidade operacional de sincronização com a nuvem para o usuário |
| RF-10 (Re-sincronização manual `sincronizar_storage`) | Could | Recurso de recuperação pontual sob demanda, complementar ao comando batch `sincronizar_storage_drive` |

> Prioridade inferida por frequência de chamada, posição na cadeia de dependências (`apps.ciclos`, `apps.contratos`, `apps.schedule`, `frontend`) e criticidade operacional.

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/pedidos/models.py` | `StatusPedido`, `PrioridadePedido`, `Pedido`, `AnexoPedido`, `disparar_sincronizacao_anexo_pedido`, `remover_arquivo_fisico_anexo_pedido` | 🟢 |
| `backend/apps/pedidos/services.py` | `PedidoService` (`gerar_protocolo`, `resolver_cliente_para_pedido`, `criar_pedido`, `adicionar_anexos_ao_pedido`, `sincronizar_status_pedido`) | 🟢 |
| `backend/apps/pedidos/views.py` | `STATUS_ORDER`, `PRIORITY_ORDER`, `PedidoViewSet` (`get_serializer_class`, `perform_create`, `adicionar_anexos`, `status_storage`, `sincronizar_storage`, `get_queryset`, `kanban`) | 🟢 |
| `backend/apps/pedidos/serializers.py` | `AnexoPedidoSerializer`, `PedidoListSerializer`, `PedidoDetailSerializer` | 🟢 |
| `backend/apps/pedidos/urls.py` | `DefaultRouter` (`pedidos` → `/api/v1/pedidos/`) | 🟢 |
| `backend/apps/pedidos/admin.py` | `AnexoPedidoInline`, `PedidoAdmin`, `AnexoPedidoAdmin` | 🟢 |
| `backend/apps/pedidos/apps.py` | `PedidosConfig` | 🟢 |
| `backend/apps/pedidos/migrations/0001_initial.py` | Criação inicial das tabelas `shm_pedido` e `shm_anexo_pedido` | 🟢 |
| `backend/apps/pedidos/migrations/0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more.py` | Adição de `AnexoPedido.hash_sha256`, `upload_to=caminho_anexo_pedido` e índice em `Pedido.prioridade` | 🟢 |
| `backend/apps/core/validators.py` | `validar_arquivo_anexo`, `TAMANHO_MAXIMO_ANEXO_BYTES`, `EXTENSOES_PERMITIDAS`, `EXTENSOES_PROIBIDAS` | 🟢 |
| `backend/apps/core/storage/paths.py` | `caminho_anexo_pedido`, `sanitizar_nome_arquivo`, `calcular_hash_sha256` | 🟢 |
| `backend/apps/core/storage/sync.py` | `agendar_sincronizacao_arquivo`, `agendar_expurgo_arquivo_drive`, `_executar_sincronizacao_em_thread` | 🟢 |
| `backend/apps/notificacoes/services.py` | `NotificacaoService.notificar_novo_pedido` | 🟢 |
| `backend/apps/ciclos/services.py` e `views.py` | Chamadores de `PedidoService.sincronizar_status_pedido` e vínculo M2M `AnexoPedido` | 🟢 |
| `backend/config/urls.py` e `backend/config/settings.py` | Montagem `/api/v1/pedidos/`, registro `apps.pedidos` e configurações DRF (`IsAuthenticated`, `PAGE_SIZE=20`) | 🟢 |
