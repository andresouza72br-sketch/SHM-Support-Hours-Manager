# Módulo `clientes` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/clientes/`)
Mapeados em `backend/config/urls.py:35` → `backend/apps/clientes/urls.py:5-11`. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/clientes/` | Paginação DRF (`page`) | Lista paginada `ClienteSerializer` | 200, 401 | `IsAuthenticated` (filtrado por `get_queryset`) 🟢 |
| POST | `/api/v1/clientes/` | `ClienteSerializer` (`multipart/form-data`, `application/json`) | `ClienteSerializer` | 201, 400, 401, 403 | `IsEmpresaAdmin` 🟢 |
| GET | `/api/v1/clientes/{id}/` | `id: int` | `ClienteSerializer` | 200, 401, 404 | `IsAuthenticated` (escopo tenant) 🟢 |
| PUT / PATCH | `/api/v1/clientes/{id}/` | `ClienteSerializer` (completo/parcial) | `ClienteSerializer` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| DELETE | `/api/v1/clientes/{id}/` | `{justificativa}` (body JSON ou query param) | `{detail, cliente_nome, justificativa}` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| DELETE / POST | `/api/v1/clientes/{id}/excluir/` | `{justificativa}` (body JSON ou query param) | `{detail, cliente_nome, justificativa}` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| POST | `/api/v1/clientes/{id}/sincronizar_drive/` | — | `{sucesso, gdrive_folder_id, gdrive_folder_url, email_compartilhado, mensagem}` | 200, 401, 403, 404 | `IsEmpresaAdmin` *(spec alvo — legado permitia `IsAuthenticated`; `questions.md#pergunta-3`)* 🟢 |
| POST | `/api/v1/clientes/{id}/trocar_email_drive/` | `{novo_email \| email_google_drive, justificativa?}` | `{sucesso, mensagem, detalhes}` ou `{sucesso: false, erro}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(retirado `EMPRESA_TECNICO`; `questions.md#pergunta-5`)* 🟢 |
| POST | `/api/v1/clientes/{id}/reenviar_aprovacao/` | — | `{detail, token, expira_em, email_enviado}` (`token=None` em `DEBUG=False`) | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` (`questions.md#pergunta-3`) 🟢 |
| POST / PATCH | `/api/v1/clientes/{id}/atualizar_perfil/` | Campos de perfil/contato, `emails_notificacao_padrao`, `logo` (<= 5 MB) | `{detail, cliente}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(`questions.md#pergunta-5`)* 🟢 |
| GET | `/api/v1/clientes/{id}/usuarios/` | — | Lista `ClienteUserSerializer` | 200, 401, 403, 404 | `is_empresa` ou usuário do próprio cliente 🟢 |
| POST | `/api/v1/clientes/{id}/usuarios/` | `ClienteUserCreateSerializer` | `{detail, user, token, email_enviado}` | 201, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(`questions.md#pergunta-5`)* 🟢 |
| PATCH | `/api/v1/clientes/{id}/usuarios/{user_id}/` | `ClienteUserUpdateSerializer` | `{detail, user}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(`questions.md#pergunta-5`)* 🟢 |
| DELETE | `/api/v1/clientes/{id}/usuarios/{user_id}/` | — | `{detail}` (`is_active=False`) | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(`questions.md#pergunta-5`)* 🟢 |
| POST | `/api/v1/clientes/{id}/usuarios/{user_id}/reenviar_convite/` | — | `{detail, token, email_enviado}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(`questions.md#pergunta-5`)* 🟢 |
| POST | `/api/v1/clientes/{id}/usuarios/{user_id}/alternar_status/` | — | `{detail, is_active, user}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN \| is_superuser \| CLIENTE_GERENTE` do cliente *(`questions.md#pergunta-5`)* 🟢 |
| GET | `/api/v1/clientes/aprovacao/<uuid:token>/` e `/aceite/<uuid:token>/` | `token: UUID` (path) | `{cliente, expirado, expira_em, usado, usado_em, email_verificado}` | 200, 404 | `AllowAny` (`auth=[]`) 🟢 |
| POST | `/api/v1/clientes/aprovacao/<uuid:token>/` e `/aceite/<uuid:token>/` | `token: UUID` (path) | `{detail, cliente, data_aprovacao, email_verificado, ip_origem}` | 200, 404, 409, 410 | `AllowAny` (`auth=[]`) 🟢 |

