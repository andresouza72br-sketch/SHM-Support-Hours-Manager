# Módulo `ciclos` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/ciclos/` (`backend/config/urls.py:38`, `backend/apps/ciclos/urls.py:5-10`) 🟢
- **Autenticação padrão (`CicloViewSet`):** Header `Authorization: Bearer <access_token>` (`IsAuthenticated` global em `backend/config/settings.py:185-192`) 🟢
- **Rota pública anônima (`MagicLinkCicloView`):** `/api/v1/ciclos/publico/<uuid:token>/` com `authentication_classes = []` e `permission_classes = [AllowAny]` (`views.py:171-173`) 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` em `GET /api/v1/ciclos/` (`settings.py:194-195`) 🟢
- **Captura forense HTTP:** `get_client_ip(request)` (lê primeiro item de `X-Forwarded-For` ou `REMOTE_ADDR`) e `get_client_user_agent(request)` (`HTTP_USER_AGENT`) (`backend/apps/core/utils.py:1-20`) 🟢
- **Permissões customizadas (`backend/apps/core/permissions.py:10-33`):**
  - `IsEmpresaUser`: `role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")` ou `is_staff`. 🟢
  - `IsClienteGerente`: `role == "CLIENTE_GERENTE"` ou `is_superuser`; em `has_object_permission`, valida `request.user.cliente_id == obj.pedido.cliente_id` (exceto `is_superuser`). 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/ciclos/` e `GET /api/v1/ciclos/{id}/`
Lista paginada ou detalhe de ciclos (`CicloSerializer`) ordenados por `-criado_em`. *(Nota: sem filtro multi-tenant em `get_queryset()` no legado — ver `EC-CIC-02`.)* 🟢

- **Permissão:** `IsAuthenticated` 🟢
- **Response `200 OK` (`CicloSerializer`):**
  ```json
  {
    "id": 21,
    "tipo_display": "Corretiva",
    "status_display": "Aguardando Aceite",
    "operador_nome": "Operador Técnico",
    "tarefas": [],
    "avaliacao": null,
    "pedido_protocolo": "OS2026120001",
    "pedido_assunto": "Erro no fechamento fiscal",
    "cliente_id": 3,
    "cliente_nome": "Empresa Exemplo",
    "anexos_referenciados": [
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
    ],
    "criado_em": "2026-12-15T14:25:00-03:00",
    "atualizado_em": "2026-12-15T16:10:00-03:00",
    "tipo": "corretiva",
    "contexto": "Ajuste de query no fechamento",
    "status": "aguardando_aceite",
    "horas_estimadas": "10.00",
    "horas_realizadas": "8.00",
    "apresentado_em": "2026-12-15T14:30:00-03:00",
    "aprovado_em": "2026-12-15T14:40:00-03:00",
    "aceito_em": null,
    "token_acesso": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "aprovado_ip": "177.10.20.30",
    "aprovado_user_agent": "Mozilla/5.0...",
    "aprovado_metodo": "MAGIC_LINK",
    "aceito_ip": null,
    "aceito_user_agent": null,
    "aceito_metodo": "APP",
    "pedido": 12,
    "operador": 2,
    "aprovado_por": null,
    "aceito_por": null,
    "anexos_pedido": [8]
  }
  ```

---

### 2.2 `POST /api/v1/ciclos/`, `PUT/PATCH /api/v1/ciclos/{id}/` e `DELETE /api/v1/ciclos/{id}/`
Criação, atualização e remoção de ciclos via `ModelViewSet` (`views.py:15-23`, `serializers.py:16-45`). 🟢

- **Permissão:** `IsAuthenticated` 🟢
- **Request `POST /api/v1/ciclos/` (`application/json`):**
  ```json
  {
    "pedido": 12,
    "tipo": "corretiva",
    "contexto": "Análise e correção de relatório",
    "operador": 2,
    "horas_estimadas": "4.00",
    "anexos_pedido_ids": [8, 9]
  }
  ```
  - `perform_create` usa `validated_data.get("operador") or request.user` e chama `PedidoService.sincronizar_status_pedido(ciclo.pedido)` (`views.py:19-23`). 🟢
  - `anexos_pedido_ids` (`write_only`) vincula apenas `AnexoPedido` pertencentes a `ciclo.pedido` (`serializers.py:38-45`). 🟢
- **Responses:** `201 Created` (`POST`), `200 OK` (`PUT`/`PATCH`), `204 No Content` (`DELETE`), `400 Bad Request`, `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.3 `POST /api/v1/ciclos/{id}/referenciar_anexo/` e `POST /api/v1/ciclos/{id}/desvincular_anexo/`
Gerencia a associação M2M `shm_ciclo_anexos_pedido` entre o ciclo e anexos do mesmo pedido (`views.py:25-70`). 🟢

