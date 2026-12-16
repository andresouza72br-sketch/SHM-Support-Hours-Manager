# Módulo `notificacoes` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/notificacoes/` (`backend/config/urls.py:42`, `backend/apps/notificacoes/urls.py:4-9`). 🟢
- **Autenticação:** `Authorization: Bearer <access_token>` (`JWTAuthentication` ou `SessionAuthentication`, `backend/config/settings.py:185-192`). 🟢
- **Permissões (`backend/apps/notificacoes/views.py:7-60`):**
  - `/notificacoes/` e `/timeline/`: `IsAuthenticated` global (`settings.py:185-187`). `NotificationViewSet` filtra `usuario=request.user`; `TimelineViewSet` exige filtro multi-tenant por `pedido__cliente_id` na spec alvo (`questions.md#pergunta-10`, corrigindo `EC-NOT-01`). 🟢
  - `/configuracoes-notificacoes/`: `IsAuthenticated` + restrição estrita a `EMPRESA_ADMIN` (`questions.md#pergunta-5.2`) sem paginação truncada e sem `POST`/`DELETE` (`questions.md#pergunta-11c`). 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` (`settings.py:194-195`). **Atenção:** como existem 35 eventos em `CONFIGURACOES_PADRAO`, `GET /configuracoes-notificacoes/` retorna apenas 20 itens por página, truncando os demais na UI (`EC-NOT-03`). 🟢
- **Formato e erros:** `application/json`; exceções DRF formatadas por `custom_exception_handler` (`core/exceptions.py:9-26`). 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET / POST / PUT / PATCH / DELETE /api/v1/notificacoes/notificacoes/` e `/{id}/`
Gerencia as notificações in-app do usuário autenticado (`NotificationViewSet`, ordenação `-criado_em`). 🟢

- **Permissão:** `IsAuthenticated` (`get_queryset()` filtra `usuario=self.request.user`, `views.py:7-11`). 🟢
- **Observação de contrato (`EC-NOT-02`, Spec alvo):** No legado, por herdar `viewsets.ModelViewSet` com `NotificationSerializer`, `POST`/`PUT`/`PATCH` permaneciam ativos com `usuario` gravável. **Spec alvo validada (`_reversa_sdd/questions.md#pergunta-10`, 2026-12-16):** `NotificationViewSet` deve ser somente leitura no CRUD, permitindo apenas `marcar_lida`, `marcar_todas_lidas` e exclusão própria. 🟢
- **Response `200 OK` — Lista Paginada (`GET /api/v1/notificacoes/notificacoes/`):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 104,
        "usuario": 8,
        "titulo": "Orçamento Apresentado: OS-2026-0042 - Orçamento (4.0h)",
        "mensagem": "Marcos Silva (Empresa) apresentou o orçamento de 4.0h...",
        "url": "/pedidos/15?ciclo=28",
        "lida": false,
        "criado_em": "2026-12-16T00:30:00-03:00",
        "atualizado_em": "2026-12-16T00:30:00-03:00"
      }
    ]
  }
  ```
- **Erros:** `400 Bad Request`, `401 Unauthorized`, `404 Not Found` (ID inexistente ou pertencente a outro usuário). 🟢

---

### 2.2 `POST /api/v1/notificacoes/notificacoes/{id}/marcar_lida/`
Marca uma notificação específica do usuário autenticado como lida (`lida=True`) (`views.py:13-18`). 🟢

- **Permissão:** `IsAuthenticated` (`usuario=request.user`). 🟢
- **Request:** Corpo vazio. 🟢
- **Response `200 OK`:**
  ```json
  {
    "status": "lida"
  }
  ```
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.3 `POST /api/v1/notificacoes/notificacoes/marcar_todas_lidas/`
Marca todas as notificações não lidas do usuário autenticado como lidas em lote (`views.py:20-23`). 🟢

- **Permissão:** `IsAuthenticated`. 🟢
- **Request:** Corpo vazio. 🟢
- **Response `200 OK`:**
  ```json
  {
    "status": "todas_lidas"
  }
  ```
- **Erros:** `401 Unauthorized`. 🟢

---

### 2.4 `GET /api/v1/notificacoes/timeline/` e `GET /api/v1/notificacoes/timeline/{id}/`
Consulta somente-leitura da trilha cronológica de eventos (`TimelineViewSet`, ordenação `-timestamp`) (`views.py:25-34`, `serializers.py:4-10`). 🟢

- **Permissão:** `IsAuthenticated` + isolamento multi-tenant obrigatório por `pedido__cliente_id == request.user.cliente_id` quando usuário de cliente (`EC-NOT-01`, `_reversa_sdd/questions.md#pergunta-10`, 2026-12-16). 🟢
- **Query Params (`list`):**
  - `pedido`: inteiro opcional (filtra `pedido_id`). 🟢
  - `page`: inteiro opcional (`PAGE_SIZE = 20`). 🟢