### Classes e Funções Principais

| Símbolo | Assinatura | Retorno | Observação |
|---------|-----------|---------|------------|
| `validar_cnpj` | `(cnpj: str)` | `bool` | Limpa não-dígitos, rejeita 14 dígitos repetidos e valida DV módulo 11 (`models.py:25-41`) 🟢 |
| `validar_cpf` | `(cpf: str)` | `bool` | Limpa não-dígitos, rejeita 11 dígitos repetidos e valida DV módulo 11 (`models.py:43-57`) 🟢 |
| `Cliente.display_name` | `(self)` | `str` | Retorna `nome_fantasia \|\| razao_social` (PJ) ou `nome_completo` (PF) (`models.py:117-124`) 🟢 |
| `Cliente.logo_url` | `(self)` | `str \| None` | URL da imagem `logo` se existir (`models.py:126-130`) 🟢 |
| `Cliente.clean` / `save` | `(self, *args, **kwargs)` | `None` | Exige `razao_social`+`cnpj` (PJ) ou `nome_completo`+`cpf` (PF) antes de persistir (`models.py:132-146`) 🟢 |
| `ClienteAceiteLink.is_expirado` | `(self)` | `bool` | `timezone.now() > self.data_expiracao` (`models.py:172-174`) 🟢 |
| `ClienteService.formalizar_aceite` | `(token: str, ip: str = None, user_agent: str = None)` | `tuple[Cliente \| None, ClienteAceiteLink \| None, int, str]` | `@transaction.atomic`; valida token/uso/expiração, ativa cliente e dispara notificações (`services.py:23-120`) 🟢 |
| `ClienteService.excluir_cliente` | `(cliente: Cliente, justificativa: str, usuario: User = None, ip: str = None, user_agent: str = None)` | `tuple[str, str]` | `@transaction.atomic`; valida 0 contratos, 0 pedidos, `len >= 10`, grava `ClienteAuditLog` + Forense N1 e exclui (`services.py:124-233`) 🟢 |
| `ClienteService.reenviar_aprovacao_cliente` | `(cliente: Cliente, request=None)` | `tuple[ClienteAceiteLink, bool]` | Reutiliza link válido não usado ou cria novo de 7 dias e envia e-mail (`services.py:236-253`) 🟢 |
| `ClienteService.criar_colaborador_com_convite` | `(cliente: Cliente, dados: dict, convidador: User = None)` | `tuple[User, PasswordlessLoginToken, bool]` | `@transaction.atomic`; cria `User` com senha aleatória, token 48h e envia e-mail convite (`services.py:257-309`) 🟢 |
| `ClienteService.reenviar_convite_usuario` | `(target_user: User, convidador: User = None)` | `tuple[PasswordlessLoginToken, bool]` | Emite novo token de 48h e envia e-mail de convite (`services.py:312-329`) 🟢 |
| `ClienteUsuarioEmailService` | `gerar_corpo_email_convite`, `enviar_convite_usuario`, `gerar_corpo_email_aprovacao_cliente`, `enviar_email_aprovacao_cliente` | `tuple[str, str]` / `bool` | Monta texto/HTML e envia via `EmailMultiAlternatives` respeitando `NotificacaoConfigService` (`email_service.py:10-270`) 🟢 |
| `ClienteViewSet` | `get_permissions`, `get_queryset`, `perform_create`, `perform_update`, `_executar_exclusao_cliente`, `_check_cliente_gerente_access` | `Response` / `QuerySet` / `bool` | Orquestra CRUD, isolamento multi-tenant, Drive, perfil e colaboradores (`views.py:35-396`) 🟢 |
| `AceiteClienteView` | `get(request, token)`, `post(request, token)` | `Response` | API pública (`authentication_classes=[]`, `AllowAny`) de revisão e aceite (`views.py:399-451`) 🟢 |
| Serializers | `ClienteSerializer`, `ClienteAprovacaoDetailSerializer`, `ClienteUserSerializer`, `ClienteUserCreateSerializer`, `ClienteUserUpdateSerializer` | — | Validação PF/PJ, cálculo de métricas anti-N+1 e validação de usuários (`serializers.py:6-226`) 🟢 |

