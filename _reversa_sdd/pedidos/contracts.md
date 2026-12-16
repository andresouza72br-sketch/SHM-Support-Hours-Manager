# Módulo `pedidos` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/pedidos/` (`backend/config/urls.py:37`, `backend/apps/pedidos/urls.py:4-7`) 🟢
- **Autenticação padrão:** Header `Authorization: Bearer <access_token>` (`IsAuthenticated` global em `backend/config/settings.py:190-192`) 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` nas listagens padrão (`GET /api/v1/pedidos/`); `GET /api/v1/pedidos/kanban/` retorna objeto agrupado **sem paginação** (`backend/config/settings.py:194-195`, `backend/apps/pedidos/views.py:142-158`) 🟢
- **Formatos aceitos:** `application/json` (UTF-8) e `multipart/form-data` (em `POST /` e `POST /{id}/adicionar_anexos/`) 🟢
- **Isolamento multi-tenant:** Aplicado em `PedidoViewSet.get_queryset()` — usuários `is_empresa` enxergam todos os registros; usuários com `cliente_id` enxergam apenas seus pedidos; demais recebem `qs.none()` (`views.py:130-140`) 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/pedidos/`
Lista pedidos visíveis ao usuário autenticado, ordenados por `STATUS_ORDER` → `PRIORITY_ORDER` → `-criado_em` (`views.py:10-29, 118-140`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` 🟢
- **Query Params:**
  - `page` (`integer`, opcional) — número da página (`PAGE_SIZE = 20`). 🟢
  - `contrato` (`string` / repetível, opcional) — aceita múltiplos parâmetros (`?contrato=1&contrato=2`) ou lista separada por vírgula (`?contrato=1,2`). Tokens não numéricos são ignorados silenciosamente (`views.py:121-129`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 12,
        "protocolo": "OS2026120001",
        "assunto": "Erro no fechamento fiscal",
        "descricao": "Descrição detalhada da ocorrência...",
        "prioridade": "alta",
        "prioridade_display": "Alta",
        "status": "em_execucao",
        "status_display": "Em Execução",
        "cliente": 3,
        "cliente_nome": "Empresa Exemplo Ltda",
        "contrato": 5,
        "contrato_numero": "CTR-2026-005",
        "criado_em": "2026-12-15T14:20:00-03:00",
        "ciclos_resumo": [
          {
            "id": 21,
            "tipo": "Desenvolvimento / Correção",
            "status": "em_execucao",
            "status_display": "Em Execução",
            "horas_estimadas": 8.0,
            "horas_realizadas": 3.5
          }
        ]
      }
    ]
  }
  ```
- **Erros:** `401 Unauthorized` (ausência/invalidade de token JWT). 🟢

---

### 2.2 `POST /api/v1/pedidos/`
Cria um novo pedido de suporte com protocolo sequencial mensal `OSYYYYMMNNNN`, status inicial `aberto`, anexos opcionais (até 10) e notificação `PEDIDO_CRIADO` (`views.py:39-59`, `services.py:43-93`). 🟢

- **Permissão:** `IsAuthenticated` 🟢
- **Request (`application/json` ou `multipart/form-data`):**
  ```json
  {
    "contrato": 5,
    "assunto": "string (obrigatório, max 200 chars)",
    "descricao": "string (obrigatório)",
    "prioridade": "baixa | media | alta | urgente (opcional, default 'media')"
  }
  ```
  - **Campos de arquivo em `multipart/form-data`:** chave `arquivos` (preferencial) ou `anexos` (fallback) com múltiplos arquivos; máximo `10` arquivos e `25 MB` por arquivo (`views.py:44-46`, `services.py:57-61`). 🟢
- **Response `201 Created` (`PedidoDetailSerializer`):**
  ```json
  {
    "id": 15,
    "cliente_nome": "Empresa Exemplo Ltda",
    "contrato_numero": "CTR-2026-005",
    "contrato_saldo": "42.50",
    "status_display": "Aberto",
    "prioridade_display": "Alta",
    "anexos": [
      {
        "id": 8,
        "nome_original": "evidencia.pdf",
        "tamanho": 204812,
        "url": "/media/clientes/3/pedidos/15/2026/evidencia.pdf",
        "hash_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "drive_status": "pendente",
        "drive_url": null,
        "criado_em": "2026-12-15T19:00:00-03:00"
      }
    ],
    "ciclos": [],
    "criado_por_nome": "João Silva",
    "criado_por_email": "joao@cliente.com",
    "criado_por_role": "Cliente — Gerente",
    "criado_em": "2026-12-15T19:00:00-03:00",
    "atualizado_em": "2026-12-15T19:00:00-03:00",
    "protocolo": "OS2026120002",
    "assunto": "Erro no fechamento fiscal",
    "descricao": "Descrição detalhada...",
    "status": "aberto",
    "prioridade": "alta",
    "cliente": 3,
    "contrato": 5,
    "criado_por": 9
  }
  ```
- **Erros:**
  - `400 Bad Request` — campos obrigatórios ausentes, `contrato` inválido, mais de `10` arquivos, arquivo `> 25 MB` ou extensão proibida/não permitida (`{"detail": "..."}`). 🟢
  - `401 Unauthorized` — não autenticado. 🟢

---

### 2.3 `GET /api/v1/pedidos/{id}/`
Retorna os detalhes completos de um pedido, seus anexos (com status no Google Drive) e ciclos vinculados (`views.py:34-37`, `serializers.py:62-84`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` (`404` se pertencer a outro cliente) 🟢
- **Response `200 OK`:** Mesmo schema de `PedidoDetailSerializer` descrito em `2.2`, com `ciclos` serializados por `CicloSerializer` (`ciclos/serializers.py:16-32`). 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.4 `PUT / PATCH /api/v1/pedidos/{id}/`
Atualização integral (`PUT`) ou parcial (`PATCH`) de pedido via `PedidoDetailSerializer` (`views.py:34-37`, `serializers.py:74-77`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` *(spec alvo: bloqueio de `PUT`/`PATCH` em pedidos já `concluido` ou `cancelado` — nenhum papel pode mutar pedidos terminais; `questions.md#pergunta-7.3`)* 🟢
- **Campos mutáveis:** `contrato`, `assunto`, `descricao`, `prioridade`. 🟢
- **Campos somente leitura (`read_only_fields`):** `id`, `protocolo`, `status`, `cliente`, `criado_por`, `criado_em`, `atualizado_em`. 🟢
- **Response `200 OK`:** Objeto completo `PedidoDetailSerializer`. 🟢
- **Erros:** `400 Bad Request`, `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.5 `DELETE /api/v1/pedidos/{id}/`
Exclui o pedido e dispara exclusão em cascata de `AnexoPedido` (com `post_delete` expurgando arquivo físico na VPS e no Drive) e `Ciclo` (`views.py:31`, `models.py:77, 117-134`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` *(spec alvo: bloqueio de `DELETE` em pedidos `concluido` ou `cancelado` — nenhum papel pode excluir pedidos terminais; `questions.md#pergunta-7.3`)* 🟢
- **Response `204 No Content`:** Corpo vazio. 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.6 `GET /api/v1/pedidos/kanban/`
Retorna os pedidos visíveis agrupados nas 6 colunas operacionais do Kanban (`views.py:142-158`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` 🟢
- **Query Params:** `contrato` (opcional, mesmas regras de `2.1`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "aberto": [ /* PedidoListSerializer[] */ ],
    "em_orcamento": [ /* PedidoListSerializer[] */ ],
    "aguardando_aprovacao": [ /* PedidoListSerializer[] */ ],
    "em_execucao": [ /* PedidoListSerializer[] */ ],
    "aguardando_aceite": [ /* PedidoListSerializer[] */ ],
    "concluido": [ /* PedidoListSerializer[] */ ]
  }
  ```
  > Pedidos com `status == "cancelado"` são omitidos do retorno (`views.py:154-157`). 🟢
- **Erros:** `401 Unauthorized`. 🟢

---

### 2.7 `POST /api/v1/pedidos/{id}/adicionar_anexos/`
Anexa arquivos adicionais a um pedido existente, respeitando o teto acumulado de 10 anexos (`views.py:61-76`, `services.py:96-117`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` 🟢
- **Request (`multipart/form-data`):**
  - Chave `arquivos` (preferencial) ou `anexos` (fallback), contendo 1 ou mais arquivos válidos. 🟢
- **Response `201 Created`:** Array de `AnexoPedidoSerializer`:
  ```json
  [
    {
      "id": 9,
      "nome_original": "print_erro.png",
      "tamanho": 154320,
      "url": "/media/clientes/3/pedidos/15/2026/print_erro.png",
      "hash_sha256": "...",
      "drive_status": "pendente",
      "drive_url": null,
      "criado_em": "2026-12-15T19:05:00-03:00"
    }
  ]
  ```
- **Erros:**
  - `400 Bad Request` — `{"detail": "Nenhum arquivo enviado."}`, teto `> 10` anexos totais ou violação de `validar_arquivo_anexo`. 🟢
  - `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.8 `GET /api/v1/pedidos/{id}/status_storage/`
Consulta o estado consolidado de sincronização dos anexos do pedido no Google Drive (`views.py:78-96`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` 🟢
- **Response `200 OK`:**
  ```json
  {
    "status_geral": "sincronizado | pendente | erro",
    "pasta_drive_url": "https://drive.google.com/drive/folders/...",
    "total_anexos": 2,
    "arquivos": [
      {
        "id": 8,
        "nome_original": "evidencia.pdf",
        "tamanho": 204812,
        "url": "/media/clientes/3/pedidos/15/2026/evidencia.pdf",
        "hash_sha256": "...",
        "drive_status": "sincronizado",
        "drive_url": "https://drive.google.com/file/d/.../view",
        "criado_em": "2026-12-15T19:00:00-03:00"
      }
    ]
  }
  ```
  - Regra de `status_geral`: `"sincronizado"` se todos estiverem `"sincronizado"` (ou se `total_anexos == 0`); `"erro"` se houver ao menos um `"erro"`; `"pendente"` nos demais casos (`views.py:86-89`). 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.9 `POST /api/v1/pedidos/{id}/sincronizar_storage/`
Força a verificação/criação da pasta do cliente no Google Drive e executa a sincronização dos anexos que possuem `RegistroSincronizacaoDrive` (`views.py:98-116`). 🟢

- **Permissão:** `IsAuthenticated` + escopo `get_queryset` 🟢
- **Request:** Corpo vazio (`{}`). 🟢
- **Response `200 OK`:** Mesmo payload atualizado de `GET /api/v1/pedidos/{id}/status_storage/` (`return self.status_storage(request, pk)`). 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

## 3. Contratos Internos de Serviço, Signals e Validações

### 3.1 `PedidoService` (`backend/apps/pedidos/services.py`)

| Método | Contrato de Entrada | Efeito / Retorno | Exceções |
|--------|---------------------|------------------|----------|
| `gerar_protocolo()` | Sem parâmetros | Retorna string única `OS{YYYY}{MM}{NNNN}` (`timezone.localdate()`) 🟢 | — |
| `resolver_cliente_para_pedido(usuario, contrato=None)` | `User`, `Contrato \| None` | Retorna `usuario.cliente` (se `is_cliente`) ou `contrato.cliente` ou `None` 🟢 | — |
| `criar_pedido(contrato, assunto, descricao, usuario, prioridade="media", cliente=None, arquivos=None)` | `Contrato`, `str`, `str`, `User`, `str`, `Cliente \| None`, `list \| None` | `@transaction.atomic`; valida `<= 10` anexos e `validar_arquivo_anexo`, cria `Pedido(ABERTO)` e `AnexoPedido`s, dispara `notificar_novo_pedido` (fail-open) 🟢 | `ValidationError` (anexos/extensão/tamanho), `IntegrityError` se `cliente` for `None` |
| `adicionar_anexos_ao_pedido(pedido, arquivos, usuario)` | `Pedido`, `list`, `User` | `@transaction.atomic`; garante `pedido.anexos.count() + len(arquivos) <= 10`, valida e cria `AnexoPedido`s; retorna `list[AnexoPedido]` 🟢 | `ValidationError` |
| `sincronizar_status_pedido(pedido)` | `Pedido` | `@transaction.atomic`; consulta `Ciclo.objects.filter(pedido=pedido)` e atualiza `pedido.status` + `atualizado_em` se houver mudança 🟢 | — |

### 3.2 Contratos com Módulos Externos e Signals
- **Notificações (`apps.notificacoes.services.NotificacaoService.notificar_novo_pedido`):** Recebe `pedido: Pedido`, cria `TimelineEvent(tipo="pedido_criado", url="/pedidos/{pedido.id}")` e envia notificações in-app/e-mail configuradas para evento `"PEDIDO_CRIADO"` suprimindo `pedido.criado_por` (`services.py:88-92`, `notificacoes/services.py:46-81`). 🟢
- **Storage Híbrido (`apps.core.storage`):**
  - `post_save(AnexoPedido)` calcula `SHA-256` (64 KB chunks) e chama `agendar_sincronizacao_arquivo(origem_modelo="pedidos.AnexoPedido", origem_id=str(instance.id), caminho_local=..., nome_arquivo=..., tamanho_bytes=..., hash_sha256=..., cliente=...)` (`models.py:91-114`). 🟢
  - `post_delete(AnexoPedido)` busca `RegistroSincronizacaoDrive(origem_modelo="pedidos.AnexoPedido", origem_id=str(instance.id))`, chama `agendar_expurgo_arquivo_drive(reg.gdrive_file_id)` se existir e remove o arquivo físico local (`models.py:117-134`). 🟢
- **Validação de Anexos (`apps.core.validators.validar_arquivo_anexo`):**
  - `TAMANHO_MAXIMO_ANEXO_BYTES = 26_214_400` (25 MB) (`core/validators.py:5`). 🟢
  - `EXTENSOES_PROIBIDAS = {"exe", "bat", "cmd", "sh", "bin", "com", "scr", "vbs", "js", "msi", "jar", "apk", "app", "pif"}` (`core/validators.py:21-23`). 🟢
  - `EXTENSOES_PERMITIDAS = {"pdf", "docx", "doc", "xlsx", "xls", "csv", "txt", "odt", "ods", "rtf", "png", "jpg", "jpeg", "webp", "gif", "svg", "mp3", "wav", "ogg", "m4a", "zip", "rar", "7z", "tar", "gz"}` (`core/validators.py:9-18`). 🟢