- **Permissão:** `IsEmpresaUser` 🟢
- **Request (`application/json`):**
  ```json
  {
    "anexo_id": 8
  }
  ```
- **Response `200 OK` (`referenciar_anexo`):**
  ```json
  {
    "detail": "Anexo referenciado ao ciclo com sucesso.",
    "ciclo_id": 21,
    "anexo_id": 8,
    "total_referenciados": 1
  }
  ```
- **Response `200 OK` (`desvincular_anexo`):**
  ```json
  {
    "detail": "Referência do anexo desvinculada do ciclo com sucesso.",
    "ciclo_id": 21,
    "anexo_id": 8
  }
  ```
- **Erros:** `400 Bad Request` (`anexo_id` ausente ou anexo pertence a outro pedido em `referenciar_anexo`), `401 Unauthorized`, `403 Forbidden`, `404 Not Found` (ciclo ou anexo inexistente). 🟢

---

### 2.4 `POST /api/v1/ciclos/{id}/apresentar_orcamento/`
Define `horas_estimadas > 0`, muda status para `aguardando_aprovacao`, gera `CicloMagicLink(APROVACAO_ORCAMENTO)` (7 dias) e notifica o cliente (`views.py:72-77`, `services.py:49-72`). 🟢

- **Permissão:** `IsEmpresaUser` 🟢
- **Request:** `{"horas_estimadas": 10.0}` (default `0` se omitido). 🟢
- **Response `200 OK`:** `CicloSerializer` completo. 🟢
- **Erros:** `401`, `403`, `404` (*nota: `ValidationError` para `horas <= 0` ou `InvalidOperation` não são capturados na view — `EC-CIC-01`*). 🟢

---

### 2.5 `POST /api/v1/ciclos/{id}/aprovar/` e `POST /api/v1/ciclos/{id}/rejeitar/`
Ações do gerente do cliente sobre orçamento apresentado (`views.py:79-94`, `services.py:76-134`). 🟢

- **Permissão:** `IsClienteGerente` (com `has_object_permission` por `cliente_id`) 🟢
- **Request `aprovar`:** `{}` (captura IP, User-Agent e grava `aprovado_metodo="APP"` sem debitar saldo). 🟢
- **Request `rejeitar`:** `{"justificativa": "Escopo precisa de detalhamento da etapa 2"}` (`justificativa` obrigatória). 🟢
- **Response `200 OK`:** `CicloSerializer` atualizado (`status="aprovado"` ou `status="orcado"` com `apresentado_em=null`). 🟢

---

### 2.6 `POST /api/v1/ciclos/{id}/iniciar_execucao/` e `POST /api/v1/ciclos/{id}/solicitar_aceite/`
Transições operacionais da empresa durante a execução (`views.py:96-106`, `services.py:138-171`). 🟢

- **Permissão:** `IsEmpresaUser` 🟢
- **Request:** `{}` 🟢
- **Response `200 OK`:** `CicloSerializer` (`status="em_execucao"` ou `status="aguardando_aceite"` com emissão de `CicloMagicLink(ACEITE_CICLO)` válido por 7 dias). 🟢

---