## Fluxo Principal

### 1. Onboarding e Aprovação Cadastral via Magic Link (7 dias)
1. `POST /api/v1/clientes/` exige `IsEmpresaAdmin`; `ClienteSerializer.validate` checa obrigatoriedade e dígitos verificadores via `validar_cnpj` ou `validar_cpf` (`views.py:40-43`, `serializers.py:142-164`). 🟢
2. `ClienteViewSet.perform_create` salva o `Cliente` (default `status="pendente_aprovacao"`), cria `ClienteAceiteLink` com `data_expiracao = now + 7 dias` e aciona `ClienteUsuarioEmailService.enviar_email_aprovacao_cliente` (`views.py:169-185`). 🟢
3. O gestor acessa `{FRONTEND_URL}/aceite-cliente/{token}`; o frontend consulta `GET /api/v1/clientes/aprovacao/<token>/` (`AceiteClienteView.get`), recebendo `ClienteAprovacaoDetailSerializer` e flags `expirado`/`usado` (`email_service.py:133`, `views.py:407-426`). 🟢
4. Ao confirmar, `POST /api/v1/clientes/aprovacao/<token>/` extrai `ip` e `user_agent` e delega para `ClienteService.formalizar_aceite` (`views.py:428-439`). 🟢
5. Dentro de `@transaction.atomic`, `formalizar_aceite` valida existência (`404`), não reutilização (`409`) e não expiração (`410`), marca `usado=True`, promove o cliente para `status="ativo"` com `email_verificado=True` e metadados de aprovação, e dispara notificações via `NotificacaoConfigService` (`CLIENTE_CADASTRO_CONFIRMADO`) (`services.py:22-120`). 🟢

### 2. Exclusão Auditada com Travas de Integridade e Forense N1
1. `DELETE /api/v1/clientes/{id}/` ou `DELETE/POST /api/v1/clientes/{id}/excluir/` exige `IsEmpresaAdmin` e captura `justificativa` do body (ou fallback de `query_params`), `ip` e `user_agent` (`views.py:41-52, 143-161`). 🟢
2. `ClienteService.excluir_cliente` (`@transaction.atomic`) valida `cliente.contratos.count() == 0`, `cliente.pedidos.count() == 0` e `len(justificativa.strip()) >= 10` (`services.py:123-158`). 🟢
3. Cria registro indelével em `ClienteAuditLog(tipo_evento=EXCLUSAO)` (desacoplado por `cliente_id` inteiro, sem FK) e invoca `ForensicAuditService.registrar_evento("CLIENTE_EXCLUSAO", NivelRelevanciaAudit.N1, particao=f"cliente:{cliente_id}", ...)` em modo *fail-closed* (`services.py:160-210`). 🟢
4. Emite `Notification` in-app para `EMPRESA_ADMIN` ativos excluindo o usuário executor e executa `cliente.delete()` (`services.py:212-233`). 🟢