- **Response `200 OK` — Lista Paginada (`GET /api/v1/notificacoes/timeline/?pedido=15`):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": 88,
        "pedido": 15,
        "ciclo": 28,
        "agendamento": null,
        "tipo": "orcamento_aprovado",
        "tipo_display": "Orçamento Aprovado",
        "descricao": "Orçamento de 4.0h aprovado por Marcelo Souza (Cliente XPTO) no Contrato CT-2026-001",
        "autor": 8,
        "autor_nome": "Marcelo Souza",
        "ip_origem": "177.12.34.56",
        "user_agent": "Mozilla/5.0 ...",
        "timestamp": "2026-12-16T00:35:00-03:00"
      }
    ]
  }
  ```
- **Erros:** `401 Unauthorized`, `404 Not Found`. 🟢

---

### 2.5 `GET / PUT / PATCH /api/v1/notificacoes/configuracoes-notificacoes/` e `/{id}/`
Lista e edita a matriz de regras de notificação (`ConfiguracaoNotificacaoViewSet`, ordenação `categoria, codigo`) (`views.py:37-78`, `serializers.py:19-53`). 🟢

- **Permissão:** `IsAuthenticated` + `is_empresa` ou `is_staff` (`views.py:53-60`). *(Nota: embora `ModelViewSet` exponha `POST`/`DELETE`, a tabela é gerenciada por seed e possui `codigo` único — ver `EC-NOT-03`.)* 🟢
- **Comportamento de `get_queryset()`:** se não houver registros na tabela, executa `NotificacaoConfigService.garantir_configuracoes_padrao()` antes de retornar (`views.py:49-51`). 🟢
- **Campos graváveis vs `read_only_fields` (`serializers.py:24-45`):**
  - Graváveis: `ativo_email`, `ativo_in_app`, `notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum`, `notificar_gestor_contrato`, `notificar_emails_cc`, `nao_enviar_autor`, `emails_adicionais` (`list[str]`). 🟢
  - Somente-leitura (`read_only_fields`): `id`, `codigo`, `categoria`, `categoria_display`, `nome`, `descricao`, `bloqueado_edicao`, `criado_em`, `atualizado_em`. 🟢
- **Request (`PATCH`, `application/json`):**
  ```json
  {
    "ativo_email": false,
    "notificar_cliente_comum": false,
    "nao_enviar_autor": true,
    "emails_adicionais": ["auditoria@cliente.com.br"]
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "id": 13,
    "codigo": "PEDIDO_CRIADO",
    "categoria": "pedidos",
    "categoria_display": "Chamados e Pedidos Técnicos",
    "nome": "Novo Chamado / Pedido Aberto",
    "descricao": "Disparado na criação de um novo chamado no portal.",
    "ativo_email": false,
    "ativo_in_app": true,
    "notificar_empresa_admin": true,
    "notificar_empresa_tecnico": true,
    "notificar_cliente_gerente": true,
    "notificar_cliente_comum": false,
    "notificar_gestor_contrato": true,
    "notificar_emails_cc": true,
    "nao_enviar_autor": true,
    "emails_adicionais": ["auditoria@cliente.com.br"],
    "bloqueado_edicao": false,
    "criado_em": "2026-12-16T00:00:00-03:00",
    "atualizado_em": "2026-12-16T00:40:00-03:00"
  }
  ```
- **Erros:**
  - `400 Bad Request`: tentativa de definir `ativo_email=false` em registro com `bloqueado_edicao=true` (`{"detail": "Este evento é essencial para o funcionamento do sistema e o envio de e-mail não pode ser desativado."}`) (`views.py:64-78`, `serializers.py:48-52`). 🟢
  - `401 Unauthorized`. 🟢
  - `403 Forbidden`: `{"detail": "Acesso restrito aos administradores da plataforma SHM."}` para usuários de cliente (`views.py:55-60`). 🟢
  - `404 Not Found`. 🟢

---

### 2.6 `POST /api/v1/notificacoes/configuracoes-notificacoes/resetar-padroes/`
Restaura todos os 35 eventos de `CONFIGURACOES_PADRAO` via `update_or_create` (`views.py:80-92`). 🟢

- **Permissão:** `IsAuthenticated` + `is_empresa` ou `is_staff`. 🟢
- **Request:** Corpo vazio. 🟢
- **Response `200 OK`:**
  ```json
  {
    "status": "padroes_restaurados",
    "total": 35
  }
  ```
- **Erros:** `401 Unauthorized`, `403 Forbidden`. 🟢

---

### 2.7 `POST /api/v1/notificacoes/configuracoes-notificacoes/{id}/testar-disparo/`
Envia e-mail transacional de homologação (e opcionalmente `Notification` in-app quando `cfg.ativo_in_app=True`) para o usuário solicitante (`views.py:94-155`). 🟢

- **Permissão:** `IsAuthenticated` + `is_empresa` ou `is_staff`. 🟢
- **Request:** Corpo vazio. 🟢
- **Response `200 OK`:**
  ```json
  {
    "status": "sucesso",
    "mensagem": "E-mail de teste disparado com sucesso para admin.notif@shm.local. Notificação in-app também enviada para o seu sininho.",
    "destinatario": "admin.notif@shm.local",
    "in_app": true
  }
  ```
- **Erros:**
  - `400 Bad Request`: `{"detail": "Seu usuário não possui um endereço de e-mail válido para receber o teste."}` (`views.py:101-105`). 🟢
  - `401 Unauthorized`, `403 Forbidden`, `404 Not Found`. 🟢
  - `500 Internal Server Error`: `{"detail": "Falha ao enviar e-mail de teste: ..."}` *(Nota: falhas internas de `send()` são silenciadas por `fail_silently=True` em `_enviar_email`, ver `EC-NOT-08`.)* 🟢

---

## 3. Contratos de Serviço Interno, Template HTML e Comandos CLI

### 3.1 `NotificacaoConfigService` (`backend/apps/notificacoes/config_service.py:578-704`)
- `garantir_configuracoes_padrao() -> None`: executa `get_or_create` por `codigo` para os 35 itens de `CONFIGURACOES_PADRAO`; em registros preexistentes, sincroniza `nao_enviar_autor` caso divirja do padrão (`config_service.py:580-593`). 🟢
- `obter_configuracao(codigo: str) -> ConfiguracaoNotificacao | None`: retorna o registro de `codigo` ou cria a partir de `CONFIGURACOES_PADRAO`; retorna `None` para códigos desconhecidos (`config_service.py:596-606`). 🟢
- `resolver_destinatarios_evento(codigo, pedido=None, ciclo=None, contrato=None, cliente=None, autor=None) -> tuple[bool, bool, set[User], list[str]]`: retorna `(enviar_email, enviar_in_app, destinatarios_usuarios, emails_cc_filtrados)`, aplicando papéis ativos, `ciclo.operador`, deduplicação de CCs e exclusão de `autor` quando `nao_enviar_autor=True` (`config_service.py:609-704`). 🟢

### 3.2 `NotificacaoService` (`backend/apps/notificacoes/services.py:10-705`)
- `notificar_novo_pedido(pedido) -> None`: grava `TimelineEvent(PEDIDO_CRIADO)` e dispara `PEDIDO_CRIADO` (`Notification.bulk_create` excluindo autor + `_enviar_email` com CC) (`services.py:46-116`). 🟢
- `notificar_novo_comentario(comentario) -> None`: resolve `ciclo` (`comentario.ciclo` ou `comentario.tarefa.ciclo`), resume texto até 120 chars, consulta `COMENTARIO_CRIADO` (fallback `_obter_destinatarios_envolvidos` se `dests_cfg` vazio) e despacha in-app (excluindo autor) e e-mail (`services.py:119-180`). 🟢
- `notificar_evento_ciclo(ciclo, tipo_evento, usuario_autor=None, justificativa="", ip_origem=None, user_agent=None, token_magic_link=None) -> None`: suporta `tipo_evento` em `{"orcamento_apresentado", "orcamento_aprovado", "orcamento_rejeitado", "execucao_iniciada", "aceite_solicitado", "ciclo_aceito", "aceite_recusado", "ciclo_avaliado"}`, grava `TimelineEvent` forense (exceto `ciclo_avaliado`), gera `Notification` em lote (nunca para autor) e envia e-mail pelo `email_grupo` correspondente (`services.py:212-453`). 🟢
- `notificar_alerta_saldo(contrato, tipo_alerta: str, saldo_anterior=None, saldo_novo=None) -> None`: `tipo_alerta == "80_porcento"` usa `SALDO_ALERTA_80_PORCENTO`; demais valores usam `SALDO_ESGOTADO_OU_NEGATIVO`; aponta para `/contratos/{id}/extrato` com fallback para `contrato.gestor_email` (`services.py:456-523`). 🟢
- `notificar_expiracao_proxima(contrato, dias_restantes: int) -> None`: usa `CONTRATO_EXPIRACAO_PROXIMA`, envia in-app/e-mail com fallback `contrato.gestor_email` e registra `ContratoAuditLog(ALTERACAO)` (`services.py:527-587`). 🟢
- `enviar_email_avaliacao(ciclo, destinatario, magic_link) -> None`: consulta `AVALIACAO_ATENDIMENTO`, cria `Notification` apontando para `/pedidos/{id}?ciclo={id}` e envia e-mail com `/magic-link/{magic_link.token}` (`services.py:613-654`). 🟢
- `_extrair_emails_lista(emails_input) -> list[str]`: extrai e deduplica e-mails válidos de `list[str | dict]` ou string separada por `,`/`;` (`services.py:590-610`). 🟢
- `_enviar_email(destinatarios, assunto, mensagem_texto, url_destino=None, cta_texto=None, cc=None) -> None`: envia `EmailMultiAlternatives` com assunto `[SHM] {assunto}`, texto plano e HTML de `renderizar_email_transacional`; retorna sem enviar se `emails_destino` estiver vazio (`services.py:657-705`). 🟢

### 3.3 Template HTML e Comandos CLI
- `renderizar_email_transacional(assunto, mensagem_texto, link_final=None, cta_texto=None, rodape_texto=None) -> str` (`email_templates.py:5-51`): gera documento HTML5 completo com marca `⚡ SHM - Support Hours Manager`, botão CTA condicional e rodapé padrão de 7 dias. 🟢
- `python manage.py seed_notificacoes_config`: invoca `NotificacaoConfigService.garantir_configuracoes_padrao()` e imprime o total de registros em `ConfiguracaoNotificacao` (`seed_notificacoes_config.py:5-12`). 🟢
- `python manage.py verificar_expiracao_contratos [--dias 30 15 7] [--forcar]`: avalia contratos `ATIVO` com `data_termino` não nula, aplica idempotência diária por `ContratoAuditLog` salvo quando `--forcar` está presente e invoca `NotificacaoService.notificar_expiracao_proxima` (`verificar_expiracao_contratos.py:10-80`). 🟢

---

## 4. Contrato de Integração com Frontend (`frontend/src/api/client.ts:393-413`)
- `clientService.notificacoes`:
  - `list()` → `GET /notificacoes/notificacoes/` (normalizado com `normalizeArray<Notification>`, consumido por `Header.tsx:176-181`). 🟢
  - `marcarLida(id: number)` → `POST /notificacoes/notificacoes/${id}/marcar_lida/`. 🟢
  - `marcarTodasLidas()` → `POST /notificacoes/notificacoes/marcar_todas_lidas/`. 🟢
- `clientService.configuracoesNotificacoes`:
  - `list()` → `GET /notificacoes/configuracoes-notificacoes/` (normalizado com `normalizeArray<ConfiguracaoNotificacao>`, consumido por `ConfiguracoesNotificacoesPage.tsx:57`, sujeito a truncamento na página 1 de 20 itens — `EC-NOT-03`). 🟢
  - `update(id: number, data: Partial<ConfiguracaoNotificacao>)` → `PATCH /notificacoes/configuracoes-notificacoes/${id}/`. 🟢
  - `resetarPadroes()` → `POST /notificacoes/configuracoes-notificacoes/resetar-padroes/`. 🟢
  - `testarDisparo(id: number)` → `POST /notificacoes/configuracoes-notificacoes/${id}/testar-disparo/`. 🟢
