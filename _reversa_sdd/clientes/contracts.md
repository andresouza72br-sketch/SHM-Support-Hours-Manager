# Módulo `clientes` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/clientes/` (`backend/config/urls.py:35`, `backend/apps/clientes/urls.py:1-11`) 🟢
- **Autenticação padrão:** Header `Authorization: Bearer <access_token>` (exceto rotas públicas `/aprovacao/<uuid:token>/` e `/aceite/<uuid:token>/`, que usam `authentication_classes = []`) 🟢
- **Parsers aceitos no `ClienteViewSet`:** `multipart/form-data`, `application/x-www-form-urlencoded`, `application/json` (`views.py:38`) 🟢
- **Paginação na listagem:** Padrão DRF (`PAGE_SIZE = 20` na listagem raiz `/api/v1/clientes/`, sem paginação na listagem `/usuarios/`) (`settings.py:195`, `views.py:288-290`) 🟢

---

## 2. Endpoints HTTP — Gestão de Clientes

### 2.1 `GET /api/v1/clientes/` e `POST /api/v1/clientes/`
Listagem multi-tenant e criação de clientes PJ/PF com disparo automático de Magic Link de aprovação (7 dias) (`ClienteViewSet`, `views.py:35-43, 169-185, 204-210`). 🟢

- **Permissão:**
  - `GET`: `IsAuthenticated` (`is_empresa` vê todos; usuário cliente vê apenas `id = user.cliente_id`) 🟢
  - `POST`: `IsEmpresaAdmin` 🟢
- **`POST` Request (`ClienteSerializer`, `serializers.py:59-85`):**
  ```json
  {
    "tipo": "PJ | PF (default: PJ)",
    "razao_social": "string (obrigatória para PJ)",
    "nome_fantasia": "string | null",
    "cnpj": "string (obrigatório para PJ, validado em módulo 11)",
    "inscricao_estadual": "string | null",
    "inscricao_municipal": "string | null",
    "ramo_atividade": "string | null",
    "nome_completo": "string (obrigatório para PF)",
    "cpf": "string (obrigatório para PF, validado em módulo 11)",
    "rg": "string | null",
    "data_nascimento": "YYYY-MM-DD | null",
    "email_contato": "string (obrigatório, email)",
    "telefone": "string | null",
    "celular_whatsapp": "string | null",
    "pessoa_contato": "string | null",
    "cargo_contato": "string | null",
    "site_url": "string | null",
    "cep": "string | null",
    "logradouro": "string | null",
    "numero": "string | null",
    "complemento": "string | null",
    "bairro": "string | null",
    "cidade": "string | null",
    "estado": "string(2) | null",
    "pais": "string (default: Brasil)",
    "logo": "file (opcional, multipart)",
    "cor_primaria_hex": "string(7) | null",
    "emails_notificacao_padrao": ["string"],
    "status": "pendente_aprovacao | ativo | suspenso | inativo (default: pendente_aprovacao)",
    "motivo_bloqueio": "string | null",
    "observacoes_internas": "string | null",
    "email_google_drive": "string | null"
  }
  ```
- **Response `200 OK` (`GET`) / `201 Created` (`POST`) — Objeto `ClienteSerializer`:**
  ```json
  {
    "id": 1,
    "display_name": "Acme Corp",
    "logo_url": "http://localhost:8000/media/clientes/logos/acme.png",
    "status_display": "Pendente de Aprovação",
    "total_contratos": 0,
    "contratos_ativos": 0,
    "total_usuarios": 2,
    "saldo_total_horas": 0.0,
    "aceite_token": "uuid-do-ultimo-link | null",
    "aceite_expira_em": "2026-12-22T18:00:00+00:00 | null",
    "aceite_usado": false,
    "tipo": "PJ",
    "razao_social": "Acme Soluções Corporativas Ltda",
    "nome_fantasia": "Acme Corp",
    "cnpj": "11222333000181",
    "email_contato": "contato@acme.com.br",
    "status": "pendente_aprovacao",
    "email_verificado": false,
    "email_verificado_em": null,
    "aprovado_em": null,
    "aprovado_por_nome": null,
    "aprovado_por_email": null,
    "aprovado_ip": null,
    "aprovado_user_agent": null,
    "email_google_drive": null,
    "gdrive_folder_id": null,
    "gdrive_folder_url": null,
    "gdrive_shared_at": null,
    "criado_em": "2026-12-15T18:00:00+00:00",
    "atualizado_em": "2026-12-15T18:00:00+00:00"
  }
  ```