### 3. Gestão de Colaboradores e Convite de Primeiro Acesso (48h)
1. `GET /api/v1/clientes/{id}/usuarios/` autoriza `is_empresa` ou usuários do próprio cliente, ordenando por `-is_active, first_name, username` (`views.py:283-290`). 🟢
2. `POST /api/v1/clientes/{id}/usuarios/` valida `_check_cliente_gerente_access`, valida payload com `ClienteUserCreateSerializer` (incluindo `email__iexact` único) e aplica guarda anti-privilege escalation (`views.py:295-305`, `serializers.py:31-45`). 🟢
3. `ClienteService.criar_colaborador_com_convite` (`@transaction.atomic`) gera `username` único normalizado a partir do prefixo do e-mail, define senha aleatória `secrets.token_urlsafe(12)`, cria `PasswordlessLoginToken` de 48h e dispara `CLIENTE_CONVITE_USUARIO` (`services.py:256-309`). 🟢
4. `PATCH/DELETE`, `reenviar_convite` e `alternar_status` validam `_check_cliente_gerente_access` e impedem auto-desativação/auto-bloqueio (`target_user.id == request.user.id`) (`views.py:320-396`). 🟢

### 4. Sincronização e Rotação de E-mail no Google Drive
1. `POST /api/v1/clientes/{id}/sincronizar_drive/` chama `GoogleDriveStorageService().obter_ou_criar_pasta_cliente(cliente)` e retorna ID e URL da pasta (`views.py:54-66`). 🟢
2. `POST /api/v1/clientes/{id}/trocar_email_drive/` exige `_check_cliente_gerente_access`, valida `@` no `novo_email`, executa `service.trocar_email_compartilhamento(cliente, novo_email)`, grava `ClienteAuditLog(ALTERACAO)` e notifica todos os `EMPRESA_ADMIN` ativos (`views.py:68-141`). 🟢

## Fluxos Alternativos
- **Reaproveitamento de Magic Link de aprovação:** `reenviar_aprovacao_cliente` busca um `ClienteAceiteLink` existente com `usado=False` e `data_expiracao > now()` antes de criar um novo (`services.py:241-246`). 🟢
- **Fallback de justificativa na exclusão:** `_executar_exclusao_cliente` lê `request.data.get("justificativa")` e, se vazio, consulta `request.query_params.get("justificativa")` para suportar clientes HTTP que não enviam body em `DELETE` (`views.py:146-150`). 🟢
- **Sincronização implícita de Drive na edição cadastral:** Quando `email_google_drive` muda em `PUT`/`PATCH /api/v1/clientes/{id}/`, `perform_update` chama `trocar_email_compartilhamento` em bloco `try/except` silenciando falhas com log de aviso (`views.py:187-202`). 🟢
- **Supressão configurável de e-mails:** Se `NotificacaoConfigService.obter_configuracao("CLIENTE_CONVITE_USUARIO" | "CLIENTE_APROVACAO_CADASTRO")` retornar `ativo_email=False`, os métodos de envio retornam `True` sem acionar SMTP (`email_service.py:104-108, 238-242`). 🟢
- **Falha SMTP no onboarding vs. reenvio:** Em `perform_create`, a falha de envio é apenas logada em `email_service.py` e o cliente é criado com HTTP 201; já em `reenviar_aprovacao`, `email_enviado=False` dispara `ValidationError` (HTTP 400) (`views.py:179-183, 219-222`). 🟢