### 2.7 `POST /api/v1/ciclos/{id}/reenviar_magic_link/`
Gera novo `CicloMagicLink` de 7 dias e redispara e-mail/notificação quando o ciclo está em `aguardando_aprovacao` ou `aguardando_aceite` (`views.py:108-120`, `services.py:175-211`). 🟢

- **Permissão:** `IsEmpresaUser` 🟢
- **Request:** `{}` 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Magic link de aguardando aprovação reenviado com sucesso por e-mail.",
    "magic_link_token": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
    "expira_em": "2026-12-22T19:00:00-03:00",
    "ciclo": { "...": "CicloSerializer" }
  }
  ```
- **Erros:** `401`, `403`, `404` *(nota: `except ValidationError` em `views.py:119` dispara `NameError` 500 por falta de import quando status é inválido — `EC-CIC-01`)*. 🟢

---

### 2.8 `POST /api/v1/ciclos/{id}/aceitar/` e `POST /api/v1/ciclos/{id}/recusar/`
Ações do gerente do cliente na entrega final do ciclo (`views.py:122-148`, `services.py:240-392`). 🟢

- **Permissão:** `IsClienteGerente` (com `has_object_permission` por `cliente_id`) 🟢
- **Request `aceitar`:**
  ```json
  {
    "justificativa_excedente": "Obrigatório apenas se horas_realizadas > horas_estimadas * 1.30"
  }
  ```
- **Request `recusar`:**
  ```json
  {
    "justificativa": "Motivo técnico da recusa do aceite"
  }
  ```
- **Response `200 OK`:** `CicloSerializer` (`status="aceito"` com débito em `SaldoService` e link de avaliação, ou `status="em_execucao"` em `recusar`). 🟢
- **Erros:** `401`, `403`, `404` *(nota: em `aceitar`, `except ValidationError` em `views.py:138` dispara `NameError` 500 por falta de import — `EC-CIC-01`)*. 🟢

---

### 2.9 `POST /api/v1/ciclos/{id}/avaliar/`
Cria ou atualiza a avaliação CSAT (`AvaliacaoCiclo`) de um ciclo `aceito` (`views.py:150-168`, `services.py:396-483`). 🟢

- **Permissão:** `IsClienteGerente` (com `has_object_permission` por `cliente_id`) 🟢
- **Request:**
  ```json
  {
    "nota": 5,
    "comentario": "Atendimento ágil e assertivo."
  }
  ```
- **Response `200 OK` (`AvaliacaoCicloSerializer`):**
  ```json
  {
    "id": 4,
    "ciclo": 21,
    "avaliador": 9,
    "avaliador_nome": "João Silva",
    "avaliador_empresa": "Empresa Exemplo",
    "nota": 5,
    "comentario": "Atendimento ágil e assertivo.",
    "criado_em": "2026-12-15T19:15:00-03:00"
  }
  ```
- **Erros:** `400 Bad Request` (ciclo não `aceito`, nota fora de `1..5` ou sem avaliador determinável), `401`, `403`, `404`. 🟢

---

### 2.10 `GET /api/v1/ciclos/publico/<uuid:token>/` e `POST /api/v1/ciclos/publico/<uuid:token>/`
Endpoint público sem login para visualização e execução de ações via Magic Link (`views.py:171-206`, `services.py:488-695`). 🟢

- **Permissão:** `AllowAny` (`authentication_classes = []`) 🟢
- **Response `GET 200 OK`:**
  ```json
  {
    "ciclo": { "...": "CicloSerializer" },
    "pedido_protocolo": "OS2026120001",
    "pedido_assunto": "Erro no fechamento fiscal",
    "cliente_nome": "Empresa Exemplo",
    "contrato_numero": "CTR-2026-005",
    "contrato_saldo": 92.0,
    "tipo_acao": "aceite_ciclo",
    "excede_tolerancia": true,
    "limite_tolerancia": 13.0,
    "expirado": false,
    "expira_em": "2026-12-22T16:00:00-03:00",
    "usado": false,
    "usado_em": null
  }
  ```
- **Request `POST`:**
  - Aprovar: `{"acao": "aprovar"}`
  - Aceitar: `{"acao": "aceitar", "justificativa_excedente": "..."}`
  - Avaliar: `{"acao": "avaliar", "nota": 5, "comentario": "..."}`
- **Response `POST 200 OK`:**
  ```json
  {
    "detail": "Aceite final concedido com sucesso! Foram debitadas 8.0h do Contrato CTR-2026-005 da empresa Empresa Exemplo. Saldo restante: 92.0h.",
    "contrato_numero": "CTR-2026-005",
    "cliente_nome": "Empresa Exemplo",
    "usado_em": "2026-12-15T19:20:00-03:00",
    "ip_origem": "177.10.20.30",
    "metodo": "MAGIC_LINK"
  }
  ```
- **Erros:**
  - `400 Bad Request` — `acao` inválida, erro de tolerância +30% em `aceitar` ou nota/status inválido em `avaliar`. 🟢
  - `403 Forbidden` — `acao` em `["rejeitar", "recusar"]` (exclusivo via App). 🟢
  - `404 Not Found` — token não encontrado em `CicloMagicLink` nem em `Ciclo.token_acesso`. 🟢
  - `409 Conflict` — token já consumido (`magic_link.usado == True`). 🟢
  - `410 Gone` — token expirado (`timezone.now() > magic_link.expira_em`). 🟢

---

## 3. Contratos Internos de Serviço e Integrações Externas

### 3.1 `CicloService` e `CicloMagicLinkService` (`backend/apps/ciclos/services.py`)

| Método | Contrato de Entrada | Efeito / Retorno | Exceções / Erros |
|--------|---------------------|------------------|------------------|
| `CicloService.gerar_magic_link` | `ciclo`, `tipo_acao`, `expira_em=None` | Cria `CicloMagicLink` (default `+7 dias`) e atualiza `ciclo.token_acesso` 🟢 | — |
| `CicloService.criar_ciclo` | `pedido_id`, `tipo`, `contexto`, `operador`, `horas_estimadas=0` | `@transaction.atomic`; cria `Ciclo(ORCADO)` e chama `PedidoService.sincronizar_status_pedido` 🟢 | `Pedido.DoesNotExist` |
| `CicloService.apresentar_orcamento` | `ciclo`, `horas_estimadas`, `usuario=None` | `@transaction.atomic`; valida `>0`, status `AGUARDANDO_APROVACAO`, link 7d, sync pedido, notifica `"orcamento_apresentado"` 🟢 | `ValidationError` |
| `CicloService.aprovar_orcamento` | `ciclo`, `usuario=None`, `ip_origem=None`, `user_agent=None`, `metodo="APP"` | `@transaction.atomic`; status `APROVADO`, grava trilha forense sem debitar saldo, sync pedido, notifica `"orcamento_aprovado"` 🟢 | — |
| `CicloService.rejeitar_orcamento` | `ciclo`, `justificativa`, `usuario=None`, `ip_origem=None`, `user_agent=None` | `@transaction.atomic`; status `ORCADO`, `apresentado_em=None`, sync pedido, notifica `"orcamento_rejeitado"` 🟢 | `ValidationError` |
| `CicloService.iniciar_execucao` | `ciclo`, `usuario=None` | `@transaction.atomic`; status `EM_EXECUCAO`, sync pedido, notifica `"execucao_iniciada"` 🟢 | — |
| `CicloService.solicitar_aceite` | `ciclo`, `usuario=None` | `@transaction.atomic`; status `AGUARDANDO_ACEITE`, link 7d, sync pedido, notifica `"aceite_solicitado"` 🟢 | — |
| `CicloService.reenviar_magic_link` | `ciclo`, `usuario=None` | `@transaction.atomic`; renova link e redispara notificação se `AGUARDANDO_APROVACAO` ou `AGUARDANDO_ACEITE` 🟢 | `ValidationError` |
| `CicloService.validar_tolerancia_horas` | `horas_estimadas`, `horas_realizadas`, `justificativa=""` | Retorna `(excesso: bool, limite: Decimal)` usando `1.30` 🟢 | `ValidationError` |
| `CicloService.aceitar_ciclo` | `ciclo`, `usuario=None`, `ip_origem=None`, `user_agent=None`, `metodo="APP"`, `justificativa_excedente=""` | `@transaction.atomic`; valida +30%, status `ACEITO`, audita exceção, chama `SaldoService.consumir` (se `horas_realizadas > 0`), sync pedido, link avaliação, notifica `"ciclo_aceito"` + e-mail avaliação 🟢 | `ValidationError` |
| `CicloService.recusar_aceite` | `ciclo`, `justificativa`, `usuario=None`, `ip_origem=None`, `user_agent=None` | `@transaction.atomic`; status `EM_EXECUCAO`, sync pedido, notifica `"aceite_recusado"` 🟢 | `ValidationError` |
| `CicloService.registrar_avaliacao` | `ciclo`, `nota`, `comentario=""`, `usuario=None`, `ip_origem=""`, `user_agent=""`, `via_magic_link=False` | `@transaction.atomic`; `update_or_create` em `AvaliacaoCiclo`, grava `ContratoAuditLog(AVALIACAO_CICLO)`, notifica `"ciclo_avaliado"`; retorna `dict` 🟢 | — (retorna `{"sucesso": False, "codigo": ...}`) |
| `CicloMagicLinkService.resolver_magic_link` | `token: str` | Retorna `CicloMagicLink` ou `None` (com fallback em `Ciclo.token_acesso`) 🟢 | — |
| `CicloMagicLinkService.obter_dados_visualizacao` | `magic_link` | Retorna `dict` com `ciclo`, `contrato_saldo`, `excede_tolerancia`, `limite_tolerancia`, `expirado`, `usado` 🟢 | — |
| `CicloMagicLinkService.processar_acao` | `magic_link`, `acao`, `dados=None`, `usuario=None`, `ip_origem=""`, `user_agent=""` | `@transaction.atomic`; despacha ação e consome token (`usado=True`); retorna `dict` com `sucesso`, `status_code` e `payload`/`mensagem` 🟢 | — (converte `ValidationError` de `aceitar` em `400`) |

### 3.2 Contratos com Módulos Externos
- **`apps.saldo.services.SaldoService.consumir`:** Chamado em `aceitar_ciclo` quando `ciclo.horas_realizadas > 0`, com `contrato=ciclo.pedido.contrato`, `horas=ciclo.horas_realizadas`, `pedido`, `ciclo`, `autor=ciclo.aceito_por`, `ip_origem`, `user_agent`, `metodo_aprovacao=metodo` (`services.py:315-324`, `saldo/services.py:92-120`). 🟢
- **`apps.pedidos.services.PedidoService.sincronizar_status_pedido`:** Chamado em `perform_create` e em todas as transições de `CicloService` (`views.py:23`, `services.py:44, 56, 98, 120, 141, 155, 326, 378`). 🟢
- **`apps.contratos` (`ContratoAuditLog` e `ForensicAuditService`):** `ContratoAuditLog.objects.create` para `ACEITE` (excesso +30%) e `AVALIACAO_CICLO`; `ForensicAuditService.registrar_evento(tipo_evento="CICLO_ACEITE_EXCECAO_TOLERANCIA", nivel_relevancia=N1)` em bloco fail-open (`services.py:274-310, 455-463`). 🟢
- **`apps.notificacoes.services.NotificacaoService`:** `notificar_evento_ciclo(ciclo, tipo_evento, ...)` para `"orcamento_apresentado"`, `"orcamento_aprovado"`, `"orcamento_rejeitado"`, `"execucao_iniciada"`, `"aceite_solicitado"`, `"ciclo_aceito"`, `"aceite_recusado"`, `"ciclo_avaliado"`; e `enviar_email_avaliacao(ciclo, destinatario, magic_link)` (`notificacoes/services.py:326, 613`). 🟢