- **Erros:** `400 Bad Request` (CNPJ/CPF inválido ou campos obrigatórios PJ/PF ausentes), `401 Unauthorized`, `403 Forbidden` (`POST` sem `IsEmpresaAdmin`). 🟢

---

### 2.2 `GET / PUT / PATCH /api/v1/clientes/{id}/`
Consulta e atualização administrativa completa ou parcial do cliente (`views.py:40-43, 187-202`). 🟢

- **Permissão:** `GET` → `IsAuthenticated` (escopo tenant); `PUT`/`PATCH` → `IsEmpresaAdmin`. 🟢
- **Efeito colateral em `PUT`/`PATCH`:** Se `email_google_drive` for preenchido e diferente do valor anterior, chama `GoogleDriveStorageService.trocar_email_compartilhamento(cliente, email_novo)` em bloco `try/except` (`views.py:187-202`). 🟢
- **Erros:** `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`. 🟢

---

### 2.3 `DELETE /api/v1/clientes/{id}/` e `DELETE / POST /api/v1/clientes/{id}/excluir/`
Exclusão auditada do cliente com trava de integridade referencial e registro criptográfico N1 (`views.py:45-52, 143-167`, `services.py:124-233`). 🟢

- **Permissão:** `IsEmpresaAdmin` 🟢
- **Request (`application/json` ou query param `?justificativa=...`):**
  ```json
  {
    "justificativa": "string (obrigatória, mínimo 10 caracteres após trim)"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "detail": "Cliente 'Zeta Tech' excluído com sucesso e registrado na auditoria forense.",
    "cliente_nome": "Zeta Tech",
    "justificativa": "Cadastro duplicado por engano durante homologação de proposta."
  }
  ```
- **Erros:**
  - `400 Bad Request`: cliente possui contratos vinculados (`{"detail": "Não é possível excluir..."}`), possui pedidos vinculados (`{"detail": "..."}`), ou `justificativa` ausente/menor que 10 caracteres (`{"justificativa": "A justificativa de exclusão é obrigatória e deve conter no mínimo 10 caracteres."}`). 🟢
  - `403 Forbidden` / `404 Not Found` / `500 Internal Server Error` (caso `ForensicAuditService` falhe, revertendo a transação). 🟢

---

### 2.4 `POST /api/v1/clientes/{id}/reenviar_aprovacao/`
Reenvia o Magic Link de aprovação cadastral (7 dias) para `cliente.email_contato` (`views.py:212-230`, `services.py:236-253`). 🟢

- **Permissão:** `IsEmpresaAdmin` 🟢
- **Request:** Corpo vazio (`{}`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Magic link de aprovação e validação de e-mail (validade de 7 dias até 22/12/2026 às 18:00) enviado com sucesso para 'contato@acme.com.br'!",
    "token": "uuid-do-aceite-link",
    "expira_em": "2026-12-22T18:00:00+00:00",
    "email_enviado": true
  }
  ```
- **Erros:** `400 Bad Request` quando `email_enviado` é `False` (`{"detail": "Não foi possível enviar o e-mail de aprovação..."}`), `403 Forbidden`, `404 Not Found`. 🟢

---

### 2.5 `POST / PATCH /api/v1/clientes/{id}/atualizar_perfil/`
Autoatendimento de dados cadastrais, lista de notificações e upload de logo (`views.py:241-273`). 🟢

- **Permissão:** `is_empresa`, `is_superuser` ou `CLIENTE_GERENTE` do próprio cliente (`_check_cliente_gerente_access`) 🟢
- **Request (`multipart/form-data` ou `application/json`):**
  - Campos de texto aceitos: `nome_fantasia`, `email_contato`, `telefone`, `celular_whatsapp`, `pessoa_contato`, `cargo_contato`, `site_url`, `cep`, `logradouro`, `numero`, `complemento`, `bairro`, `cidade`, `estado`, `cor_primaria_hex` (`views.py:247-254`). 🟢
  - Campo JSON: `emails_notificacao_padrao` (apenas aplicado se `isinstance(emails, list)`). 🟢
  - Arquivo (`request.FILES["logo"]`): imagem até `5 * 1024 * 1024` bytes (5 MB). 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Informações da empresa atualizadas com sucesso!",
    "cliente": { "...ClienteSerializer..." }
  }
  ```