## Dependências
- `apps.core.models.TimeStampedModel` — base de `Cliente` e `ClienteAceiteLink` fornecendo `criado_em` e `atualizado_em` (`models.py:7, 59, 149`). 🟢
- `apps.core.permissions.IsEmpresaAdmin` — guarda de autorização para criação, edição, exclusão e reenvio de aprovação (`views.py:31, 41-42, 49, 212`). 🟢
- `apps.core.utils` (`get_client_ip`, `get_client_user_agent`) — captura de IP e User-Agent na exclusão, troca de Drive e aceite público (`views.py:32, 91-92, 152-153, 429-433`). 🟢
- `apps.core.storage.GoogleDriveStorageService` — criação, compartilhamento e rotação de permissões de pasta no Google Drive (`views.py:57-59, 80-82, 196-198`). 🟢
- `apps.accounts.models` (`User`, `UserRole`, `PasswordlessLoginToken`) — gestão de colaboradores vinculados via `User.cliente` e emissão de tokens de primeiro acesso de 48h (`services.py:14, 281-300`, `views.py:29`). 🟢
- `apps.contratos.forensic_service` (`ForensicAuditService`, `NivelRelevanciaAudit`) e relação reversa `cliente.contratos` — verificação de integridade referencial, agregação de `saldo_total_horas` e selagem criptográfica N1 na exclusão (`services.py:140, 185-207`, `serializers.py:107-128`). 🟢
- `apps.pedidos` (relação reversa `cliente.pedidos`) — verificação de impedimento na exclusão (`services.py:147`). 🟢
- `apps.notificacoes` (`Notification`, `NotificacaoConfigService`, `NotificacaoService`) — toggles de envio de e-mail, resolução de destinatários em `CLIENTE_CADASTRO_CONFIRMADO` e alertas in-app (`services.py:16, 80-116, 217-228`, `email_service.py:104-105, 238-239`). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Onboarding em 2 etapas com `pendente_aprovacao` e Magic Link público de 7 dias (ADR-003, ADR-005) | `models.py:92, 149-174`, `services.py:23-120`, `views.py:169-185, 399-451` | 🟢 |
| Desacoplamento de `ClienteAuditLog` via `cliente_id` inteiro (sem FK para `Cliente`) para sobreviver ao `cliente.delete()` | `models.py:177-180`, `services.py:168-181` | 🟢 |
| Auditoria dupla *fail-closed* na exclusão (`ClienteAuditLog` + `ForensicAuditService` N1 na partição `cliente:{id}`) (ADR-011) | `services.py:184-210` | 🟢 |
| Supressão do autor nas notificações in-app de exclusão de cliente (ADR-010) | `services.py:213-215` | 🟢 |
| Suporte simultâneo a rotas `/aprovacao/<token>/` e `/aceite/<token>/` apontando para `AceiteClienteView` | `urls.py:9-10` | 🟢 |
| Rotação auditada de acesso ao Google Drive com armazenamento de `gdrive_folder_id` e `gdrive_shared_at` (ADR-015, ADR-019) | `models.py:106-109`, `views.py:54-141` | 🟢 |
| Otimização de leitura em `ClienteSerializer` inspecionando `_prefetched_objects_cache` e cache em instância `_cached_ultimo_aceite_link` | `serializers.py:98-128`, `views.py:36, 207-209` | 🟢 |
| Desativação lógica (`is_active=False`) em `DELETE /usuarios/{user_id}/` para preservar histórico de autoria | `views.py:329-334` | 🟢 |

## Estado Interno
- **Tabela `shm_cliente` (`Cliente`):** Armazena identificação PF/PJ, endereço, branding (`logo` em `MEDIA_ROOT/clientes/logos/`, `cor_primaria_hex`, `emails_notificacao_padrao`), status (`StatusCliente`: `pendente_aprovacao` → `ativo` | `suspenso` | `inativo`), dados de aprovação/verificação de e-mail e metadados Google Drive (`email_google_drive`, `gdrive_folder_id`, `gdrive_folder_url`, `gdrive_shared_at`), ordenada por `-criado_em` (`models.py:59-115`). 🟢
- **Tabela `shm_cliente_aceite_link` (`ClienteAceiteLink`):** Armazena tokens UUID únicos para aprovação cadastral com validade de 7 dias, flags `usado`, `usado_em`, `usado_ip`, `usado_user_agent` (`models.py:149-167`). 🟢
- **Tabela `shm_cliente_audit_log` (`ClienteAuditLog`):** Armazena trilha imutável de eventos de cliente (`tipo_evento`, `cliente_id`, `cliente_nome`, `cliente_documento`, `justificativa`, metadados do autor e IP/UA), registrada em modo somente leitura no Django Admin (`models.py:177-209`, `admin.py:17-22`). 🟢