- **Erros:** `400 Bad Request` (`{"logo": "A imagem da logo não pode exceder 5MB."}`), `403 Forbidden`, `404 Not Found`. 🟢

---

### 2.6 `POST /api/v1/clientes/{id}/sincronizar_drive/`
Provisiona ou sincroniza a pasta corporativa do cliente no Google Drive (`views.py:54-66`). 🟢

- **Permissão:** `IsAuthenticated` (escopo tenant de `get_queryset`) 🟢
- **Response `200 OK`:**
  ```json
  {
    "sucesso": true,
    "gdrive_folder_id": "string | null",
    "gdrive_folder_url": "https://drive.google.com/drive/folders/...",
    "email_compartilhado": "drive@acme.com.br",
    "mensagem": "Pasta corporativa do cliente criada e compartilhada com sucesso no Google Drive."
  }
  ```

---

### 2.7 `POST /api/v1/clientes/{id}/trocar_email_drive/`
Rotaciona a conta Google com permissão de leitura na pasta do Drive, grava `ClienteAuditLog(ALTERACAO)` e notifica administradores (`views.py:68-141`). 🟢

- **Permissão:** `_check_cliente_gerente_access` (`is_empresa`, `is_superuser` ou `CLIENTE_GERENTE` do próprio cliente) 🟢
- **Request JSON:**
  ```json
  {
    "novo_email": "novo.drive@acme.com.br",
    "justificativa": "string (opcional; default: 'Troca de conta Google para acesso aos anexos do Drive.')"
  }
  ```
  *(Aceita alternativamente a chave `email_google_drive` no lugar de `novo_email` — `views.py:73`.)* 🟢
- **Response `200 OK`:**
  ```json
  {
    "sucesso": true,
    "mensagem": "Acesso à pasta corporativa do Google Drive transferido com sucesso para 'novo.drive@acme.com.br'.",
    "detalhes": { "sucesso": true, "..." : "..." }
  }
  ```
- **Erros:**
  - `400 Bad Request`: `{"novo_email": "Endereço de e-mail Google inválido ou não informado."}` (quando ausente ou sem `@`) ou `{"sucesso": false, "erro": "..."}` quando `trocar_email_compartilhamento` retorna `sucesso=False`. 🟢
  - `403 Forbidden` / `404 Not Found`. 🟢

---

## 3. Endpoints HTTP — Gestão de Colaboradores (`/usuarios/`)

### 3.1 `GET / POST /api/v1/clientes/{id}/usuarios/`
Lista colaboradores do cliente ou provisiona novo colaborador com senha aleatória e convite sem senha de 48h (`views.py:278-318`, `services.py:257-309`). 🟢

- **Permissão:**
  - `GET`: `request.user.is_empresa or request.user.cliente_id == cliente.id` 🟢
  - `POST`: `_check_cliente_gerente_access` + bloqueio de papéis fora de `(CLIENTE_GERENTE, CLIENTE_ANALISTA)` para não-empresa 🟢
- **`GET` Response `200 OK`:** Array de `ClienteUserSerializer` ordenado por `-is_active`, `first_name`, `username`. 🟢
- **`POST` Request JSON (`ClienteUserCreateSerializer`, `serializers.py:31-45`):**
  ```json
  {
    "email": "novo.analista@acme.com.br",
    "first_name": "Juliana",
    "last_name": "Mendes",
    "role": "CLIENTE_GERENTE | CLIENTE_ANALISTA (default: CLIENTE_ANALISTA)",
    "telefone": "11988887777"
  }
  ```
- **`POST` Response `201 Created`:**
  ```json
  {
    "detail": "Usuário 'novo.analista@acme.com.br' cadastrado com sucesso! Convite de acesso disparado por e-mail.",
    "user": {
      "id": 12,
      "username": "novo_analista",
      "email": "novo.analista@acme.com.br",
      "first_name": "Juliana",
      "last_name": "Mendes",
      "avatar_url": null,
      "role": "CLIENTE_ANALISTA",
      "role_display": "Cliente — Analista",
      "telefone": "11988887777",
      "cliente": 1,
      "is_active": true,
      "can_approve_cycles": false,
      "date_joined": "2026-12-15T18:00:00+00:00",
      "last_login": null
    },
    "token": "uuid | null (exposto apenas se settings.DEBUG=True)",
    "email_enviado": true
  }
  ```
- **Erros:** `400 Bad Request` (e-mail já cadastrado case-insensitive ou `role` inválido), `403 Forbidden`, `404 Not Found`. 🟢

---

### 3.2 `PATCH / DELETE /api/v1/clientes/{id}/usuarios/{user_id}/`
Atualiza dados/papel ou desativa logicamente (`is_active=False`) um colaborador do cliente (`views.py:320-352`). 🟢

- **Permissão:** `_check_cliente_gerente_access` 🟢
- **`PATCH` Request JSON (`ClienteUserUpdateSerializer`):** subconjunto parcial de `first_name`, `last_name`, `role` (`CLIENTE_GERENTE | CLIENTE_ANALISTA`), `telefone`, `is_active`. 🟢
- **`PATCH` Response `200 OK`:** `{"detail": "Usuário '<email>' atualizado com sucesso!", "user": { ...ClienteUserSerializer... }}`. 🟢
- **`DELETE` Response `200 OK`:** `{"detail": "Acesso do usuário '<email>' desativado com sucesso."}`. 🟢
- **Erros:**
  - `400 Bad Request`: usuário não encontrado neste cliente (`{"detail": "Usuário não encontrado neste cliente."}`), tentativa de autodesativação (`DELETE` ou `PATCH` com `is_active=False`), ou `role` inválido. 🟢
  - `403 Forbidden` / `404 Not Found` (quando o cliente `{id}` não pertence ao escopo do operador). 🟢

---

### 3.3 `POST /api/v1/clientes/{id}/usuarios/{user_id}/reenviar_convite/`
Gera novo `PasswordlessLoginToken` de 48 horas e reenvia o e-mail de convite (`views.py:354-374`, `services.py:312-329`). 🟢

- **Permissão:** `_check_cliente_gerente_access` 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Novo link de acesso de 48 horas reenviado para 'analista@acme.com.br'!",
    "token": "uuid | null (apenas se DEBUG=True)",
    "email_enviado": true
  }
  ```
- **Erros:** `400 Bad Request` (usuário não pertence ao cliente), `403 Forbidden`, `404 Not Found`. 🟢

---

### 3.4 `POST /api/v1/clientes/{id}/usuarios/{user_id}/alternar_status/`
Alterna `is_active` do colaborador (`True` ↔ `False`), bloqueando auto-bloqueio (`views.py:376-396`). 🟢

- **Permissão:** `_check_cliente_gerente_access` 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Usuário 'analista@acme.com.br' bloqueado / desativado com sucesso!",
    "is_active": false,
    "user": { "...ClienteUserSerializer..." }
  }
  ```
- **Erros:** `400 Bad Request` (usuário não pertence ao cliente ou `target_user.id == request.user.id`), `403 Forbidden`, `404 Not Found`. 🟢

---

## 4. Endpoints Públicos — Aceite Cadastral

### 4.1 `GET /api/v1/clientes/aprovacao/<uuid:token>/` e `GET /api/v1/clientes/aceite/<uuid:token>/`
Consulta os dados do cliente vinculado ao Magic Link de aprovação (`AceiteClienteView.get`, `views.py:407-426`, `urls.py:9-10`). 🟢