## Observabilidade
- Loggers via `logging.getLogger(__name__)` em `services.py:18`, `views.py:5` e `email_service.py:8`:
  - `email_service.py`: registra `info` em disparos desativados/bem-sucedidos e `warning`/`error` em ausência de `email_contato` ou falha SMTP (`L107, 124, 127, 241, 246, 266, 269`). 🟢
  - `services.py`: registra `warning` se notificações pós-aceite falharem e `error(..., exc_info=True)` se `ForensicAuditService` falhar na exclusão (`L118, 209`). 🟢
  - `views.py`: registra `warning` se falhar auditoria de troca de e-mail do Drive ou sync em `perform_update` (`L112, 200`). 🟢
- Nota técnica: existem imports não utilizados em `views.py` (`secrets`, `IsEmpresaUser`, `IsClienteGerente`) e em `email_service.py` (`timedelta`, `timezone`). 🟢

## Riscos e Lacunas
- 🟢 **Sigilo de `aceite_token` em produção e para não-administradores (`questions.md#pergunta-3`, 2026-12-16):** No legado (`serializers.py:67, 130-132`, `views.py:227`), `ClienteSerializer` expunha `aceite_token` para não-admins e `reenviar_aprovacao` retornava `token` mesmo com `DEBUG=False`. Spec alvo validada: ocultar ambos quando `settings.DEBUG = False` e restringir exposição para não expor o token a `CLIENTE_ANALISTA`.
- 🟢 **Guarda `IsEmpresaAdmin` obrigatória em `sincronizar_drive` (`questions.md#pergunta-3`, 2026-12-16):** No legado (`views.py:40-43, 54-66`), aceitava qualquer `IsAuthenticated`; spec alvo exige `IsEmpresaAdmin`.
- 🟢 **Restrição de ações administrativas a `EMPRESA_ADMIN` (`questions.md#pergunta-5`, 2026-12-16):** No legado (`views.py:41-42, 233-239`), `_check_cliente_gerente_access` usava `request.user.is_empresa` liberando `EMPRESA_TECNICO` para colaboradores, Drive e perfil. Spec alvo restringe a `EMPRESA_ADMIN` (além de `CLIENTE_GERENTE` do próprio cliente quando aplicável).
- 🟢 **Restrição de unicidade para `cnpj` e `cpf` (`questions.md#pergunta-4`, 2026-12-16):** No legado (`models.py:63, 69`, `serializers.py:142-164`), não havia unicidade; spec alvo exige `unique=True` / validação de unicidade impedindo cadastros duplicados.
- 🟢 **Enums de auditoria não emitidos:** `TipoEventoClienteAudit` define `CRIACAO` e `APROVACAO` (`backend/apps/clientes/models.py:19-23`), mas apenas `EXCLUSAO` (`backend/apps/clientes/services.py:172`) e `ALTERACAO` (`backend/apps/clientes/views.py:98`) são gravados em `ClienteAuditLog`.
- 🟢 **Concorrência e status prévio em `formalizar_aceite`:** `ClienteService.formalizar_aceite` não usa `select_for_update()` nem verifica se o cliente foi movido para `suspenso`/`inativo` antes de reativá-lo para `ativo` (`backend/apps/clientes/services.py:35-66`).
- 🟢 **Efeitos colaterais da exclusão de cliente:** `excluir_cliente` verifica `contratos` e `pedidos`, mas não verifica `agendamentos` (`apps.schedule`), e deixa eventuais `User` vinculados órfãos com `cliente = None` (`on_delete=models.SET_NULL`) e `is_active = True` (`backend/apps/clientes/services.py:140-151, 231`, `backend/apps/accounts/models.py:26`).
- 🟢 **Bypass de validação em `atualizar_perfil` e `Cliente.clean()`:** `atualizar_perfil` atribui campos via `setattr` diretamente de `request.data` sem serializer (sem validar formato de `email_contato`, `cor_primaria_hex` ou `estado`) (`backend/apps/clientes/views.py:247-254`), e `Cliente.clean()` exige presença de CNPJ/CPF sem chamar `validar_cnpj`/`validar_cpf` no nível do model (`backend/apps/clientes/models.py:132-143`).