- **Autenticação/Permissão:** `authentication_classes = []`, `permission_classes = [AllowAny]` 🟢
- **Response `200 OK`:**
  ```json
  {
    "cliente": { "...ClienteAprovacaoDetailSerializer..." },
    "expirado": false,
    "expira_em": "2026-12-22T18:00:00+00:00",
    "usado": false,
    "usado_em": null,
    "email_verificado": false
  }
  ```
- **Erros:** `404 Not Found` (`{"detail": "Link de aprovação não encontrado ou inválido."}`). 🟢

---

### 4.2 `POST /api/v1/clientes/aprovacao/<uuid:token>/` e `POST /api/v1/clientes/aceite/<uuid:token>/`
Formaliza a aprovação cadastral e verificação automática de e-mail (`AceiteClienteView.post`, `views.py:428-451`, `services.py:23-120`). 🟢

- **Autenticação/Permissão:** `authentication_classes = []`, `permission_classes = [AllowAny]` 🟢
- **Request:** Corpo vazio (`{}`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Cadastro de 'Omega Tech' aprovado com sucesso! O e-mail 'contato@omegatech.com.br' foi validado automaticamente e a conta está ativa.",
    "cliente": { "...ClienteAprovacaoDetailSerializer..." },
    "data_aprovacao": "2026-12-15T18:05:00+00:00",
    "email_verificado": true,
    "ip_origem": "127.0.0.1"
  }
  ```
- **Erros:**
  - `404 Not Found`: `{"detail": "Link de aprovação não encontrado ou inválido."}`. 🟢
  - `409 Conflict`: `{"detail": "Este cadastro já teve sua aprovação e validação formalizadas em DD/MM/YYYY às HH:MM."}`. 🟢
  - `410 Gone`: `{"detail": "O prazo de 7 dias para aprovação deste cadastro expirou em DD/MM/YYYY às HH:MM."}`. 🟢

---

## 5. Contratos de Integração Interna e Externa

| Integração | Direção | Contrato / Operação | Resiliência / Política | Evidência |
|------------|---------|---------------------|------------------------|-----------|
| `NotificacaoConfigService` (aprovação e convite) | Saída (interno) | `obter_configuracao("CLIENTE_APROVACAO_CADASTRO")` / `obter_configuracao("CLIENTE_CONVITE_USUARIO")` | Se `ativo_email=False`, suprime envio e retorna `True` | `email_service.py:104-108, 238-242` 🟢 |
| `NotificacaoConfigService` + `NotificacaoService` (aceite confirmado) | Saída (interno) | `resolver_destinatarios_evento("CLIENTE_CADASTRO_CONFIRMADO", cliente=cliente)` + `Notification.objects.bulk_create` + `_enviar_email` | Fail-open: exceção gera `logger.warning` sem reverter aceite | `services.py:80-118` 🟢 |
| `ForensicAuditService` (exclusão) | Saída (interno) | `registrar_evento("CLIENTE_EXCLUSAO", NivelRelevanciaAudit.N1, particao=f"cliente:{cliente_id}", dados_payload={...})` | Fail-closed: exceção aborta transação `@transaction.atomic` | `services.py:184-210` 🟢 |
| `GoogleDriveStorageService` | Saída (SDK/Drive) | `obter_ou_criar_pasta_cliente(cliente)` e `trocar_email_compartilhamento(cliente, novo_email)` | Em `perform_update`, exceção é capturada com warning; em `trocar_email_drive`, retorno `sucesso=False` devolve HTTP 400 | `views.py:57-59, 80-88, 196-200` 🟢 |
| SMTP (`EmailMultiAlternatives`) | Saída (SMTP) | Envio multipart texto/HTML (`fail_silently=False`) com links `{FRONTEND_URL}/aceite-cliente/{token}` (7d) e `{FRONTEND_URL}/magic-link/{token}` (48h) | Exceções capturadas retornam `False` e são logadas | `email_service.py:18, 116-128, 133, 258-270` 🟢 |
