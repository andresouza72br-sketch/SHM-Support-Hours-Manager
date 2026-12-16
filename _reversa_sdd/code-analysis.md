# Análise Técnica Consolidada de Código (Code Analysis)

> Gerado pelo **Reversa Archaeologist** em 2026-12-15 (Re-extração Completa do Zero)  
> Sistema: **SHM - Support Hours Manager (v2.6.0 — Release 2.6 Branding)**  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Visão Geral da Engenharia do Sistema

O **SHM (Support Hours Manager)** é estruturado em **Django Apps Modulares** no backend (`backend/apps/`) com camada de serviços transacionais (`services.py`), e uma **SPA React 19 + TypeScript + TanStack Query** no frontend (`frontend/src/`), conforme mapeado em `.reversa/context/surface.json` e `backend/config/settings.py` 🟢.

### 1.1 Stack Tecnológico & Arquitetura (Baseado no Código Atual)
- **Backend:** Python 3.12+, Django (`>=5.0,<6.0`), Django REST Framework (`>=3.15.0`), Simple JWT (`>=5.3.1`, com rotação e blacklist de refresh tokens), `drf-spectacular` (`>=0.28.0`), `WeasyPrint` (`>=61.0.0`), `google-auth`, `reportlab` 🟢 (`backend/requirements.txt`, `backend/config/settings.py:34-61,199-206`).
- **Frontend:** React `^19.0.0`, TypeScript, React Router DOM `^7.2.0`, TanStack Query `^5.66.0`, Vite `^6.1.0`, Tailwind CSS `^3.4.17` 🟢 (`frontend/package.json`).
- **Persistência:** PostgreSQL quando `POSTGRES_DB` está definido no ambiente, ou SQLite3 (`backend/db.sqlite3`, `timeout=30`, `transaction_mode="IMMEDIATE"`) como fallback local 🟢 (`backend/config/settings.py:99-121`).
- **Roteamento da API:** Todos os módulos expõem endpoints sob `/api/v1/` em `backend/config/urls.py:34-45`, com documentação OpenAPI/Swagger em `/api/schema/` e `/api/docs/` e health check em `/api/v1/status/` 🟢.

---

## 2. Análise Detalhada por Módulo

### 2.1 Módulo `accounts` (`backend/apps/accounts/`)
**Propósito:** Autenticação multi-mecanismo (JWT tradicional, Google OAuth2 B2B estrito e Magic Login sem senha), modelo de usuário customizado e controle de perfis RBAC 🟢 (`backend/apps/accounts/models.py`, `services.py`, `views.py`).

#### 2.1.1 Modelos e Estruturas de Dados
- **`UserRole(models.TextChoices)`** (`backend/apps/accounts/models.py:7-11`) 🟢:
  - `EMPRESA_ADMIN` ("Empresa — Gerente")
  - `EMPRESA_TECNICO` ("Empresa — Analista")
  - `CLIENTE_GERENTE` ("Cliente — Gerente") — valor padrão (`default=UserRole.CLIENTE_GERENTE`)
  - `CLIENTE_ANALISTA` ("Cliente — Analista")
- **`User(AbstractUser)`** (`backend/apps/accounts/models.py:13-51`, tabela `shm_user`) 🟢:
  - Estende `AbstractUser` com `role` (`CharField(20)`, indexado), `telefone` (`CharField(20)`), `avatar_url` (`URLField(500)`), e FK opcional `cliente` (`clientes.Cliente`, `SET_NULL`, `related_name="usuarios"`).
  - Properties derivadas:
    - `is_empresa`: `True` se `role in (EMPRESA_ADMIN, EMPRESA_TECNICO)` ou `is_superuser` (`models.py:42-43`).
    - `is_cliente`: `True` se `role in (CLIENTE_GERENTE, CLIENTE_ANALISTA)` (`models.py:46-47`).
    - `can_approve_cycles`: `True` se `role == CLIENTE_GERENTE` ou `is_superuser` (`models.py:50-51`).
- **`PasswordlessLoginToken(models.Model)`** (`backend/apps/accounts/models.py:53-74`, tabela `shm_passwordless_login_token`) 🟢:
  - Chave primária `UUIDField`, `user` (FK `CASCADE`, `related_name="magic_login_tokens"`), `token` (`UUIDField` único indexado), `expira_em` (`DateTimeField` indexado), `usado` (`BooleanField`, padrão `False`), `usado_em`, `ip_origem` (`GenericIPAddressField`), `user_agent` (`TextField`), `criado_em` (`auto_now_add=True`).
  - Método `esta_expirado()`: compara `timezone.now() > self.expira_em` (`models.py:70-71`).
- **Serializers (DTOs)** (`backend/apps/accounts/serializers.py:4-66`) 🟢:
  - `UserSerializer`: expõe 17 campos incluindo `cliente_nome`, `role_display` e flags calculadas (`can_approve_cycles`, `is_empresa`, `is_cliente`) somente leitura.
  - `UserCreateSerializer`: valida `password` com `min_length=6` (`write_only=True`) e aplica `user.set_password(password)` em `create()`.
  - `GoogleAuthSerializer`: recebe `credential` obrigatório (Google ID Token ou Access Token).

#### 2.1.2 Fluxos de Controle, Algoritmos e Endpoints
Rotas montadas sob `/api/v1/auth/` (`backend/config/urls.py:34`, `backend/apps/accounts/urls.py:11-19`) 🟢:
1. **JWT Tradicional (`token/`, `token/refresh/`):** Utiliza `TokenObtainPairView` e `TokenRefreshView` do `rest_framework_simplejwt`, com `ACCESS_TOKEN_LIFETIME = 60 min`, `REFRESH_TOKEN_LIFETIME = 7 days`, `ROTATE_REFRESH_TOKENS = True` e `BLACKLIST_AFTER_ROTATION = True` (`backend/config/settings.py:200-206`) 🟢.
2. **`AuthService.autenticar_google(credential, client_id)`** (`backend/apps/accounts/services.py:23-116`, via `POST /api/v1/auth/google/`) 🟢:
   - **Modo simulação dev:** se `settings.DEBUG` e `credential` iniciar com `"dev_simulated_token:"`, extrai o e-mail após `:` e monta `idinfo` simulado com `email_verified=True` (`services.py:31-39`).
   - **Validação Google em produção/normal:** tenta `google.oauth2.id_token.verify_oauth2_token(credential, Request(), client_id)`. Em caso de exceção, realiza fallback consultando `https://www.googleapis.com/oauth2/v3/userinfo` com `Bearer <credential>` e `timeout=10` (`services.py:44-65`).
   - **Checagens de segurança B2B (sem auto-provisionamento):**
     - Exige `email` presente e `email_verified` verdadeiro (`True`, `"true"` ou `"1"`); senão retorna `400` (`services.py:70-77`).
     - Busca usuário pré-cadastrado com `User.objects.filter(email__iexact=email_clean).first()`. Se não existir, **bloqueia** com `403` e `code: "user_not_found"` (`services.py:80-86`).
     - Se `not user.is_active`, **bloqueia** com `403` e `code: "user_inactive"` (`services.py:88-92`).
   - **Sincronização parcial de perfil:** atualiza `avatar_url` sempre que `picture` mudar, e preenche `first_name` / `last_name` apenas se estiverem vazios no cadastro local (`services.py:98-109`).
   - Emite par JWT (`RefreshToken.for_user(user)`) e retorna `200` (`services.py:111-116`).
3. **`AuthService.solicitar_magic_login(email)`** (`backend/apps/accounts/services.py:119-176`, via `POST /api/v1/auth/magic-link/request/`) 🟢:
   - Endpoint público (`authentication_classes = []`, `AllowAny` em `views.py:76-78`).
   - Busca `User.objects.filter(email__iexact=email, is_active=True).first()`. Se ausente/inativo, retorna `404` (`services.py:126-128`).
   - Cria `PasswordlessLoginToken` com validade fixa `MAGIC_LOGIN_EXPIRATION_MINUTES = 15` (`services.py:19,130-135`).
   - Renderiza e-mail transacional HTML/texto via `apps.notificacoes.email_templates.renderizar_email_transacional` com link `${FRONTEND_URL}/magic-link/${token}` e envia com `fail_silently=True` (`services.py:137-174`).
   - Na resposta HTTP (`views.py:86-90`), o campo `"token"` só é exposto quando `settings.DEBUG` é verdadeiro (em produção retorna `None`).
4. **`AuthService.verificar_magic_login(token_str, ip, user_agent)`** (`backend/apps/accounts/services.py:179-213`, via `POST /api/v1/auth/magic-link/verify/`) 🟢:
   - Valida presença do token (`400`), existência (`404`), se já foi usado (`409 Conflict` informando data/hora de uso) e se expirou (`410 Gone`) (`services.py:184-196`).
   - Marca `usado = True`, registra `usado_em`, `ip_origem` (via `apps.core.utils.get_client_ip`) e `user_agent` (via `get_client_user_agent`) (`services.py:198-203`, `views.py:98-99`).
   - Emite par JWT e retorna `metodo: "MAGIC_LINK_PASSWORDLESS"` (`services.py:206-213`).
   - *Observação de código:* diferente de `autenticar_google`, `verificar_magic_login` não revalida `user.is_active` no momento do consumo caso o usuário tenha sido desativado nos últimos 15 minutos após solicitar o link (`services.py:205-206`) 🟢.
5. **Perfil e Gestão de Usuários (`me/`, `users/`)** (`backend/apps/accounts/views.py:26-44`) 🟢:
   - `GET /api/v1/auth/me/`: retorna `UserSerializer(request.user)` para qualquer autenticado.
   - `GET /api/v1/auth/users/`: lista usuários ordenados por `first_name, username` para qualquer `IsAuthenticated`.
   - `POST /api/v1/auth/users/`: restrito a `IsEmpresaAdmin` (`apps.core.permissions.IsEmpresaAdmin`), criando usuário via `UserCreateSerializer`.

#### 2.1.3 Metadados, Constantes e Configurações (`accounts`)
- `MAGIC_LOGIN_EXPIRATION_MINUTES = 15` (`backend/apps/accounts/services.py:19` e `views.py:24`) 🟢.
- `AUTH_USER_MODEL = "accounts.User"` (`backend/config/settings.py:96`) 🟢.
- `AUTH_PASSWORD_VALIDATORS`: `MinimumLengthValidator` configurado com `min_length = 6` (`backend/config/settings.py:124-129`) 🟢.
- Variáveis de ambiente utilizadas: `GOOGLE_CLIENT_ID`, `FRONTEND_URL`, `DEFAULT_FROM_EMAIL`, `DEBUG` (`backend/config/settings.py:14,217,220,230`) 🟢.
- Dependências de módulo: `clientes` (FK `User.cliente`), `notificacoes` (`renderizar_email_transacional`), `core` (`IsEmpresaAdmin`, `get_client_ip`, `get_client_user_agent`) 🟢.

---

### 2.2 Módulo `clientes` (`backend/apps/clientes/`)
**Propósito:** Gestão de organizações e pessoas tomadoras (PF/PJ), validação matemática de CPF/CNPJ, aprovação cadastral e verificação de e-mail via Magic Link de 7 dias, auditoria forense de exclusão/alteração, gestão de usuários do cliente (RBAC + convites 48h) e integração com pasta compartilhada no Google Drive 🟢 (`backend/apps/clientes/models.py`, `services.py`, `views.py`, `serializers.py`, `email_service.py`).

#### 2.2.1 Modelos e Estruturas de Dados
- **Enums** (`backend/apps/clientes/models.py:9-23`) 🟢:
  - `TipoCliente`: `PF` ("Pessoa Física"), `PJ` ("Pessoa Jurídica").
  - `StatusCliente`: `pendente_aprovacao`, `ativo`, `suspenso`, `inativo`.
  - `TipoEventoClienteAudit`: `CRIACAO`, `ALTERACAO`, `APROVACAO`, `EXCLUSAO`.
- **`Cliente(TimeStampedModel)`** (`backend/apps/clientes/models.py:59-146`, tabela `shm_cliente`) 🟢:
  - Identificação PJ (`razao_social`, `nome_fantasia`, `cnpj`, `inscricao_estadual`, `inscricao_municipal`, `ramo_atividade`) e PF (`nome_completo`, `cpf`, `rg`, `data_nascimento`).
  - Contato e endereço (`email_contato`, `telefone`, `celular_whatsapp`, `pessoa_contato`, `cargo_contato`, `site_url`, `cep`..`pais` com default `"Brasil"`).
  - Branding/notificação (`logo` em `clientes/logos/`, `cor_primaria_hex`, `emails_notificacao_padrao` JSONField lista).
  - Governança e aprovação (`status` default `pendente_aprovacao`, `email_verificado`, `email_verificado_em`, `aprovado_em`, `aprovado_por_nome`, `aprovado_por_email`, `aprovado_ip`, `aprovado_user_agent`).
  - Integração Google Drive (`email_google_drive`, `gdrive_folder_id`, `gdrive_folder_url`, `gdrive_shared_at`).
  - `clean()` invocado automaticamente em `save()` exige `razao_social`+`cnpj` para `PJ` e `nome_completo`+`cpf` para `PF` (`models.py:132-146`).
- **`ClienteAceiteLink(TimeStampedModel)`** (`backend/apps/clientes/models.py:149-174`, tabela `shm_cliente_aceite_link`) 🟢:
  - `cliente` (FK `CASCADE`, `related_name="aceite_links"`), `token` (`UUIDField` único), `data_expiracao`, `usado`, `usado_em`, `usado_ip`, `usado_user_agent`; property `is_expirado`.
- **`ClienteAuditLog(models.Model)`** (`backend/apps/clientes/models.py:177-212`, tabela `shm_cliente_audit_log`) 🟢:
  - Registra snapshot independente do FK do cliente (`cliente_id` IntegerField sem FK para sobreviver à exclusão, `cliente_nome`, `cliente_documento`), `tipo_evento`, `descricao`, `justificativa`, `usuario` (`SET_NULL`), snapshot do autor (`usuario_nome`, `usuario_email`, `usuario_role`), `ip_origem`, `user_agent` e `timestamp`.
- **Serializers (DTOs)** (`backend/apps/clientes/serializers.py:6-226`) 🟢:
  - `ClienteSerializer`: inclui campos computados (`display_name`, `logo_url`, `status_display`, `total_contratos`, `contratos_ativos`, `total_usuarios`, `saldo_total_horas`, `aceite_token`, `aceite_expira_em`, `aceite_usado`) otimizados para cache de `prefetch_related`.
  - `ClienteUserSerializer`, `ClienteUserCreateSerializer` (valida e-mail único case-insensitive e restringe role a `CLIENTE_GERENTE` / `CLIENTE_ANALISTA`), `ClienteUserUpdateSerializer`, `ClienteAprovacaoDetailSerializer`.

#### 2.2.2 Fluxos de Controle, Algoritmos e Regras de Negócio
Rotas montadas sob `/api/v1/clientes/` (`backend/config/urls.py:35`, `backend/apps/clientes/urls.py:8-11`) 🟢:
1. **Validação Matemática de CPF e CNPJ** (`backend/apps/clientes/models.py:25-57`, acionada em `ClienteSerializer.validate` L142-164) 🟢:
   - `validar_cnpj(cnpj)`: remove não-dígitos, exige 14 dígitos não repetidos e calcula dois dígitos verificadores módulo 11 com pesos `[5,4,3,2,9,8,7,6,5,4,3,2]` e `[6,5,4,3,2,9,8,7,6,5,4,3,2]`.
   - `validar_cpf(cpf)`: remove não-dígitos, exige 11 dígitos não repetidos e calcula dois dígitos verificadores módulo 11 com pesos decrescentes `(10 - i)` e `(11 - i)`.
2. **Criação e Formalização de Aceite Cadastral (Magic Link 7 dias)** 🟢:
   - `ClienteViewSet.perform_create` (`views.py:169-185`): cria `ClienteAceiteLink` com `data_expiracao = now() + 7 dias` e dispara e-mail via `ClienteUsuarioEmailService.enviar_email_aprovacao_cliente` (respeitando `NotificacaoConfigService.obter_configuracao("CLIENTE_APROVACAO_CADASTRO")`, `email_service.py:239-242`).
   - `ClienteService.reenviar_aprovacao_cliente` (`services.py:236-253`): reutiliza link ativo não usado/não expirado ou cria novo de 7 dias.
   - `AceiteClienteView` (`views.py:399-451`, rotas públicas `aprovacao/<uuid:token>/` e `aceite/<uuid:token>/`): `GET` retorna dados para revisão; `POST` aciona `ClienteService.formalizar_aceite(token, ip, ua)` (`services.py:23-120`) dentro de `@transaction.atomic`:
     - Retorna `404` se inexistente, `409` se já usado, `410` se expirado.
     - Marca `link.usado = True` com IP/User-Agent, promove `cliente.status = ATIVO`, grava `aprovado_em`, `aprovado_por_nome`, `aprovado_por_email`, `email_verificado = True`.
     - Dispara notificações in-app e e-mail pelo evento `"CLIENTE_CADASTRO_CONFIRMADO"` via `NotificacaoConfigService.resolver_destinatarios_evento`.
3. **Exclusão Auditada e Forense (`ClienteService.excluir_cliente`)** (`backend/apps/clientes/services.py:124-233`, via `DELETE /{id}/` ou `DELETE/POST /{id}/excluir/`) 🟢:
   - Bloqueia com `ValidationError` se houver contratos (`cliente.contratos.count() > 0`) ou pedidos (`cliente.pedidos.count() > 0`) vinculados.
   - Exige `justificativa` com no mínimo 10 caracteres.
   - Registra `ClienteAuditLog` (`EXCLUSAO`) e encadeia evento criptográfico `CLIENTE_EXCLUSAO` nível `N1` na partição `f"cliente:{cliente_id}"` via `ForensicAuditService.registrar_evento` (abortando a transação em caso de erro forense).
   - Notifica in-app todos os `EMPRESA_ADMIN` ativos (exceto o autor) e executa `cliente.delete()`.
4. **Integração Google Drive & Gestão de Perfil/Colaboradores (`ClienteViewSet`)** 🟢:
   - `sincronizar_drive` (`views.py:54-66`) e `trocar_email_drive` (`views.py:68-141`, mais auto-sincronização em `perform_update` L187-202): interagem com `GoogleDriveStorageService` (`apps.core.storage`), registram `ClienteAuditLog` (`ALTERACAO`) e notificam `EMPRESA_ADMIN`s.
   - `atualizar_perfil` (`views.py:241-273`): acessível a `EMPRESA_ADMIN`, `EMPRESA_TECNICO` (`is_empresa`) ou `CLIENTE_GERENTE` do próprio cliente (`_check_cliente_gerente_access` L233-239), limitando upload de `logo` a `5 MB`.
   - Gestão de colaboradores (`usuarios`, `usuario_detail`, `reenviar_convite`, `alternar_status` em `views.py:278-396` e `services.py:257-329`): gera username único a partir do prefixo do e-mail, senha aleatória `secrets.token_urlsafe(12)`, `PasswordlessLoginToken` com validade de **48 horas** e envia convite via `ClienteUsuarioEmailService.enviar_convite_usuario` (governado pelo evento `"CLIENTE_CONVITE_USUARIO"`). Aplica bloqueio anti-escalonamento de privilégios para `CLIENTE_GERENTE` e impede autodesativação.
   - Escopo de queryset (`get_queryset`, `views.py:204-210`): equipe `is_empresa` vê todos os clientes; usuários cliente veem apenas seu próprio `cliente_id`.

#### 2.2.3 Metadados, Constantes e Configurações (`clientes`)
- Prazos hardcoded: Magic Link de aceite cadastral = **7 dias** (`services.py:245`, `views.py:175`); convite de colaborador = **48 horas** (`services.py:295,316`); justificativa mínima de exclusão = **10 caracteres** (`services.py:155`); tamanho máximo da logo = **5 MB** (`views.py:264`) 🟢.
- Códigos de evento de notificação referenciados: `"CLIENTE_CADASTRO_CONFIRMADO"`, `"CLIENTE_CONVITE_USUARIO"`, `"CLIENTE_APROVACAO_CADASTRO"` 🟢.
- Dependências de módulo: `accounts` (`User`, `UserRole`, `PasswordlessLoginToken`), `core` (`TimeStampedModel`, `permissions`, `utils`, `GoogleDriveStorageService`), `contratos` (`ForensicAuditService`, `NivelRelevanciaAudit`), `notificacoes` (`Notification`, `NotificacaoConfigService`, `NotificacaoService`) 🟢.

---

### 2.3 Módulo `contratos` (`backend/apps/contratos/`)
**Propósito:** Gestão completa do ciclo de vida contratual (`CT-YYYY-NNNN`), aditivos/renovações, carência, Magic Link de aceite (30 dias), documentos com integridade SHA-256, gestão de destinatários opt-in (15 dias), trilha de auditoria forense particionada com Hash Chaining RFC 8785 e selos diários, além de emissão e envio mensal/sob demanda de Extratos Oficiais em PDF 🟢 (`backend/apps/contratos/`).

#### 2.3.1 Modelos e Estruturas de Dados (9 modelos)
- **`Contrato(TimeStampedModel)`** (`backend/apps/contratos/models.py:82-173`, tabela `shm_contrato`) com `ContratoQuerySet` (`L61-79`) 🟢:
  - QuerySets especializados: `elegiveis_para_migracao(cliente_id, destino_id=None)` (`saldo > 0` e status `expirado`/`concluido` ou `data_termino < hoje`) e `devedores(cliente_id=None)` (`saldo < 0`).
  - Numeração `numero` (`CharField(30)`, único, padrão `CT-YYYY-NNNN`), `tipo` (`novo`, `aditivo`, `renovacao`), FK recursiva `contrato_referencia` (`SET_NULL`), `cliente` (`PROTECT`), `data_inicio`, `data_termino`, `data_fim_carencia`, `horas_contratadas`, `saldo`, `horas_consumidas`, `valor_mensal`, `dia_faturamento`, dados do gestor (`gestor_nome`, `gestor_email`, `gestor_telefone`), `emails_notificacao` (`JSONField`), `status` (`pendente_aceite`, `ativo`, `concluido`, `cancelado`, `suspenso`, `expirado`), timestamps e autores de aceite/cancelamento/conclusão.
  - Properties: `em_carencia` (`data_fim_carencia >= hoje`), `saldo_devedor` (`abs(saldo)` se `< 0`), `saldo_remanescente` (`saldo` se `> 0`, `EXPIRADO` e `em_carencia`).
- **`ContratoDocumento(TimeStampedModel)`** (`models.py:174-208`, tabela `shm_contrato_documento`) 🟢:
  - `arquivo` (`upload_to="contratos/documentos/%Y/%m/"`, validador de extensões `EXTENSOES_PERMITIDAS_DOCUMENTO`), `nome_original`, `tipo_documento` (`proposta`, `contrato_assinado`, `aditivo`, `distrato`, `outro`), `tamanho_bytes`, `hash_sha256`, `algoritmo_hash` (padrão `"SHA-256"`), `enviado_por`.
- **`ContratoPDF(TimeStampedModel)`** (`models.py:209-216`, tabela `shm_contrato_pdf`) 🟢: anexos PDF legados (`contratos/%Y/%m/`).
- **`ContratoAuditLog(models.Model)`** (`models.py:217-244`, tabela `shm_contrato_audit_log`) 🟢: log operacional/contratual com 16 valores em `TipoEventoContratoAudit`, `documento_nome`, `documento_hash`, `usuario`, `ip_origem`, `user_agent`, `timestamp`.
- **`ForensicAuditLog(models.Model)`** (`models.py:264-372`, tabela `shm_forensic_audit_trail`) 🟢:
  - Ledger append-only particionado (`particao`, `sequencia`, `UniqueConstraint(particao, sequencia)` e `UniqueConstraint(particao, current_hash)`).
  - Imutabilidade em duas camadas: no ORM (`ForensicAuditLogQuerySet.update/delete` e `save/delete` do modelo lançam `ValidationError`, `models.py:252-261,359-371`) e em banco PostgreSQL via trigger `trg_forensic_audit_immutable` / função PL/pgSQL `trg_func_forensic_audit_immutable` (`migrations/0008_forensic_audit_trail_and_trigger.py:15-25`).
  - Campos criptográficos: `dados_payload` (`JSONField` com `DjangoJSONEncoder`), `payload_hash`, `previous_hash`, `current_hash`.
- **`AuditDailySeal(models.Model)`** (`models.py:374-396`, tabela `shm_audit_daily_seal`) 🟢: selos diários por `(data_referencia, particao)` com `ultimo_registro_id`, `ultima_sequencia`, `ultimo_hash`, `total_eventos_dia`, `selo_digest`.
- **`AceiteLink(TimeStampedModel)`** (`models.py:397-408`, tabela `shm_aceite_link`) 🟢: token UUID único de aceite contratual (30 dias) com IP e User-Agent.
- **`ContratoEmailNotificacao(TimeStampedModel)`** (`models.py:410-472`, tabela `shm_contrato_email_notificacao`) 🟢: destinatários com opt-in (`pendente`, `confirmado`, `recusado`, `expirado`), `UniqueConstraint(contrato, email)`, token UUID (15 dias), `is_expirado`, `status_calculado`, `dias_restantes`.
- **`ExtratoOficialGerado(TimeStampedModel)`** (`models.py:487-528`, tabela `shm_extratos_oficiais`) 🟢: armazena PDF gerado em `clientes/{cliente_id}/contratos/{contrato_id}/extratos/`, snapshot contábil (`horas_contratadas`, `horas_consumidas`, `saldo_disponivel`, `creditos_migrados`, `debitos_compensados`, `quantidade_ciclos`), `hash_sha256`, `origem` (`manual_download`, `manual_email`, `mensal_automatico`), `destinatarios_notificados` e metadados de espelhamento no Google Drive (`gdrive_file_id`, `gdrive_file_url`, `sincronizado_drive_em`).

#### 2.3.2 Fluxos de Controle, Algoritmos e Regras de Negócio
Rotas montadas sob `/api/v1/contratos/` e `/api/v1/auditoria/` (`backend/config/urls.py:36,43`) 🟢:
1. **Ciclo de Vida Contratual (`ContratoService`, `services.py:16-524` e `ContratoViewSet`, `views.py:51-167`):**
   - `gerar_numero`: consulta o maior sufixo numérico com prefixo `CT-{ano}-` e garante unicidade incrementando enquanto existir (`services.py:18-45`).
   - `criar_contrato` (`@transaction.atomic`): inicializa `saldo = horas_contratadas`, grava `ContratoAuditLog(CRIACAO)`, executa opcionalmente `SaldoService.migrar_saldo_contratos_vencidos` (`resgatar_saldo_contrato_id`) e `SaldoService.compensar_debito_contrato_anterior` (`compensar_debito_contrato_id`), cria `AceiteLink` de **30 dias**, envia e-mail de aceite apenas ao `gestor_email` (ou `cliente.email_contato` como fallback) e sincroniza destinatários de notificação (`services.py:49-193`, `email_service.py:597-604`).
   - `destroy`: **proibido** (`ValidationError` em `views.py:90-93`); encerramento deve usar `cancelar` (exige justificativa >= 5 chars) ou `concluir`. Contratos `concluido` ou `cancelado` bloqueiam edição em `perform_update` (`views.py:72-75`).
   - `formalizar_aceite` (`services.py:423-523` via `AceiteContratoView` `/api/v1/contratos/aceite/<uuid:token>/`): valida token (`404`), uso único (`409`), expiração 30 dias (`410`), muda status para `ativo`, grava `ContratoAuditLog(ACEITE)`, notifica in-app via `NotificacaoConfigService("CONTRATO_ATIVADO")` e envia e-mail para equipe da empresa, lista de e-mails do contrato, gestor e `CLIENTE_GERENTE`s (`email_service.py:841-930`).
2. **Documentos e Integridade SHA-256 (`ContratoDocumentoService`, `services.py:724-883`):**
   - `adicionar_documento`: máximo de **5 documentos** por contrato, limite de **25 MB**, valida extensão em `EXTENSOES_PERMITIDAS_DOCUMENTO`, calcula `hash_sha256` (`apps.core.utils.calcular_hash_sha256`) e registra `ContratoAuditLog`.
   - `excluir_documento`: exige perfil `EMPRESA_ADMIN` e `justificativa` >= 5 caracteres (`views.py:185-206`), remove arquivo do storage e audita.
   - `verificar_integridade(doc)` (endpoint `GET/POST /documentos/{doc_id}/verificar/`): recalcula SHA-256 do arquivo em disco e compara com `doc.hash_sha256` (preenchendo se vazio).
   - `download_documento`: restrito à equipe da empresa ou `_is_gerente_do_contrato(user, contrato)` (`views.py:34-48,220-255`), gravando `ContratoAuditLog(DOWNLOAD_DOCUMENTO)`.
3. **Trilha de Auditoria Forense & Hash Chaining (`ForensicAuditService`, `forensic_service.py:28-343`):**
   - `validar_justificativa_n1`: exige >= 10 caracteres para eventos `N1` (`forensic_service.py:37-46`).
   - `registrar_evento`: normaliza payload (`_normalize_canonical_value`), calcula `payload_hash = sha256_canonical_json(payload_dict)` (RFC 8785 / `apps.core.canonical_json`), adquire lock pessimista na partição via `ForensicAuditLog.objects.select_for_update().filter(particao=particao_final).order_by("-sequencia").first()`, define `previous_hash` (`GENESIS_HASH` se `sequencia == 1`), calcula `current_hash = calculate_current_hash(previous_hash, sequencia, ts_iso, user_id, tipo_evento, payload_hash)`, persiste `ForensicAuditLog` e realiza escrita dupla reflexa em `ContratoAuditLog` e/ou `ClienteAuditLog` (`forensic_service.py:65-207`).
   - `verificar_integridade_particao`: percorre toda a corrente em ordem de `sequencia` validando `previous_hash`, `payload_hash` e `current_hash`, retornando `"integro"` (`200`) ou `"rompido"` (`409 Conflict` em `ContratoViewSet.verificar_integridade`, `views.py:540-546`).
   - `selar_particao_diaria`: gera `AuditDailySeal` com `sha256(f"{particao}|{ref_date.isoformat()}|{ultima_sequencia}|{ultimo_hash}|{total_eventos}")` (`forensic_service.py:308-343`).
   - Endpoints periciais em `/api/v1/auditoria/` (`IsEmpresaAdmin`): `painel_integridade/`, `selos_diarios/`, `executar_diaria/` (`views.py:710-845`).
4. **Raio-X em Tempo Real, Extrato Oficial PDF e Envio Mensal (`services.py:526-721`, `pdf_service.py:27-818`, `enviar_extratos_mensais.py`):**
   - `ContratoService.obter_dados_extrato(contrato)`: consolida ciclos `ACEITO`, concilia `HistoricoSaldo` (`TRANSFERENCIA_RECEBIMENTO` e `TRANSFERENCIA_ENVIO`) e apura o **Raio-X em Tempo Real** com demandas em andamento (ciclos não aceitos/cancelados + pedidos sem ciclos), somando horas comprometidas em orçamento (`ORCADO`/`AGUARDANDO_APROVACAO`), execução (`APROVADO`/`EM_EXECUCAO`) e entrega (`AGUARDANDO_ACEITE`), calculando `saldo_projetado = saldo_atual - total_horas_comprometidas` e `previsao_estouro` (`services.py:573-721`).
   - `ExtratoPdfService.gerar_extrato_pdf`: usa `ConfiguracaoBranding.get_instancia()`, renderiza HTML (`contratos/extrato_oficial.html`) e compila PDF em cascata de 3 níveis (`WeasyPrint` → `ReportLab Platypus` → `pydyf` / PDF-1.4 mínimo). Executa 2 passagens (a 1ª gera `hash_sha256` preliminar para exibir no template; a 2ª gera `pdf_bytes` definitivo e grava `hash_final`), salva em `MEDIA_ROOT/clientes/{cliente_id}/contratos/{contrato_id}/extratos/Extrato-{numero}-{MM-YYYY}.pdf`, cria `ExtratoOficialGerado`, audita em `ContratoAuditLog` e agenda espelhamento no Google Drive via `agendar_sincronizacao_arquivo` (`pdf_service.py:619-818`). *Nota técnica:* como `hash_sha256` é embutido no HTML da 2ª passagem, `hash_final` armazenado em `ExtratoOficialGerado` corresponde ao binário da 2ª passagem (`pdf_service.py:739-751`).
   - Comando `python manage.py enviar_extratos_mensais` (`management/commands/enviar_extratos_mensais.py:14-144`): processa contratos `ATIVO` com ciclos aceitos ou movimentação em `HistoricoSaldo` no mês de referência (ou todos com `--forcar`), gera PDF (`MENSAL_AUTOMATICO`) e envia aos elegíveis (`gestor_email` + `destinatarios_notificacao` com status `CONFIRMADO`).

#### 2.3.3 Metadados, Constantes e Configurações (`contratos`)
- `EXTENSOES_PERMITIDAS_DOCUMENTO`: `["pdf", "doc", "docx", "xls", "xlsx", "png", "jpg", "jpeg", "ppt", "pptx", "mp3"]` (`models.py:12-14`) 🟢.
- Limites e prazos hardcoded: `AceiteLink` = **30 dias** (`services.py:171`); `ContratoEmailNotificacao` = **15 dias** (`email_service.py:252`); máx. **5 documentos** e **25 MB** por arquivo (`services.py:739,747`); justificativa `cancelar`/`deletar_documento` >= **5 chars** (`views.py:109,201`); justificativa forense `N1` >= **10 chars** (`forensic_service.py:43`) 🟢.
- Eventos de notificação: `"CONTRATO_MIGRACAO_SALDO"`, `"CONTRATO_COMPENSACAO_DEBITO"`, `"CONTRATO_ATIVADO"`, `"CONTRATO_CONVITE_CONFIRMACAO"`, `"CONTRATO_ACEITE_SOLICITADO"` 🟢.
- Dependências de módulo: `accounts`, `clientes`, `core` (`TimeStampedModel`, `canonical_json`, `permissions`, `utils`, `storage.sync`, `ConfiguracaoBranding`), `ciclos`, `pedidos`, `saldo`, `notificacoes` 🟢.

---

### 2.4 Módulo `pedidos` (`backend/apps/pedidos/`)
**Propósito:** Gerenciamento de Ordens de Serviço (pedidos de suporte) com protocolo sequencial mensal `OSYYYYMMNNNN`, agrupamento de ciclos, sincronização hierárquica de status, anexos híbridos VPS + Google Drive (com hash SHA-256) e visão Kanban 🟢 (`backend/apps/pedidos/`).

#### 2.4.1 Modelos e Estruturas de Dados (2 modelos + 2 enums)
- **`StatusPedido(models.TextChoices)`** (`backend/apps/pedidos/models.py:14-21`) 🟢: `aberto` ("Aberto"), `em_orcamento` ("Em Orçamento"), `aguardando_aprovacao` ("Aguardando Aprovação"), `em_execucao` ("Em Execução"), `aguardando_aceite` ("Aguardando Aceite"), `concluido` ("Concluído"), `cancelado` ("Cancelado").
- **`PrioridadePedido(models.TextChoices)`** (`models.py:23-27`) 🟢: `baixa` ("Baixa"), `media` ("Média"), `alta` ("Alta"), `urgente` ("Urgente").
- **`Pedido(TimeStampedModel)`** (`models.py:29-74`, tabela `shm_pedido`, ordering `["-criado_em"]`) 🟢:
  - `protocolo` (`CharField(20)`, único, indexado), `cliente` (`FK clientes.Cliente`, `PROTECT`, `related_name="pedidos"`), `contrato` (`FK contratos.Contrato`, `PROTECT`, `related_name="pedidos"`), `assunto` (`CharField(200)`), `descricao` (`TextField`), `status` (`CharField(25)`, padrão `StatusPedido.ABERTO`, indexado), `prioridade` (`CharField(10)`, padrão `PrioridadePedido.MEDIA`, indexado), `criado_por` (`FK User`, `SET_NULL`, `related_name="pedidos_criados"`).
- **`AnexoPedido(TimeStampedModel)`** (`models.py:76-88`, tabela `shm_anexo_pedido`) 🟢:
  - `pedido` (`FK Pedido`, `CASCADE`, `related_name="anexos"`), `arquivo` (`FileField`, `upload_to=caminho_anexo_pedido`), `nome_original` (`CharField(255)`), `tamanho` (`IntegerField`, padrão `0`), `hash_sha256` (`CharField(64)`, padrão `""`), `criado_por` (`FK User`, `SET_NULL`).
- **Signals de Storage Híbrido** (`models.py:91-134`) 🟢:
  - `disparar_sincronizacao_anexo_pedido` (`post_save` em `AnexoPedido`, `L91-114`): lê o arquivo em `MEDIA_ROOT`, calcula `hash_sha256` se estiver vazio e persiste via `AnexoPedido.objects.filter(id=instance.id).update(hash_sha256=...)` (evitando recursão de signal); em seguida chama `agendar_sincronizacao_arquivo(origem_modelo="pedidos.AnexoPedido", ...)` para espelhamento assíncrono no Google Drive. Silencia exceções (`except Exception: pass`).
  - `remover_arquivo_fisico_anexo_pedido` (`post_delete` em `AnexoPedido`, `L117-134`): busca `RegistroSincronizacaoDrive` (`origem_modelo="pedidos.AnexoPedido"`), agenda expurgo remoto via `agendar_expurgo_arquivo_drive(reg.gdrive_file_id)` e remove o arquivo físico da VPS (`instance.arquivo.delete(save=False)`), também silenciando exceções.
- **Serializers (DTOs)** (`backend/apps/pedidos/serializers.py:4-84`) 🟢:
  - `AnexoPedidoSerializer` (`L4-21`): expõe `url`, `drive_status` e `drive_url`. *Nota técnica:* `get_drive_status` (`L13-16`) e `get_drive_url` (`L18-21`) executam duas consultas separadas em `RegistroSincronizacaoDrive` por anexo, gerando padrão N+1 em listagens de anexos.
  - `PedidoListSerializer` (`L23-60`): inclui `cliente_nome`, `contrato_numero`, `status_display`, `prioridade_display` e `ciclos_resumo` (lista resumida com `id`, `tipo`, `status`, `status_display`, `horas_estimadas`, `horas_realizadas`).
  - `PedidoDetailSerializer` (`L62-84`): inclui `contrato_saldo`, `anexos` (`AnexoPedidoSerializer`), `ciclos` (`CicloSerializer`), `criado_por_nome` (fallback `"Usuário Desconhecido"`), `criado_por_email`, `criado_por_role`; `read_only_fields = ["id", "protocolo", "status", "cliente", "criado_por", "criado_em", "atualizado_em"]`.

#### 2.4.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/pedidos/`)
Rotas montadas sob `/api/v1/pedidos/` via `DefaultRouter` (`backend/config/urls.py:37`, `backend/apps/pedidos/urls.py:1-7`) 🟢:
1. **`PedidoService.gerar_protocolo()`** (`services.py:12-31`) 🟢:
   - Gera prefixo mensal `OS{YYYY}{MM}`, consulta o maior `protocolo__startswith=prefixo`, extrai o sufixo numérico (`+1`, ou inicia em `1`) e incrementa em loop `while Pedido.objects.filter(protocolo=candidato).exists()` para formar `OSYYYYMMNNNN`. *Nota técnica:* não usa `select_for_update()`, dependendo da constraint `UNIQUE` do banco em caso de concorrência simultânea.
2. **`PedidoService.resolver_cliente_para_pedido(usuario, contrato)`** (`services.py:34-40`) 🟢:
   - Se `usuario.is_cliente` e `usuario.cliente` estiver definido, retorna `usuario.cliente`; caso contrário, retorna `contrato.cliente` (ou `None`).
3. **`PedidoService.criar_pedido(...)`** (`services.py:43-93`, `@transaction.atomic`) 🟢:
   - Valida teto máximo de **10 arquivos** por pedido e cada arquivo via `apps.core.validators.validar_arquivo_anexo` (`L57-61`).
   - Resolve `cliente`, gera `protocolo`, cria `Pedido(status=StatusPedido.ABERTO)` e persiste cada `AnexoPedido` (`L63-86`).
   - Dispara `NotificacaoService.notificar_novo_pedido(pedido)` em bloco `try/except` registrando `logger.warning` em caso de falha (`L88-92`).
4. **`PedidoService.adicionar_anexos_ao_pedido(pedido, arquivos, usuario)`** (`services.py:96-117`, `@transaction.atomic`) 🟢:
   - Verifica `pedido.anexos.count() + len(arquivos) <= 10`, valida cada arquivo com `validar_arquivo_anexo` e cria novos `AnexoPedido`.
5. **`PedidoService.sincronizar_status_pedido(pedido)`** (`services.py:120-141`, `@transaction.atomic`) 🟢:
   - Recalcula `pedido.status` por ordem estrita de precedência sobre `Ciclo.objects.filter(pedido=pedido)`:
     1. Sem ciclos → `ABERTO`
     2. Algum ciclo em `AGUARDANDO_APROVACAO` → `AGUARDANDO_APROVACAO`
     3. Algum ciclo em `AGUARDANDO_ACEITE` → `AGUARDANDO_ACEITE`
     4. Algum ciclo em `EM_EXECUCAO` ou `APROVADO` → `EM_EXECUCAO`
     5. Algum ciclo em `ORCADO` → `EM_ORCAMENTO`
     6. Todos os ciclos em `{ACEITO, CANCELADO}` (`not ciclos.exclude(status__in=[ACEITO, CANCELADO]).exists()`) → `CONCLUIDO` (*Nota técnica:* um pedido cujos ciclos sejam todos `CANCELADO` também resulta em `CONCLUIDO`, não `CANCELADO`)
     7. Fallback → `ABERTO`.
6. **`PedidoViewSet`** (`views.py:31-158`) 🟢:
   - Usa permissão padrão global (`IsAuthenticated`); `get_queryset()` (`L118-140`) aceita filtro multi-contrato `?contrato=1,2` (múltiplos parâmetros e separados por vírgula). Usuários `is_empresa` veem todos os pedidos; `user.cliente_id` filtra pelo próprio cliente; demais recebem `qs.none()`.
   - Ordenação composta customizada via `Case/When`: `STATUS_ORDER` (`em_execucao=1, aberto=2, em_orcamento=3, aguardando_aprovacao=4, aguardando_aceite=5, concluido=6, cancelado=7`, `L10-20`) → `PRIORITY_ORDER` (`urgente=1, alta=2, media=3, baixa=4`, `L22-29`) → `-criado_em`.
   - `perform_create` (`L39-59`): aceita arquivos nos campos multipart `arquivos` ou fallback `anexos` e traduz `DjangoValidationError` para `DRFValidationError` (HTTP 400).
   - Actions: `POST /{id}/adicionar_anexos/` (`L61-76`, retorna `201`), `GET /{id}/status_storage/` (`L78-96`, agrega `sincronizado`/`erro`/`pendente` + `pasta_drive_url`), `POST /{id}/sincronizar_storage/` (`L98-116`, garante pasta do cliente via `GoogleDriveStorageService.obter_ou_criar_pasta_cliente` e reexecuta `_executar_sincronizacao_em_thread` por anexo) e `GET /kanban/` (`L142-158`, agrupa em 6 colunas — *nota técnica:* omite pedidos com status `cancelado`).

#### 2.4.3 Metadados, Constantes e Configurações (`pedidos`)
- Limite hardcoded de anexos por pedido: **10 arquivos** (`services.py:58,102`) 🟢.
- Formato de protocolo: `OSYYYYMMNNNN` (`services.py:14,27`) 🟢.
- Chave de rastreio no storage híbrido: `origem_modelo="pedidos.AnexoPedido"` (`models.py:105,123`, `serializers.py:15,20`, `views.py:110`) 🟢.
- Dependências de módulo: `clientes`, `contratos`, `ciclos`, `core` (`TimeStampedModel`, `storage`, `validators`, `RegistroSincronizacaoDrive`), `notificacoes` (`NotificacaoService`), `accounts` (`AUTH_USER_MODEL`) 🟢.

---

### 2.5 Módulo `ciclos` (`backend/apps/ciclos/`)
**Propósito:** Decomposição operacional de pedidos em ciclos de atendimento, cobrindo orçamento, aprovação/rejeição, execução, solicitação de aceite, aceite final com trava de tolerância de +30%, débito de saldo contratual, Magic Links públicos single-use e avaliação de satisfação 1–5★ 🟢 (`backend/apps/ciclos/`).

#### 2.5.1 Modelos e Estruturas de Dados (3 modelos + 3 enums + tabela M2M)
- **`TipoCiclo(models.TextChoices)`** (`backend/apps/ciclos/models.py:9-16`) 🟢: `corretiva` ("Corretiva"), `evolutiva` ("Evolutiva"), `preventiva` ("Preventiva"), `analise` ("Análise"), `consultoria` ("Consultoria"), `treinamento` ("Treinamento"), `teste` ("Teste").
- **`StatusCiclo(models.TextChoices)`** (`models.py:18-25`) 🟢: `orcado` ("Orçado"), `aguardando_aprovacao` ("Aguardando Aprovação"), `aprovado` ("Aprovado"), `em_execucao` ("Em Execução"), `aguardando_aceite` ("Aguardando Aceite"), `aceito` ("Aceito"), `cancelado` ("Cancelado").
- **`TipoAcaoMagicLink(models.TextChoices)`** (`models.py:86-89`) 🟢: `aprovacao_orcamento` ("Aprovação de Orçamento"), `aceite_ciclo` ("Aceite Final de Ciclo"), `avaliacao_ciclo` ("Avaliação de Satisfação").
- **`Ciclo(TimeStampedModel)`** (`models.py:27-84`, tabela `shm_ciclo`, ordering `["-criado_em"]`) 🟢:
  - `pedido` (`FK pedidos.Pedido`, `CASCADE`, `related_name="ciclos"`), `tipo` (`CharField(20)`, padrão `TipoCiclo.ANALISE`), `contexto` (`TextField`, nullable), `operador` (`FK User`, `PROTECT`, `related_name="ciclos_atribuidos"`), `status` (`CharField(25)`, padrão `StatusCiclo.ORCADO`, indexado), `horas_estimadas` (`Decimal(8,2)`, padrão `0.00`), `horas_realizadas` (`Decimal(8,2)`, padrão `0.00`).
  - Campos de auditoria de aprovação e aceite: `apresentado_em`, `aprovado_em`, `aprovado_por` (`SET_NULL`), `aprovado_ip`, `aprovado_user_agent`, `aprovado_metodo` (padrão `"APP"`), `aceito_em`, `aceito_por` (`SET_NULL`), `aceito_ip`, `aceito_user_agent`, `aceito_metodo` (padrão `"APP"`).
  - `token_acesso` (`UUIDField`, único, `editable=False`, legado/ponteiro para o último Magic Link gerado) e `anexos_pedido` (`ManyToManyField("pedidos.AnexoPedido")`, tabela associativa explícita `shm_ciclo_anexos_pedido`, `related_name="ciclos_referenciados"`).
- **`CicloMagicLink(TimeStampedModel)`** (`models.py:91-114`, tabela `shm_ciclo_magic_link`, ordering `["-criado_em"]`) 🟢:
  - PK `id` (`UUIDField`), `ciclo` (`FK Ciclo`, `CASCADE`, `related_name="magic_links"`), `tipo_acao` (`CharField(30)`, indexado), `token` (`UUIDField`, único, indexado, `editable=False`), `expira_em` (`DateTimeField`, indexado), `usado` (`BooleanField`, padrão `False`, indexado), `usado_em`, `usado_ip`, `usado_user_agent`.
- **`AvaliacaoCiclo(TimeStampedModel)`** (`models.py:117-144`, tabela `shm_avaliacao_ciclo`) 🟢:
  - `ciclo` (`OneToOneField(Ciclo)`, `CASCADE`, `related_name="avaliacao"`), `avaliador` (`FK User`, `PROTECT`, `related_name="avaliacoes_ciclos"`), `nota` (`PositiveSmallIntegerField`, validadores `MinValueValidator(1)` e `MaxValueValidator(5)`), `comentario` (`TextField(max_length=2000)`, `blank=True`).
- **Serializers (DTOs)** (`backend/apps/ciclos/serializers.py:6-45`) 🟢:
  - `AvaliacaoCicloSerializer` (`L6-13`): expõe `avaliador_nome` e `avaliador_empresa`.
  - `CicloSerializer` (`L16-45`): embute `tarefas` (`TarefaSerializer`), `avaliacao` (`AvaliacaoCicloSerializer`), `anexos_referenciados` (`AnexoPedidoSerializer`), dados de pedido/cliente e `anexos_pedido_ids` (`write_only=True`). No `create()` (`L38-45`), filtra `AnexoPedido.objects.filter(id__in=anexos_ids, pedido=ciclo.pedido)` impedindo referência cruzada entre pedidos diferentes.

#### 2.5.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/ciclos/`)
Rotas montadas sob `/api/v1/ciclos/` (`backend/config/urls.py:38`, `backend/apps/ciclos/urls.py:1-10`) 🟢:
1. **`CicloService`** (`backend/apps/ciclos/services.py:12-484`) 🟢:
   - `gerar_magic_link(ciclo, tipo_acao, expira_em=None)` (`L14-29`): cria `CicloMagicLink` (expiração padrão `now() + 7 dias`) e atualiza `ciclo.token_acesso` para o mesmo UUID.
   - `criar_ciclo(pedido_id, tipo, contexto, operador, horas_estimadas=0)` (`L33-45`, `@transaction.atomic`): cria `Ciclo` em `ORCADO` e chama `PedidoService.sincronizar_status_pedido(pedido)`.
   - `apresentar_orcamento(ciclo, horas_estimadas, usuario=None)` (`L49-72`, `@transaction.atomic`): exige `horas_estimadas > 0`, muda para `AGUARDANDO_APROVACAO`, grava `apresentado_em`, sincroniza pedido, gera `CicloMagicLink(APROVACAO_ORCAMENTO)` (7d) e dispara `"orcamento_apresentado"`.
   - `aprovar_orcamento(...)` (`L76-110`, `@transaction.atomic`): muda para `APROVADO`, grava `aprovado_em/por/ip/user_agent/metodo`, sincroniza pedido e dispara `"orcamento_aprovado"`.
   - `rejeitar_orcamento(...)` (`L114-134`, `@transaction.atomic`): exige `justificativa.strip()`, regride status para `ORCADO` limpando `apresentado_em`, sincroniza pedido e dispara `"orcamento_rejeitado"`.
   - `iniciar_execucao(...)` (`L138-148`, `@transaction.atomic`): muda para `EM_EXECUCAO`, sincroniza pedido e dispara `"execucao_iniciada"`.
   - `solicitar_aceite(...)` (`L152-171`, `@transaction.atomic`): muda para `AGUARDANDO_ACEITE`, sincroniza pedido, gera `CicloMagicLink(ACEITE_CICLO)` (7d) e dispara `"aceite_solicitado"`.
   - `reenviar_magic_link(...)` (`L175-211`, `@transaction.atomic`): aceita somente `AGUARDANDO_APROVACAO` ou `AGUARDANDO_ACEITE` (caso contrário lança `ValidationError`); gera novo `CicloMagicLink` de 7d e redispara a notificação correspondente.
   - `validar_tolerancia_horas(horas_estimadas, horas_realizadas, justificativa="")` (`L214-236`, RF-CIC-05): quando `horas_estimadas > 0`, calcula `limite = horas_estimadas * Decimal("1.30")`. Se `horas_realizadas > limite`, define `excesso = True` e exige `justificativa.strip()` não vazia (senão lança `ValidationError`).
   - `aceitar_ciclo(...)` (`L240-369`, `@transaction.atomic`):
     1. Valida regra de tolerância +30% via `validar_tolerancia_horas`.
     2. Atualiza `Ciclo` para `ACEITO` com `aceito_em/por/ip/user_agent/metodo`.
     3. Se `excesso_tolerancia` e houver `contrato`: registra `ContratoAuditLog(ACEITE)` e tenta `ForensicAuditService.registrar_evento(tipo_evento="CICLO_ACEITE_EXCECAO_TOLERANCIA", nivel_relevancia=N1, ...)` dentro de `try/except`. *Nota técnica:* `ForensicAuditService` exige justificativa >= 10 chars para `N1`, enquanto `validar_tolerancia_horas` aceita qualquer string não vazia — justificativas curtas (< 10 chars) são silenciadas no bloco `except` da auditoria forense com apenas `logger.warning`.
     4. Se `ciclo.horas_realizadas > 0`: invoca `SaldoService.consumir(...)` debitando as horas realizadas do contrato.
     5. Chama `PedidoService.sincronizar_status_pedido`.
     6. Gera `CicloMagicLink(AVALIACAO_CICLO)` com expiração no fim do dia (`datetime.max.time()`) de `contrato.data_termino` ou `now() + 90 dias` (atualizando `ciclo.token_acesso`).
     7. Dispara notificação `"ciclo_aceito"` e envia e-mail de avaliação (`NotificacaoService.enviar_email_avaliacao`) para `aceito_por`, com fallback para o primeiro `CLIENTE_GERENTE` ativo ou primeiro usuário ativo do cliente.
   - `recusar_aceite(...)` (`L373-392`, `@transaction.atomic`): exige `justificativa.strip()`, regride o ciclo para `EM_EXECUCAO`, sincroniza pedido e dispara `"aceite_recusado"`.
   - `registrar_avaliacao(...)` (`L396-483`, `@transaction.atomic`): exige `ciclo.status == StatusCiclo.ACEITO` e `1 <= int(nota) <= 5`; resolve `avaliador_real` na cascata usuário autenticado → `ciclo.aceito_por` → `CLIENTE_GERENTE` ativo → usuário ativo do cliente; executa `AvaliacaoCiclo.objects.update_or_create`; registra `ContratoAuditLog(AVALIACAO_CICLO)` e dispara `"ciclo_avaliado"`.
2. **`CicloMagicLinkService`** (`services.py:486-695`) 🟢:
   - `resolver_magic_link(token)` (`L488-537`): busca `CicloMagicLink` aceitando string, `uuid.UUID`, `.hex` e `str(uuid)`; mantém retrocompatibilidade buscando `Ciclo.token_acesso` e materializando `CicloMagicLink` sob demanda.
   - `obter_dados_visualizacao(magic_link)` (`L540-572`): retorna contexto completo para a UI pública (`excede_tolerancia`, `limite_tolerancia`, `expirado`, `usado`, `contrato_saldo`, dados do ciclo/cliente/contrato).
   - `processar_acao(magic_link, acao, dados, usuario, ip_origem, user_agent)` (`L576-695`, `@transaction.atomic`): rejeita `rejeitar`/`recusar` com HTTP `403`; valida `usado` (`409`) e `expira_em` (`410`); executa `aprovar` (`metodo="MAGIC_LINK"`), `aceitar` (`metodo="MAGIC_LINK"`, traduzindo `ValidationError` para `400`) ou `avaliar` (`via_magic_link=True`); marca `magic_link.usado = True` com IP/UA/timestamp.
3. **`CicloViewSet` e `MagicLinkCicloView`** (`backend/apps/ciclos/views.py:15-206`) 🟢:
   - `CicloViewSet` (`L15-169`): `perform_create` define `operador = validated_data.get("operador") or request.user` e sincroniza o pedido. Actions `IsEmpresaUser`: `referenciar_anexo` (exige `anexo.pedido_id == ciclo.pedido_id`), `desvincular_anexo`, `apresentar_orcamento`, `iniciar_execucao`, `solicitar_aceite`, `reenviar_magic_link`. Actions `IsClienteGerente`: `aprovar`, `rejeitar`, `aceitar`, `recusar`, `avaliar`.
   - `MagicLinkCicloView` (`L171-206`, `GET/POST /api/v1/ciclos/publico/<uuid:token>/`): endpoint público (`authentication_classes = []`, `AllowAny`).

#### 2.5.3 Achados Críticos e Dívidas Técnicas Confirmadas (`ciclos`) 🟢
1. **`NameError` latente em `views.py:119` e `views.py:138`:** As actions `reenviar_magic_link` e `aceitar` capturam `except ValidationError as e:`, porém `ValidationError` não é importado em `backend/apps/ciclos/views.py` — qualquer erro de validação (como estouro de tolerância +30% sem justificativa no `/aceitar/` autenticado) levantará `NameError` (HTTP 500) em vez de HTTP 400.
2. **Ausência de isolamento multi-tenant em `CicloViewSet`:** Não sobrescreve `get_queryset()`, expondo todos os ciclos via `GET /api/v1/ciclos/` para qualquer usuário autenticado.
3. **Ausência de guardas de transição de estado:** Apenas `reenviar_magic_link` e `registrar_avaliacao` verificam o status atual do ciclo antes da transição; `aprovar_orcamento`, `iniciar_execucao`, `solicitar_aceite` e `aceitar_ciclo` não bloqueiam chamadas fora de ordem.
4. **`processar_acao` não valida compatibilidade entre `acao` e `magic_link.tipo_acao`:** Verifica apenas expiração e uso único, sem impedir que um token de `aprovacao_orcamento` seja submetido com `acao="aceitar"`.

#### 2.5.4 Metadados, Constantes e Configurações (`ciclos`)
- Tolerância de horas sobre orçamento aprovado: **+30%** (`Decimal("1.30")`, `services.py:227,555`) 🟢.
- Expiração de Magic Links: **7 dias** padrão (`services.py:19,533`); `AVALIACAO_CICLO` usa `contrato.data_termino` (23:59:59) ou fallback **90 dias** (`services.py:332-335`) 🟢.
- Escala de avaliação: **1 a 5** (`models.py:134`, `services.py:417`), comentário máx. **2000 caracteres** (`models.py:136`) 🟢.
- Eventos de notificação emitidos: `"orcamento_apresentado"`, `"orcamento_aprovado"`, `"orcamento_rejeitado"`, `"execucao_iniciada"`, `"aceite_solicitado"`, `"ciclo_aceito"`, `"aceite_recusado"`, `"ciclo_avaliado"` 🟢.
- Dependências de módulo: `pedidos`, `tarefas`, `saldo`, `contratos` (`ContratoAuditLog`, `ForensicAuditService`), `notificacoes` (`NotificacaoService`), `accounts`, `core` (`TimeStampedModel`, `permissions`, `utils`) 🟢.

---

### 2.6 Módulo `tarefas` (`backend/apps/tarefas/`)
**Propósito:** Decomposição de ciclos de atendimento em tarefas executáveis com apontamento de horas estimadas/realizadas e recálculo atômico automático de `Ciclo.horas_realizadas` a cada gravação ou exclusão 🟢 (`backend/apps/tarefas/`).

#### 2.6.1 Modelos e Estruturas de Dados (1 modelo + 1 enum)
- **`StatusTarefa(models.TextChoices)`** (`backend/apps/tarefas/models.py:6-9`) 🟢: `prevista` ("Prevista"), `realizada` ("Realizada"), `cancelada` ("Cancelada").
- **`Tarefa(TimeStampedModel)`** (`models.py:11-50`, tabela `shm_tarefa`, ordering `["criado_em"]`) 🟢:
  - `ciclo` (`FK ciclos.Ciclo`, `CASCADE`, `related_name="tarefas"`), `descricao` (`TextField`), `horas_estimadas` (`Decimal(8,2)`, padrão `0.00`), `horas_realizadas` (`Decimal(8,2)`, padrão `0.00`), `status` (`CharField(15)`, padrão `StatusTarefa.PREVISTA`), `operador` (`FK User`, `SET_NULL`, `related_name="tarefas_executadas"`).
  - **Hooks ORM sobrescritos** (`models.py:39-50`): `save()` e `delete()` encapsulam a operação em `transaction.atomic()` e disparam `TarefaService.recalcular_horas_ciclo(ciclo)` imediatamente após a persistência/remoção.
- **Serializer (DTO)** (`backend/apps/tarefas/serializers.py:5-23`) 🟢:
  - `TarefaSerializer`: expõe `operador_nome` (`operador.get_full_name`) e `status_display` (`get_status_display`), impõe `min_value=Decimal("0.00")` em `horas_estimadas` e `horas_realizadas`, e `validate_descricao` (`L20-23`) rejeita strings vazias/em branco aplicando `.strip()`.

#### 2.6.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/tarefas/`)
Rotas montadas sob `/api/v1/tarefas/` via `DefaultRouter` (`backend/config/urls.py:39`, `backend/apps/tarefas/urls.py:1-7`) 🟢:
1. **`TarefaService.recalcular_horas_ciclo(ciclo)`** (`backend/apps/tarefas/services.py:16-32`) 🟢:
   - Agrega `ciclo.tarefas.filter(status=StatusTarefa.REALIZADA).aggregate(total=Coalesce(Sum("horas_realizadas"), Decimal("0.00")))["total"]`.
   - Grava o total resultante em `ciclo.horas_realizadas` com `save(update_fields=["horas_realizadas", "atualizado_em"])`. Não altera `ciclo.horas_estimadas`.
2. **Wrappers transacionais de serviço** (`services.py:35-91`) 🟢:
   - `criar_tarefa` (`L35-59`), `atualizar_tarefa` (`L62-76`) e `remover_tarefa` (`L79-91`): encapsulam CRUD em `@transaction.atomic` com logs estruturados; o recálculo do ciclo ocorre via os hooks `Tarefa.save()`/`delete()`.
3. **`TarefaViewSet`** (`backend/apps/tarefas/views.py:9-36`) 🟢:
   - `get_permissions()` (`L13-16`): exige `IsEmpresaUser` para mutações (`create`, `update`, `partial_update`, `destroy`) e `IsAuthenticated` para leitura (`list`, `retrieve`).
   - Opera via `ModelViewSet` padrão (`perform_create` e `perform_destroy` apenas adicionam logging estruturado; não chamam `TarefaService` diretamente porque `save()`/`delete()` do modelo já garantem o recálculo).

#### 2.6.3 Achados Técnicos e Limitações Observadas (`tarefas`) 🟢
1. **Ausência de filtro de tenant em `TarefaViewSet.get_queryset()`:** A listagem/consulta (`views.py:10`) usa `Tarefa.objects.select_related("ciclo", "operador").all()`, permitindo que qualquer usuário autenticado liste tarefas de outros clientes caso acesse `/api/v1/tarefas/`.
2. **Bypass do recálculo em operações ORM em lote:** Métodos `QuerySet.update()`, `QuerySet.delete()` e `bulk_create()` não executam `Tarefa.save()`/`delete()`, podendo dessincronizar `Ciclo.horas_realizadas`.
3. **Reatribuição de `ciclo` em `Tarefa.save()`:** Caso `tarefa.ciclo` seja alterado em uma atualização, apenas o novo ciclo é recalculado (o ciclo anterior não sofre recálculo).
4. **Ausência de trava de ciclo `ACEITO`:** Nem `Tarefa.save()`/`delete()` nem `TarefaViewSet` bloqueiam alteração/remoção de tarefas após o ciclo já ter sido aceito e debitado do saldo contratual.

#### 2.6.4 Metadados, Constantes e Configurações (`tarefas`)
- Restrição mínima numérica no serializer: `min_value=Decimal("0.00")` para `horas_estimadas` e `horas_realizadas` (`serializers.py:9,12`) 🟢.
- Sem variáveis de ambiente próprias ou Feature Flags 🟢.
- Dependências de módulo: `ciclos`, `core` (`TimeStampedModel`, `IsEmpresaUser`), `accounts` (`AUTH_USER_MODEL`) 🟢.


---

### 2.7 Módulo `saldo` (`backend/apps/saldo/`)
**Propósito:** Ledger contábil imutável de horas contratuais, registrando consumos de ciclo, transferências entre contratos do mesmo cliente, reabastecimentos manuais, migração de saldo de contratos encerrados e compensação de saldo devedor anterior 🟢 (`backend/apps/saldo/`).

#### 2.7.1 Modelos e Estruturas de Dados (3 modelos + 1 enum)
- **`TipoOperacaoSaldo(models.TextChoices)`** (`backend/apps/saldo/models.py:7-12`) 🟢: `consumo` ("Consumo de Ciclo"), `transferencia_envio` ("Transferência (Envio)"), `transferencia_recebimento` ("Transferência (Recebimento)"), `reabastecimento` ("Reabastecimento de Horas"), `estorno` ("Estorno / Correção").
- **`HistoricoSaldo(models.Model)`** (`models.py:14-60`, tabela `shm_historico_saldo`, ordering `["-criado_em"]`, PK `UUIDField`) 🟢:
  - Ledger append-only por convenção com `contrato` (`FK contratos.Contrato`, `PROTECT`), `tipo_operacao` (`CharField(30)`, indexado), `quantidade` (`Decimal(8,2)`, negativa em consumo/envio, positiva em recebimento/reabastecimento), `saldo_resultante` (`Decimal(10,2)`), `autor` (`FK User`, `SET_NULL`), `descricao`, `pedido` (`FK pedidos.Pedido`, `SET_NULL`), `ciclo` (`FK ciclos.Ciclo`, `SET_NULL`), `operacao_original_id` (`UUIDField`), `ip_origem` (`GenericIPAddressField`), `user_agent` (`TextField`), `metodo_aprovacao` (`CharField(50)`, padrão `"APP"`) e `criado_em` (`auto_now_add=True`, indexado).
- **`TransferenciaSaldo(TimeStampedModel)`** (`models.py:62-71`, tabela `shm_transferencia_saldo`, PK `UUIDField`) 🟢:
  - Registra `contrato_origem` (`PROTECT`, `related_name="transferencias_enviadas"`), `contrato_destino` (`PROTECT`, `related_name="transferencias_recebidas"`), `quantidade` (`Decimal(8,2)`), `motivo` (`TextField`) e `autor` (`FK User`, `PROTECT`).
- **`Reabastecimento(TimeStampedModel)`** (`models.py:73-81`, tabela `shm_reabastecimento`, PK `UUIDField`) 🟢:
  - Registra `contrato` (`PROTECT`, `related_name="reabastecimentos"`), `quantidade` (`Decimal(8,2)`), `motivo` (`TextField`) e `autor` (`FK User`, `PROTECT`).
- **Serializer (DTO)** (`backend/apps/saldo/serializers.py:4-11`) 🟢:
  - `HistoricoSaldoSerializer`: serializa todos os campos (`fields = "__all__"`) acrescidos de `tipo_operacao_display`, `autor_nome` (`autor.get_full_name`) e `contrato_numero` (`contrato.numero`), todos `read_only=True`.

#### 2.7.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/saldo/`)
Rotas montadas sob `/api/v1/saldo/` via `DefaultRouter` (`backend/config/urls.py:40`, `backend/apps/saldo/urls.py:1-7`) 🟢:
1. **Lock ordenado anti-deadlock (`_obter_par_contratos_com_lock_ordenado`)** (`backend/apps/saldo/services.py:11-29`) 🟢:
   - Rejeita `contrato_origem_id == contrato_destino_id` (`ValidationError`).
   - Ordena os IDs deterministicamente (`sorted(..., key=lambda x: str(x))`) e executa uma única query `Contrato.objects.select_for_update().filter(id__in=ids_ordenados).order_by("id")`, eliminando risco de deadlock em transferências simultâneas cruzadas.
2. **Movimentação contábil dupla (`_executar_transferencia_contabil_atomica`)** (`services.py:32-86`) 🟢:
   - Cria `TransferenciaSaldo`, debita `contrato_origem.saldo` (gerando `HistoricoSaldo` `transferencia_envio` com `-quantidade`) e credita `contrato_destino.saldo` (gerando `HistoricoSaldo` `transferencia_recebimento` com `+quantidade`).
3. **`SaldoService.consumir(...)`** (`services.py:92-163`, `@transaction.atomic`) 🟢:
   - Adquire `select_for_update()` no contrato; retorna `None` se `horas <= 0`.
   - Subtrai `horas` de `contrato.saldo` (permitindo saldo negativo/devedor) e soma em `contrato.horas_consumidas`.
   - Grava `HistoricoSaldo(CONSUMO)` com IP, User-Agent e `metodo_aprovacao`.
   - Dispara `ForensicAuditService.registrar_evento("SALDO_CONSUMO_CICLO", N2)` em bloco `try/except`.
   - Dispara alertas automáticos (`NotificacaoService.notificar_alerta_saldo`) quando `contrato.horas_contratadas > 0`:
     - **`80_porcento`:** cruzamento descendente do patamar de 20% restante (`saldo_anterior > franquia * 0.20` e `0 < novo_saldo <= franquia * 0.20`).
     - **`saldo_esgotado`:** cruzamento de saldo positivo para zero ou negativo (`saldo_anterior > 0` e `novo_saldo <= 0`).
4. **`SaldoService.transferir(...)`** (`services.py:168-186`, `@transaction.atomic`) 🟢:
   - Exige `quantidade > 0`, mesmo `cliente_id` entre origem e destino, e `c_origem.saldo >= quantidade`; delega a `_executar_transferencia_contabil_atomica`.
5. **`SaldoService.reabastecer(...)`** (`services.py:190-232`, `@transaction.atomic`) 🟢:
   - Exige `quantidade > 0`, bloqueia o contrato (`select_for_update`), cria `Reabastecimento`, soma `quantidade` ao `contrato.saldo`, cria `HistoricoSaldo(REABASTECIMENTO)` e registra evento pericial `N1` (`SALDO_REABASTECIMENTO`) com `justificativa=motivo`.
6. **`SaldoService.migrar_saldo_contratos_vencidos(...)`** (`services.py:236-292`, `@transaction.atomic`) 🟢:
   - Adquire lock ordenado, exige mesmo `cliente_id`, contratos distintos e `c_origem.saldo > 0`.
   - Se `quantidade` for `None` ou `<= 0`, migra o saldo remanescente integral (`c_origem.saldo`); valida `qtd_migrar <= c_origem.saldo`.
   - Executa `_executar_transferencia_contabil_atomica` com IP/UA e delega auditoria/notificações contratuais para `ContratoService.notificar_e_auditar_migracao_saldo`.
7. **`SaldoService.compensar_debito_contrato_anterior(...)`** (`services.py:296-357`, `@transaction.atomic`) 🟢:
   - Adquire lock ordenado entre `contrato_novo` e `contrato_devedor`; exige mesmo `cliente_id`, `c_devedor.saldo < 0`, `0 < quantidade <= abs(c_devedor.saldo)` e `c_novo.saldo >= quantidade`.
   - Debita `c_novo` e credita `c_devedor` via `_executar_transferencia_contabil_atomica`, depois aciona `ContratoService.notificar_e_auditar_compensacao_debito`.
8. **`SaldoViewSet`** (`backend/apps/saldo/views.py:15-174`, `ReadOnlyModelViewSet`) 🟢:
   - `get_queryset()` (`L19-29`): aplica filtro opcional `?contrato=<id>` e isolamento multi-tenant (`is_empresa` vê todos; usuário com `cliente_id` vê apenas `contrato__cliente_id=user.cliente_id`; demais recebem `qs.none()`).
   - Actions administrativas restritas a `IsEmpresaAdmin`: `POST /transferir/`, `POST /reabastecer/`, `GET /contratos_elegiveis/?cliente_id=&destino_id=` (via `Contrato.objects.elegiveis_para_migracao`), `POST /migrar/`, `GET /contratos_devedores/?cliente_id=` (via `Contrato.objects.devedores`) e `POST /compensar_debito/`.

#### 2.7.3 Achados Técnicos e Limitações Observadas (`saldo`) 🟢
1. **Funcionalidade de Estorno declarada mas não implementada:** `TipoOperacaoSaldo.ESTORNO` (`models.py:12`) e `HistoricoSaldo.operacao_original_id` (`models.py:47`) existem no schema, porém não há método em `SaldoService` nem endpoint em `SaldoViewSet` que produza ou processe estornos.
2. **Assimetria de rastreamento forense IP/User-Agent:** Enquanto `consumir`, `migrar` e `compensar_debito` recebem e gravam `ip_origem` e `user_agent`, os endpoints `transferir` (`views.py:31-38`) e `reabastecer` (`views.py:40-46`) não extraem nem encaminham IP/UA para `HistoricoSaldo`.
3. **Imutabilidade apenas por convenção de API/serviço:** `HistoricoSaldo` não bloqueia `save()` de atualização nem `delete()` em nível de ORM, e `HistoricoSaldoAdmin` (`admin.py:4-10`) define `readonly_fields` mas não sobrescreve `has_delete_permission`.
4. **Conversão direta de `Decimal(str(...))` em `views.py:35,43,83,152`:** Entradas malformadas (ex.: strings não numéricas) levantam `decimal.InvalidOperation` sem tratamento local na view.
5. **Importação não utilizada em `services.py:245`:** `ContratoAuditLog` e `TipoEventoContratoAudit` são importados dentro de `migrar_saldo_contratos_vencidos`, mas o registro é delegado a `ContratoService.notificar_e_auditar_migracao_saldo`.

#### 2.7.4 Metadados, Constantes e Configurações (`saldo`)
- Limiar de alerta de consumo de franquia: **20% restante / 80% consumido** (`Decimal("0.20")`, `services.py:155`) 🟢.
- Níveis forenses aplicados: `N2` para `SALDO_CONSUMO_CICLO` (`services.py:133`) e `N1` com justificativa obrigatória para `SALDO_REABASTECIMENTO` (`services.py:220-223`) 🟢.
- `metodo_aprovacao` padrão em `HistoricoSaldo`: `"APP"` (`models.py:50`, `services.py:100`) 🟢.
- Dependências de módulo: `contratos` (`Contrato`, `ContratoService`, `ForensicAuditService`), `notificacoes` (`NotificacaoService`), `pedidos` (FK), `ciclos` (FK), `accounts` (`AUTH_USER_MODEL`), `core` (`TimeStampedModel`, `IsEmpresaAdmin`, `get_client_ip`, `get_client_user_agent`) 🟢.


---

### 2.8 Módulo `comunicacao` (`backend/apps/comunicacao/`)
**Propósito:** Sistema de comentários em thread (1 nível de respostas via `parent`), anexos híbridos (VPS + Google Drive com hash SHA-256), reações por toggle idempotente e conversão de comentários de ciclo em tarefas técnicas 🟢 (`backend/apps/comunicacao/`).

#### 2.8.1 Modelos e Estruturas de Dados (3 modelos)
- **`Comentario(TimeStampedModel)`** (`backend/apps/comunicacao/models.py:15-33`, tabela `shm_comentario`, ordering `["criado_em"]`, PK `UUIDField`) 🟢:
  - Vincula-se opcionalmente a `ciclo` (`FK ciclos.Ciclo`, `CASCADE`, `related_name="comentarios"`), `tarefa` (`FK tarefas.Tarefa`, `SET_NULL`, `related_name="comentarios"`) e `parent` (`FK self`, `CASCADE`, `related_name="respostas"`).
  - Armazena `autor` (`FK User`, `PROTECT`, `related_name="comentarios"`), `texto` (`TextField(max_length=4000)`) e `tarefa_convertida` (`FK tarefas.Tarefa`, `SET_NULL`, `related_name="comentarios_origem"`).
- **`AnexoComentario(TimeStampedModel)`** (`models.py:36-48`, tabela `shm_anexo_comentario`, PK `UUIDField`) 🟢:
  - Campos: `comentario` (`FK Comentario`, `CASCADE`, `related_name="anexos"`), `arquivo` (`FileField(upload_to=caminho_anexo_comentario)`), `nome_original` (`CharField(255)`), `tamanho` (`IntegerField`, padrão `0`) e `hash_sha256` (`CharField(64)`, padrão `""`, adicionado na migration `0004`).
  - **Signals acoplados:**
    - `disparar_sincronizacao_anexo_comentario` (`post_save`, `models.py:51-79`): calcula `hash_sha256` em disco se ainda vazio (via `AnexoComentario.objects.filter(...).update`), resolve `cliente = instance.comentario.ciclo.pedido.cliente` e agenda espelhamento no Google Drive via `agendar_sincronizacao_arquivo`.
    - `remover_arquivo_fisico_anexo_comentario` (`post_delete`, `models.py:82-99`): consulta `RegistroSincronizacaoDrive`, agenda expurgo no Drive (`agendar_expurgo_arquivo_drive`) se houver `gdrive_file_id`, e remove o arquivo físico local (`instance.arquivo.delete(save=False)`).
- **`ReacaoComentario(TimeStampedModel)`** (`models.py:102-131`, tabela `shm_reacao_comentario`) 🟢:
  - Campos: `comentario` (`FK Comentario`, `CASCADE`, `related_name="reacoes"`), `autor` (`FK User`, `CASCADE`, `related_name="reacoes_comentarios"`), `tipo` (`CharField(20)`, padrão `"curtir"`).
  - Restrição de unicidade: `unique_together = ("comentario", "autor", "tipo")` (`models.py:126`).
- **Serializers (DTOs)** (`backend/apps/comunicacao/serializers.py:5-76`) 🟢:
  - `AnexoComentarioSerializer`, `ReacaoComentarioSerializer`, `BaseComentarioSerializer` (computa `reacoes_count` e `user_reacted` em O(1) aproveitando `_prefetched_objects_cache` quando presente), `RespostaComentarioSerializer` (flat, sem recursão infinita) e `ComentarioSerializer` (inclui `respostas` aninhadas).

#### 2.8.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/comunicacao/`)
Rotas montadas sob `/api/v1/comunicacao/comentarios/` via `DefaultRouter` (`backend/config/urls.py:41`, `backend/apps/comunicacao/urls.py:1-7`) 🟢:
1. **`ComentarioService.criar_comentario(serializer, autor, arquivos=None)`** (`backend/apps/comunicacao/services.py:15-46`, `@transaction.atomic`) 🟢:
   - Se houver `arquivos`, valida o limite máximo de **3 arquivos** por comentário/resposta e executa `validar_arquivo_anexo(arq)` (validação de 25 MB e tipo em `apps.core.validators`).
   - Persiste o comentário com `autor=autor`, cria um `AnexoComentario` por arquivo (disparando os signals de hash + Drive) e chama `NotificacaoService.notificar_novo_comentario(comentario)` dentro de `try/except` com `logger.warning`.
2. **`ComentarioService.toggle_reacao(comentario, autor, tipo="like")`** (`services.py:49-65`) 🟢:
   - Executa `ReacaoComentario.objects.get_or_create(comentario=comentario, autor=autor, tipo=tipo)`. Se já existia (`not created`), remove (`reacao.delete()`) e retorna `("removida", tipo, total, False)`; caso contrário retorna `("adicionada", tipo, total, True)`.
3. **`ComentarioService.converter_em_tarefa(comentario, operador, descricao=None, horas_estimadas=None)`** (`services.py:68-93`) 🟢:
   - Exige `comentario.ciclo` preenchido (`ValueError` caso contrário). Usa `horas_estimadas` ou padrão `Decimal("1.00")` e `descricao` ou `comentario.texto`.
   - Dentro de `transaction.atomic()`, cria `Tarefa(status=StatusTarefa.PREVISTA, operador=operador)` e grava `comentario.tarefa_convertida = tarefa`.
4. **`ComentarioViewSet` e `IsAuthorOrReadOnly`** (`backend/apps/comunicacao/views.py:10-116`) 🟢:
   - `IsAuthorOrReadOnly` (`L10-19`): libera métodos seguros (`SAFE_METHODS`) para qualquer usuário autenticado e restringe edição/exclusão (`PUT`, `PATCH`, `DELETE`, `remover_anexo`) ao `obj.autor_id == request.user.id`.
   - `get_queryset()` (`L26-49`): aplica `select_related` e `prefetch_related` para evitar N+1, filtra por `?ciclo=` e `?tarefa=`, restringe a listagem padrão a `parent__isnull=True` (salvo se `?include_replies=` estiver preenchido) e filtra `ciclo__pedido__cliente_id=user.cliente_id` quando `not user.is_empresa and user.cliente_id`.
   - `perform_create()` (`L56-66`): aceita multipart nos campos `"arquivos"` ou `"anexos"`, traduz `DjangoValidationError` para HTTP 400 (`DRFValidationError`).
   - Actions customizadas:
     - `DELETE|POST /{id}/remover_anexo/` (`L68-85`, `IsAuthorOrReadOnly`): remove `AnexoComentario` do comentário e dispara `post_delete` (limpeza local + Drive).
     - `POST /{id}/reagir/` (`L87-102`, `IsAuthenticated`): toggle idempotente de reação.
     - `POST /{id}/converter_em_tarefa/` (`L104-116`, `IsEmpresaUser`): converte o comentário em `Tarefa`.

#### 2.8.3 Achados Técnicos e Limitações Observadas (`comunicacao`) 🟢
1. **Divergência no valor padrão de `tipo` de reação:** `ReacaoComentario.tipo` define `default="curtir"` no modelo (`models.py:120`), enquanto `ComentarioService.toggle_reacao` (`services.py:49`), `ComentarioViewSet.reagir` (`views.py:91`) e `BaseComentarioSerializer.get_user_reacted` (`serializers.py:45-46`) assumem `"like"`. Reações criadas via ORM/Admin com default `"curtir"` não são contadas em `user_reacted`.
2. **Silenciamento total de erros nos signals de anexo:** Ambos os receivers em `models.py:78-79,98-99` usam `except Exception: pass` sem log, podendo ocultar falhas no cálculo de SHA-256, agendamento ao Google Drive ou remoção do arquivo local.
3. **Filtro multi-tenant em `get_queryset()` condicionado a `user.cliente_id` e `ciclo`:** Usuários não-empresa sem `cliente_id` não caem no filtro (`views.py:47-48`), e comentários sem `ciclo` ficam invisíveis para usuários de cliente que possuem `cliente_id`.
4. **Remoção em cascata vs. signal `post_delete`:** Ao excluir um `Comentario`, o Django aciona `post_delete` nos `AnexoComentario` filhos, porém não há guarda impedindo exclusão/edição quando o comentário já foi convertido em tarefa (`tarefa_convertida`) ou pertence a ciclo `ACEITO`.

#### 2.8.4 Metadados, Constantes e Configurações (`comunicacao`)
- Limite máximo de texto por comentário: **4000 caracteres** (`models.py:20`) 🟢.
- Limite de anexos por comentário/resposta: **3 arquivos** (`services.py:20`) com validação de **25 MB** delegada a `validar_arquivo_anexo` 🟢.
- Horas estimadas padrão na conversão em tarefa: **`Decimal("1.00")`** (`services.py:74`, `views.py:114`) 🟢.
- Dependências de módulo: `ciclos`, `tarefas`, `notificacoes` (`NotificacaoService.notificar_novo_comentario`), `core` (`TimeStampedModel`, `IsEmpresaUser`, `validar_arquivo_anexo`, `storage`, `RegistroSincronizacaoDrive`), `accounts` (`AUTH_USER_MODEL`) 🟢.


---

### 2.9 Módulo `notificacoes` (`backend/apps/notificacoes/`)
**Propósito:** Motor central de notificações transacionais (e-mail HTML/texto + alertas in-app), timeline auditável de eventos do pedido/ciclo/agendamento, matriz declarativa configurável de destinatários (`ConfiguracaoNotificacao`), supressão para o autor e agendador diário de expiração de contratos 🟢 (`backend/apps/notificacoes/`).

#### 2.9.1 Modelos e Estruturas de Dados (3 modelos + 2 enums)
- **`TipoEventoTimeline(models.TextChoices)`** (`backend/apps/notificacoes/models.py:5-16`) 🟢: `pedido_criado`, `orcamento_apresentado`, `orcamento_aprovado`, `orcamento_rejeitado`, `execucao_iniciada`, `aceite_solicitado`, `ciclo_aceito`, `aceite_recusado`, `agendamento_criado`, `agendamento_remarcado`, `agendamento_cancelado`.
- **`TimelineEvent(models.Model)`** (`models.py:18-31`, tabela `shm_timeline_event`, ordering `["-timestamp"]`) 🟢:
  - Registra linha do tempo forense vinculada a `pedido` (`FK pedidos.Pedido`, `CASCADE`), `ciclo` (`FK ciclos.Ciclo`, `SET_NULL`), `agendamento` (`FK schedule.Agendamento`, `SET_NULL`, migration `0005`), `tipo` (`CharField(30)`), `descricao` (`CharField(255)`), `autor` (`FK User`, `SET_NULL`), `ip_origem` (`GenericIPAddressField`, migration `0002`), `user_agent` (`TextField`, migration `0002`) e `timestamp` (`auto_now_add=True`, indexado).
- **`Notification(TimeStampedModel)`** (`models.py:33-42`, tabela `shm_notification`, ordering `["-criado_em"]`) 🟢:
  - Notificações in-app por usuário (`usuario` `FK User` `CASCADE`, `titulo` `CharField(200)`, `mensagem` `TextField`, `url` `CharField(255)`, `lida` `BooleanField(default=False, db_index=True)`).
- **`CategoriaNotificacao(models.TextChoices)`** (`models.py:45-52`) 🟢: `autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos`, `schedule`.
- **`ConfiguracaoNotificacao(TimeStampedModel)`** (`models.py:55-86`, tabela `shm_configuracao_notificacao`, ordering `["categoria", "codigo"]`) 🟢:
  - Matriz declarativa por evento (`codigo` único indexado, `categoria`, `nome`, `descricao`), canais (`ativo_email`, `ativo_in_app`), flags por papel (`notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum`, `notificar_gestor_contrato`, `notificar_emails_cc`), regra de supressão (`nao_enviar_autor`, padrão `True`, migration `0004`), `emails_adicionais` (`JSONField`) e `bloqueado_edicao` (`BooleanField`).
- **Serializers (DTOs)** (`backend/apps/notificacoes/serializers.py:4-53`) 🟢:
  - `TimelineEventSerializer`, `NotificationSerializer` e `ConfiguracaoNotificacaoSerializer` (bloqueia alteração de `codigo`, `categoria`, `nome`, `descricao`, `bloqueado_edicao` e rejeita `ativo_email=False` quando `bloqueado_edicao=True`).

#### 2.9.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/notificacoes/`)
Rotas montadas sob `/api/v1/notificacoes/` via `DefaultRouter` (`backend/config/urls.py:42`, `backend/apps/notificacoes/urls.py:1-9`) registrando `/notificacoes/`, `/timeline/` e `/configuracoes-notificacoes/` 🟢:
1. **Catálogo Declarativo e Resolução de Destinatários (`NotificacaoConfigService`)** (`backend/apps/notificacoes/config_service.py:7-704`) 🟢:
   - `CONFIGURACOES_PADRAO` (`L7-575`): declara **35 eventos padrão** distribuídos nas 7 categorias (`AUTH_MAGIC_LOGIN` possui `bloqueado_edicao=True`).
   - `garantir_configuracoes_padrao()` (`L580-593`): faz `get_or_create` para os 35 eventos e sincroniza `nao_enviar_autor` caso divirja do catálogo.
   - `resolver_destinatarios_evento(codigo, pedido, ciclo, contrato, cliente, autor)` (`L609-704`): resolve `(enviar_email, enviar_in_app, destinatarios_usuarios, emails_cc_filtrados)` coletando usuários ativos por papel (`EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `CLIENTE_GERENTE`, `CLIENTE_ANALISTA`) + `ciclo.operador`, descartando `autor` se `nao_enviar_autor=True`, agregando `gestor_email`, `contrato.emails_notificacao`, `cliente.emails_notificacao_padrao` e `cfg.emails_adicionais`, e removendo duplicados e e-mails já pertencentes a `destinatarios_usuarios` ou ao próprio `autor`.
2. **Motor de Despacho (`NotificacaoService`)** (`backend/apps/notificacoes/services.py:10-705`) 🟢:
   - `notificar_novo_pedido(pedido)` (`L46-116`): grava `TimelineEvent(PEDIDO_CRIADO)` e despacha in-app + e-mail conforme `PEDIDO_CRIADO`.
   - `notificar_novo_comentario(comentario)` (`L119-180`): resolve `ciclo` e `pedido`, resume texto em até 120 chars e despacha conforme `COMENTARIO_CRIADO`.
   - `notificar_evento_ciclo(ciclo, tipo_evento, usuario_autor, justificativa, ip_origem, user_agent, token_magic_link)` (`L326-453`): mapeia 8 eventos de ciclo para `CONFIGURACOES_PADRAO`, registra `TimelineEvent` com IP/UA (exceto `ciclo_avaliado`), gera `Notification` via `bulk_create` e envia e-mail usando `_obter_destinatarios_email_por_grupo` quando `email_grupo` está definido (com fallback para `Cliente.email_contato` e CC de `Cliente.emails_notificacao_padrao` em `orcamento_apresentado` e `aceite_solicitado`).
   - `notificar_alerta_saldo(...)` (`L456-523`): despacha `SALDO_ALERTA_80_PORCENTO` ou `SALDO_ESGOTADO_OU_NEGATIVO` com fallback para `contrato.gestor_email`.
   - `notificar_expiracao_proxima(contrato, dias_restantes)` (`L527-587`): notifica `CONTRATO_EXPIRACAO_PROXIMA` e grava `ContratoAuditLog(ALTERACAO)` para controle de idempotência diária.
   - `enviar_email_avaliacao(ciclo, destinatario, magic_link)` (`L613-654`): consulta `AVALIACAO_ATENDIMENTO` e envia link `/magic-link/<token>`.
   - `_enviar_email(...)` (`L657-705`): renderiza HTML via `renderizar_email_transacional` (`email_templates.py:5-51`) e envia `EmailMultiAlternatives` com prefixo `[SHM] ` e `fail_silently=True`, anexando `FRONTEND_URL` a links relativos.
3. **Endpoints REST (`views.py:7-155`)** 🟢:
   - `NotificationViewSet` (`L7-23`): filtra `usuario=request.user`; actions `POST /{id}/marcar_lida/` e `POST /marcar_todas_lidas/`.
   - `TimelineViewSet` (`L25-34`, `ReadOnlyModelViewSet`): filtra opcionalmente por `?pedido=<id>`.
   - `ConfiguracaoNotificacaoViewSet` (`L37-155`): exige `is_empresa` ou `is_staff` em `check_permissions`, impede desativação de `ativo_email` em eventos `bloqueado_edicao=True`, e expõe `POST /resetar-padroes/` e `POST /{id}/testar-disparo/`.
4. **Automação de Startup, Cron Embutido e Management Commands** (`apps.py:9-99`, `management/commands/`) 🟢:
   - `NotificacoesConfig.ready()` (`apps.py:13-34`): fora de testes/migrações/reloader, dispara thread daemon `shm-notificacoes-startup-thread` que aguarda `1.5s`, executa `garantir_configuracoes_padrao()`, roda `call_command("verificar_expiracao_contratos")` e entra em `_loop_agendador_diario()` disparando diariamente às `08:00:00` (check a cada 30s).
   - `seed_notificacoes_config` (`12 linhas`): sincroniza `CONFIGURACOES_PADRAO` via CLI.
   - `verificar_expiracao_contratos` (`80 linhas`): avalia contratos `ATIVO` com `data_termino` nos marcos `--dias` (padrão `[30, 15, 7]`), evita duplicata diária checando `ContratoAuditLog` (`descricao__contains=f"{dias_restantes} dias"`, `criado_em__date=hoje`, salvo `--forcar`) e chama `NotificacaoService.notificar_expiracao_proxima`.

#### 2.9.3 Achados Técnicos e Limitações Observadas (`notificacoes`) 🟢
1. **Fallback indevido quando nenhum perfil está marcado na configuração (`services.py:146,394`):** Em `notificar_novo_comentario` e `notificar_evento_ciclo`, a expressão `destinatarios_set = dests_cfg if dests_cfg else NotificacaoService._obter_destinatarios_envolvidos(...)` interpreta um `set()` vazio (quando o admin desativa todos os papéis) como falsy e reverte para todos os envolvidos. Apenas `notificar_novo_pedido` (`L80`) verifica `if cfg`.
2. **Supressão hardcoded no canal in-app (`services.py:89-92,155-158,401-404`):** Mesmo se `cfg.nao_enviar_autor` for `False`, os loops de criação de `Notification` removem `autor.id`, contrariando a flag configurável.
3. **Reset parcial de `nao_enviar_autor` em todo boot (`config_service.py:590-593`):** `garantir_configuracoes_padrao()` sobrescreve `cfg.nao_enviar_autor` caso difira de `CONFIGURACOES_PADRAO`, desfazendo customizações do admin nessa flag após reinicialização.
4. **Canal de e-mail em eventos de ciclo ignora flags da matriz (`services.py:420-431`):** Quando `email_grupo` está definido no payload de ciclo, `_obter_destinatarios_email_por_grupo` substitui os usuários resolvidos por `ConfiguracaoNotificacao`.
5. **Interpolação direta no template HTML (`email_templates.py:41-42`):** `assunto` e `mensagem_texto` são inseridos sem escape HTML no corpo do e-mail.
6. **`TimelineViewSet` sem filtro de tenant (`views.py:25-34`):** Qualquer usuário autenticado pode consultar eventos de timeline passando `?pedido=<id>` ou listando `/timeline/` sem restrição por `cliente_id`.
7. **Thread daemon por processo WSGI/ASGI (`apps.py:30-34`):** Em implantações com múltiplos workers, cada processo inicia uma thread cron própria (mitigada no envio diário pela checagem em `ContratoAuditLog`, mas sujeita a race condition no startup simultâneo).
8. **`notificar_novo_comentario` omite `emails_cc` quando `destinatarios_set` está vazio (`services.py:172`):** Exige `destinatarios_set` não vazio para chamar `_enviar_email`.

#### 2.9.4 Metadados, Constantes e Configurações (`notificacoes`)
- Marcos padrão de expiração de contrato: **`[30, 15, 7]` dias** (`verificar_expiracao_contratos.py:18`) 🟢.
- Horário do agendador diário embutido: **`08:00:00`** no fuso do Django, polling de `30.0s` (`apps.py:72,85`) 🟢.
- Configurações via `settings`: `IS_TESTING`, `FRONTEND_URL` (fallback `http://localhost:5173`), `DEFAULT_FROM_EMAIL` (`apps.py:16`, `services.py:682,696`) 🟢.
- Dependências de módulo: `accounts` (`User`, `UserRole`), `pedidos`, `ciclos`, `contratos` (`Contrato`, `ContratoAuditLog`), `schedule` (`Agendamento` FK em `TimelineEvent`), `core` (`TimeStampedModel`) 🟢.


---

### 2.10 Módulo `schedule` (`backend/apps/schedule/`)
**Propósito:** Gestão de agendamentos de reuniões de suporte vinculados a clientes, pedidos, ciclos e tarefas, com controle de participantes, régua automática de 3 lembretes (`24h`, `30m`, `15m`), sincronização bidirecional com Google Calendar / Google Meet (com modo simulação e fallback não-Workspace), trilha pericial (`ForensicAuditLog` N2) e configuração Singleton (`ConfiguracaoSchedule`) 🟢 (`backend/apps/schedule/`).

#### 2.10.1 Modelos e Estruturas de Dados (4 modelos + 6 enums)
- **`TipoEventoSchedule(models.TextChoices)`** (`backend/apps/schedule/models.py:7-12`) 🟢: `alinhamento`, `orcamento`, `homologacao`, `suporte_emergencial`, `avulso`.
- **`StatusAgendamento(models.TextChoices)`** (`models.py:14-18`) 🟢: `agendado`, `em_andamento`, `realizado`, `cancelado`.
- **`TipoParticipante(models.TextChoices)`** (`models.py:103-107`) 🟢: `organizador`, `tecnico`, `cliente`, `convidado`.
- **`StatusPresenca(models.TextChoices)`** (`models.py:110-113`) 🟢: `pendente`, `confirmado`, `recusado`.
- **`MarcoLembrete(models.TextChoices)`** (`models.py:157-160`) 🟢: `24h`, `30m`, `15m`.
- **`StatusLembrete(models.TextChoices)`** (`models.py:163-168`) 🟢: `pendente`, `enviado`, `ignorado`, `cancelado`, `falha`.
- **`Agendamento(TimeStampedModel)`** (`models.py:20-100`, tabela `shm_agendamento`, ordering `["data_inicio"]`) 🟢:
  - PK `UUIDField` (`uuid.uuid4`), `cliente` (`FK clientes.Cliente`, `CASCADE`), `pedido` (`FK pedidos.Pedido`, `SET_NULL`), `ciclo` (`FK ciclos.Ciclo`, `SET_NULL`), `tarefa` (`FK tarefas.Tarefa`, `SET_NULL`), `organizador` (`FK User`, `PROTECT`), `titulo` (`CharField(150)`), `descricao`, `tipo`, `status` (indexado), `data_inicio` (indexado), `data_fim`, `duracao_minutos` (default `45`), `google_event_id` (indexado), `google_meet_link` (`URLField(500)`), `google_sincronizado` (`BooleanField`), `motivo_cancelamento`.
  - `save()` (`L93-100`): calcula `data_fim = data_inicio + timedelta(minutes=duracao_minutos)` quando ausente, ou recalcula `duracao_minutos` pela diferença em minutos (`diff > 0`) quando ambas as datas estão preenchidas.
- **`ParticipanteAgendamento(TimeStampedModel)`** (`models.py:116-154`, tabela `shm_participante_agendamento`, `unique_together=[("agendamento", "email")]`) 🟢:
  - PK `UUIDField`, `agendamento` (`CASCADE`), `usuario` (`FK User`, `SET_NULL`), `nome` (`CharField(100)`), `email` (`EmailField`), `tipo`, `status_presenca`.
- **`LembreteAgendamento(TimeStampedModel)`** (`models.py:171-199`, tabela `shm_lembrete_agendamento`, `unique_together=[("agendamento", "marco")]`, ordering `["data_prevista"]`) 🟢:
  - PK `UUIDField`, `agendamento` (`CASCADE`), `marco`, `status` (indexado), `data_prevista`, `disparado_em`, `erro_mensagem`.
- **`ConfiguracaoSchedule(TimeStampedModel)`** (`models.py:202-230`, tabela `shm_configuracao_schedule`, Singleton `id=1` via `get_solo()`) 🟢:
  - `calendar_id` (`CharField(255)`, default `"suporte-SHM"`), `atualizado_por` (`FK User`, `SET_NULL`).
- **Serializers (DTOs)** (`backend/apps/schedule/serializers.py:17-149`) 🟢:
  - `ParticipanteAgendamentoSerializer`, `LembreteAgendamentoSerializer`, `AgendamentoListSerializer`, `AgendamentoDetailSerializer` (inclui `motivo_cancelamento`, `lembretes`, `atualizado_em`), `ParticipanteInputSerializer`, `CriarAgendamentoSerializer` (`duracao_minutos` `5..480` padrão `45`, `sincronizar_google` padrão `True`), `ConfiguracaoScheduleSerializer` (gera `google_subscribe_url` com `urllib.parse.quote`), `AtualizarConfiguracaoScheduleSerializer`.

#### 2.10.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/schedule/`)
Rotas montadas sob `/api/v1/schedule/` via `DefaultRouter` (`backend/config/urls.py:44`, `backend/apps/schedule/urls.py:1-8`) registrando `/agendamentos/` e `/configuracao/` 🟢:
1. **Criação de Agendamento (`ScheduleService.criar_agendamento`)** (`backend/apps/schedule/services.py:406-557`, `@transaction.atomic`) 🟢:
   - Valida pertencimento `pedido.cliente_id == cliente.id` e `ciclo.pedido_id == pedido.id` (`L433-439`, lançando `ValidationError`), resolve `tarefa` por ID se inteiro (`L441-444`) e persiste `Agendamento` (`StatusAgendamento.AGENDADO`).
   - Cadastra `ParticipanteAgendamento` deduplicados por e-mail em minúsculo, vinculando `User` por ID ou `email__iexact`, e garante a inclusão automática do `organizador` como `TipoParticipante.ORGANIZADOR` (`L462-494`).
   - Gera os 3 `LembreteAgendamento` (`24h`, `30m`, `15m`): marca `PENDENTE` se `prevista > now` ou se `now < data_inicio` para `MARCO_15M`, e `IGNORADO` nos demais casos (`L496-517`).
   - Se vinculado a `pedido`, grava `TimelineEvent(AGENDAMENTO_CRIADO)` com IP/UA; sincroniza com `GoogleCalendarService.criar_evento` (`L520-547`) e chama `_notificar_e_auditar_criacao` (`L31-157`), consultando `NotificacaoConfigService` (`SCHEDULE_AGENDAMENTO_CRIADO`), criando `Notification` in-app, disparando e-mail aos participantes + configurados + CCs e gravando `ForensicAuditLog` nível `N2`.
2. **Atualização e Remarcação (`ScheduleService.atualizar_agendamento`)** (`services.py:560-666`, `@transaction.atomic`) 🟢:
   - Detecta mudança de `data_inicio` (`horario_alterado`, `L585-588`); recalcula `data_fim` se necessário (`L591-594`).
   - Quando `horario_alterado=True`: recalcula `LembreteAgendamento` com status em `[PENDENTE, IGNORADO]` (definindo `PENDENTE` se `data_prevista > now` ou `IGNORADO`), grava `TimelineEvent(AGENDAMENTO_REMARCADO)` se houver `pedido` e chama `_notificar_e_auditar_remarcacao` (`L160-286`, evento `SCHEDULE_AGENDAMENTO_REMARCADO` + `ForensicAuditLog` `N2`).
   - Quando `horario_alterado=False`: grava `ForensicAuditLog(SCHEDULE_AGENDAMENTO_ATUALIZADO)` nível `N2` (`L640-658`).
   - Se `sincronizar_google and agendamento.google_sincronizado`, propaga via `GoogleCalendarService().atualizar_evento(agendamento)` (`L660-664`).
3. **Cancelamento (`ScheduleService.cancelar_agendamento`)** (`services.py:669-718`, `@transaction.atomic`) 🟢:
   - Atualiza `status = CANCELADO` e `motivo_cancelamento`, cancela todos os lembretes `PENDENTE` (`StatusLembrete.CANCELADO`), grava `TimelineEvent(AGENDAMENTO_CANCELADO)`, chama `GoogleCalendarService().cancelar_evento(agendamento)` e dispara `_notificar_e_auditar_cancelamento` (`L289-403`, evento `SCHEDULE_AGENDAMENTO_CANCELADO` + `ForensicAuditLog` `N2` com `justificativa` se `len(motivo_texto) >= 10`).
4. **Processamento Idempotente de Lembretes (`ScheduleService.processar_lembretes_pendentes`)** (`services.py:721-845`, acionado pelo command `processar_lembretes_schedule.py:1-16`) 🟢:
   - Consulta `LembreteAgendamento` com `status=PENDENTE`, `data_prevista <= now` e `agendamento__status=AGENDADO`.
   - Para cada lembrete, abre `transaction.atomic()` com `select_for_update()` (`L741-748`); se `now >= agendamento.data_fim`, marca `IGNORADO` e segue (`L752-755`).
   - Mapeia o marco para `SCHEDULE_LEMBRETE_24H | 30M | 15M`, resolve destinatários via `NotificacaoConfigService`, envia `Notification` in-app (no marco `15m` aponta `url` direto ao `google_meet_link` se disponível) e e-mail via `NotificacaoService._enviar_email`, gravando `status=ENVIADO` e `disparado_em=now`.
5. **Integração Google Calendar & Meet (`GoogleCalendarService`)** (`backend/apps/schedule/google_service.py:11-420`) 🟢:
   - Autenticação via Service Account (`GOOGLE_SERVICE_ACCOUNT_JSON` ou `GOOGLE_SERVICE_ACCOUNT_FILE` com resolução de múltiplos caminhos relativos em `_resolver_caminho_service_account`, `L26-45`) com escopo `https://www.googleapis.com/auth/calendar`.
   - Opera em modo simulação (`mock_evt_<id>`) quando não há credenciais configuradas (`_tem_credenciais_configuradas`, `L176-182`).
   - `testar_conexao()` (`L63-140`): healthcheck na Calendar API v3 com timeout `8s`, retornando latência, `summary`, `timeZone`, `accessRole` ou status `mock_desenvolvimento`.
   - `criar_evento()` (`L185-292`): `POST .../events?conferenceDataVersion=1` solicitando sala `hangoutsMeet`; se receber HTTP 400 (`conference`) ou HTTP 403 (`attendees`/`delegation`/`forbiddenforserviceaccounts`) típico de contas não-Workspace, executa fallback removendo `conferenceData` e `attendees` e incorporando participantes e link manual na descrição/localização (`L247-279`).
   - `atualizar_evento()` (`L294-346`, `PATCH`), `cancelar_evento()` (`L348-374`, `DELETE`) e `limpar_eventos_shm()` (`L376-420`, varredura e exclusão por palavras-chave SHM).
6. **Endpoints REST (`views.py:23-248`)** 🟢:
   - `AgendamentoViewSet` (`L23-175`): `IsAuthenticated`, isolamento multi-tenant por `user.cliente` para não-empresa, filtros (`cliente`, `pedido`, `ciclo`, `status`, `tipo`, `data_inicio_apos`, `data_inicio_antes`), `partial_update` restrito a equipe empresa ou `agendamento.organizador`, e actions `POST /{id}/cancelar/` e `GET /proxima/`.
   - `ConfiguracaoScheduleViewSet` (`L178-248`): `GET/PATCH /configuracao/diagnostico/` (qualquer autenticado lê o status, porém `service_account_email` só é exposto e `PATCH` só é permitido para `EMPRESA_ADMIN`/`superuser`) e `POST /configuracao/testar-conexao/` restrito a `EMPRESA_ADMIN`/`superuser`.

#### 2.10.3 Achados Técnicos e Limitações Observadas (`schedule`) 🟢
1. **`partial_update` repassa datas sem desserialização/validação (`views.py:135-146`):** `request.data.get("data_inicio")` e `data_fim` são enviados como strings cruas ao `ScheduleService.atualizar_agendamento`, onde operações com `timedelta`, `>` (`prevista > now`) e `.strftime()` (`services.py:594,611,617`) falham em runtime se receberem string ISO em vez de `datetime`.
2. **Action `cancelar` sem checagem de organizador/empresa nem guarda de estado (`views.py:149-162`, `services.py:669-718`):** Qualquer usuário do mesmo `cliente` autenticado pode cancelar um agendamento (diferente de `partial_update`, que restringe ao organizador ou empresa), e não há bloqueio impedindo cancelar novamente um agendamento já `CANCELADO` ou `REALIZADO`.
3. **Métodos `update` (`PUT`) e `destroy` (`DELETE`) herdados de `ModelViewSet` sem bloqueio (`views.py:23-175`):** `PUT /{id}/` e `DELETE /{id}/` continuam ativos usando `AgendamentoListSerializer` e deleção direta em banco, contornando validação de organizador, atualização no Google Calendar e registro em `ForensicAuditLog`.
4. **`atualizar_evento` no Google Calendar sem fallback não-Workspace (`google_service.py:329-341`):** Diferente de `criar_evento`, `atualizar_evento` envia `attendees` no `PATCH` sem fallback para HTTP 403 (`forbiddenforserviceaccounts`/`delegation`), podendo falhar ao remarcar reuniões em contas Google padrão.
5. **Supressão hardcoded do autor/organizador no canal in-app (`services.py:73-74,206-207,327-328`):** Mesmo se `ConfiguracaoNotificacao.nao_enviar_autor` for `False`, o canal in-app sempre exclui `organizador.id` / `autor.id`, diferindo do canal de e-mail que respeita a flag.
6. **`StatusLembrete.FALHA` inatingível e ausência de isolamento de erro por lembrete (`services.py:740-844`):** `processar_lembretes_pendentes` não captura exceções por item para preencher `StatusLembrete.FALHA` / `erro_mensagem`, e o disparo depende inteiramente de agendador externo executando `manage.py processar_lembretes_schedule`.
7. **Dependência de `unittest.mock.MagicMock` em código de produção (`google_service.py:176-182`):** `_tem_credenciais_configuradas` importa `MagicMock` diretamente em runtime para detecção de mocks de teste.
8. **Validação incompleta de vínculo multi-tenant na criação (`services.py:433-444`):** `criar_agendamento` valida `pedido.cliente_id == cliente.id` e `ciclo.pedido_id == pedido.id`, mas não valida se um `ciclo` informado sem `pedido` ou uma `tarefa` informada pertencem ao `cliente`.
9. **Assimetria no recálculo de lembretes durante remarcação (`services.py:608-613` vs. `505-510`):** `atualizar_agendamento` ignora lembretes já `ENVIADO` e não replica a regra especial de manter `MARCO_15M` como `PENDENTE` quando a reunião remarcada ainda vai ocorrer (`now < data_inicio`).

#### 2.10.4 Metadados, Constantes e Configurações (`schedule`)
- Endpoint Google Calendar v3: `https://www.googleapis.com/calendar/v3/calendars` (`google_service.py:12`) 🟢.
- Variáveis de ambiente: `GOOGLE_CALENDAR_ID` (fallback `"suporte-SHM"`), `GOOGLE_SERVICE_ACCOUNT_JSON`, `GOOGLE_SERVICE_ACCOUNT_FILE` (`google_service.py:21-27,48`) 🟢.
- Duração padrão: `45` minutos (limites de API: `5` a `480` min, `serializers.py:126`) 🟢.
- Marcos de lembrete: `24h`, `30m`, `15m` (`models.py:157-160`); timeouts HTTP: `8s` (healthcheck/delete limpeza) e `10s` (CRUD eventos) (`google_service.py:87,229,329,362`) 🟢.
- Dependências de módulo: `accounts`, `clientes`, `pedidos`, `ciclos`, `tarefas`, `notificacoes` (`NotificacaoConfigService`, `NotificacaoService`, `Notification`, `TimelineEvent`), `contratos` (`ForensicAuditService`, `NivelRelevanciaAudit`), `core` (`TimeStampedModel`, `get_client_ip`, `get_client_user_agent`) 🟢.


---

### 2.11 Módulo `core` (`backend/apps/core/`)
**Propósito:** Infraestrutura transversal do SHM: modelo base `TimeStampedModel`, permissões RBAC DRF, exception handler global, utilitários forenses (IP, User-Agent, SHA-256), serialização canônica RFC 8785 + hash chaining (RN-10), validadores de anexos/CNPJ/imagens, engine de Storage Híbrido VPS + Google Drive (`RegistroSincronizacaoDrive`, OAuth2 5 TB + fallback Service Account, sincronização assíncrona via `on_commit` + threads daemon), Branding Corporativo Singleton (`ConfiguracaoBranding`) e 7 management commands operacionais 🟢 (`backend/apps/core/`).

#### 2.11.1 Modelos e Estruturas de Dados (1 modelo abstrato + 2 modelos concretos + 1 enum)
- **`TimeStampedModel(models.Model)`** (`backend/apps/core/models.py:5-10`, abstrato) 🟢: fornece `criado_em` (`auto_now_add=True`, `db_index=True`) e `atualizado_em` (`auto_now=True`) para a maioria dos modelos do sistema.
- **`StatusSincronizacaoDrive(models.TextChoices)`** (`models.py:13-18`) 🟢: `pendente`, `sincronizando`, `sincronizado`, `erro`, `excluido`.
- **`RegistroSincronizacaoDrive(TimeStampedModel)`** (`models.py:21-63`, tabela `shm_registro_sincronizacao_drive`, ordering `["-criado_em"]`, índices compostos `(origem_modelo, origem_id)` e `(status, tentativas)`) 🟢:
  - PK `UUIDField`, `cliente` (`FK clientes.Cliente`, `CASCADE`, opcional), `origem_modelo`, `origem_id`, `caminho_local`, `nome_arquivo`, `tamanho_bytes`, `hash_sha256` (indexado), `gdrive_file_id` (indexado), `gdrive_web_view_link`, `status` (indexado), `tentativas`, `ultimo_erro`, `sincronizado_em`.
- **`ConfiguracaoBranding(TimeStampedModel)`** (`models.py:66-265`, tabela `shm_configuracao_branding`, Singleton `id=1`, seed inicial na migration `0002`) 🟢:
  - Campos institucionais/fiscais (`razao_social`, `nome_fantasia`, `cnpj`, `logotipo`, `telefone_suporte`, `email_suporte`, `url_shm`, `slogan`, `endereco_completo`, `cor_primaria_hex` default `"#4F46E5"`), chancela jurídica (`representante_nome_completo`, `representante_cargo`, `representante_documento`, `representante_assinatura`, `mensagem_rodape_relatorio`) e `atualizado_por` (`FK User`, `SET_NULL`).
  - `clean()` (`L174-184`): valida `cnpj` (`validar_cnpj`) e arquivos `logotipo` e `representante_assinatura` (`validar_imagem_branding`).
  - `save()` (`L186-190`): força `self.id = 1` e invalida a chave de cache `"shm_configuracao_branding"`.
  - `delete()` (`L192-194`): sobrescrito como no-op para proteger o Singleton.
  - `get_instancia()` (`L196-227`): busca do cache (`timeout=3600`), consulta/cria registro `id=1` no banco, ou devolve instância padrão em memória se as tabelas ainda estiverem em migração.
  - `obter_logo_base64()` (`L229-246`) e `obter_assinatura_base64()` (`L248-265`): convertem imagens locais em Data URI Base64 (`image/svg+xml` ou `image/<ext>`) para embutir nos PDFs de extrato.
- **Serializers (DTOs)** (`backend/apps/core/serializers.py:7-128`) 🟢:
  - `BrandingPublicoSerializer` (`L7-30`): expõe apenas `nome_fantasia`, `slogan`, `logotipo_url`, `telefone_suporte`, `email_suporte`, `url_shm`, `cor_primaria_hex`.
  - `ConfiguracaoBrandingAdminSerializer` (`L33-128`): expõe dados completos, flags write-only `remover_logotipo` e `remover_assinatura` (que removem os arquivos físicos no `update()`), e valida `cnpj`, `logotipo` e `representante_assinatura`.

#### 2.11.2 Fluxos de Controle, Algoritmos e Endpoints (`/api/v1/`)
1. **Endpoints de Branding (`/api/v1/branding/` e `/api/v1/admin/branding/`)** (`backend/config/urls.py:45`, `backend/apps/core/urls.py:1-7`, `views.py:9-54`) 🟢:
   - `BrandingPublicoView` (`AllowAny`, `GET`): retorna `BrandingPublicoSerializer(ConfiguracaoBranding.get_instancia())`.
   - `BrandingAdminView` (`IsEmpresaAdmin`, parsers `MultiPartParser`, `FormParser`, `JSONParser`, `GET`/`PUT`/`PATCH`/`POST`): consulta ou atualiza o Singleton gravando `atualizado_por=request.user`.
2. **Canonical JSON (RFC 8785) & Hash Chaining (`backend/apps/core/canonical_json.py:1-80`)** 🟢:
   - Constantes `GENESIS_HASH = "0" * 64` e `EMPTY_PAYLOAD_HASH = sha256(b"")`.
   - `_normalize_canonical_value` (`L12-27`): ordena chaves de dicionários recursivamente, normaliza listas/tuplas, formata `Decimal` com 2 casas (`f"{val:.2f}"`), `datetime`/`date` em `.isoformat()` e `uuid.UUID` em `str(val)`.
   - `canonical_json_dumps` (`L30-46`): serializa com `ensure_ascii=False`, `sort_keys=True`, `separators=(",", ":")`.
   - `sha256_canonical_json` (`L54-61`): retorna `EMPTY_PAYLOAD_HASH` para `None`/`{}`/`""` ou SHA-256 dos bytes UTF-8 canônicos.
   - `calculate_current_hash` (`L64-80`): calcula `SHA-256("{prev}|{sequencia}|{timestamp_iso}|{user_str}|{tipo_evento}|{payload_hash}")` conforme RN-10.
3. **Storage Híbrido VPS + Google Drive (`backend/apps/core/storage/`)** 🟢:
   - `paths.py` (`L7-85`): `sanitizar_nome_arquivo` (remove diretórios e substitui caracteres fora de `[\w.\-_]`), `caminho_anexo_pedido` (`clientes/{cliente_id}/pedidos/{pedido_id}/{ano}/{nome}`), `caminho_anexo_comentario` (`clientes/{cliente_id}/ciclos/{ciclo_id}/{ano}/{nome}`), `calcular_hash_sha256` (leitura em chunks de 64 KB preservando cursor).
   - `google_drive_service.py` (`L11-556`, `GoogleDriveStorageService`): autentica prioritariamente via OAuth 2.0 User Credentials (`GOOGLE_DRIVE_REFRESH_TOKEN` + `GOOGLE_DRIVE_OAUTH_CLIENT_ID`/`GOOGLE_CLIENT_ID` e secret ou `config/google_oauth_client.json`), com fallback para Service Account (`GOOGLE_SERVICE_ACCOUNT_JSON` / `GOOGLE_SERVICE_ACCOUNT_FILE`); opera em modo simulação quando sem credenciais; implementa `testar_conexao()`, `obter_ou_criar_pasta_raiz()` (`SHM-Storage`), `obter_ou_criar_pasta_cliente()` (`{id} - {identificador}` + compartilhamento `reader`), `obter_ou_criar_subpasta()`, `compartilhar_pasta_com_cliente()`, `listar_permissoes()`, `revogar_permissao_por_email()`, `trocar_email_compartilhamento()` (rotação atômica revogando o anterior e concedendo ao novo), `upload_arquivo()` (multipart Drive v3, timeout `25s`) e `excluir_arquivo()`.
   - `sync.py` (`L14-162`): `agendar_sincronizacao_arquivo()` (`L93-139`) cria/atualiza `RegistroSincronizacaoDrive` (`PENDENTE`) e dispara thread daemon `_executar_sincronizacao_em_thread` via `transaction.on_commit` (com fallback direto fora de bloco atômico); o worker (`L14-90`) marca `SINCRONIZANDO`, incrementa `tentativas`, recalcula `hash_sha256` se vazio, resolve pasta do cliente e subpasta do módulo (`pedidos`, `ciclos`, `contratos` ou `geral`), executa upload e grava `SINCRONIZADO` ou `ERRO`. `agendar_expurgo_arquivo_drive()` (`L142-162`) dispara thread daemon para excluir no Drive e marcar `EXCLUIDO`.
4. **Permissões, Validações, Exceções e Utilitários** 🟢:
   - `permissions.py` (`L3-39`): `IsEmpresaAdmin` (`EMPRESA_ADMIN`, `is_superuser`, `is_staff`), `IsEmpresaUser` (`EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `is_staff`), `IsClienteGerente` (`CLIENTE_GERENTE` com `has_object_permission` verificando `cliente_id`) e `IsClienteUser` (`CLIENTE_GERENTE`, `CLIENTE_ANALISTA`).
   - `validators.py` (`L1-145`): `validar_arquivo_anexo` (`25 MB`, 23 extensões permitidas, 14 extensões proibidas), `validar_cnpj` (algoritmo oficial RFB de 14 dígitos + 2 dígitos verificadores + rejeição de dígitos repetidos), `validar_imagem_branding` (`5 MB`, `png/jpg/jpeg/webp/svg`, verificação binária via Pillow `Image.verify()` para rasters preservando cursor).
   - `exceptions.py` (`L9-28`): `custom_exception_handler` traduz `DjangoValidationError` não capturado pelo DRF em HTTP 400 e exceções genéricas em HTTP 500 padronizado com `logger.error`.
   - `utils.py` (`L1-81`): `get_client_ip` (`HTTP_X_FORWARDED_FOR` primeiro IP ou `REMOTE_ADDR`), `get_client_user_agent` e `calcular_hash_sha256` (suporta `bytes`, caminho `str`, `UploadedFile.chunks()` e file-like).
5. **Management Commands (`backend/apps/core/management/commands/`)** 🟢:
   - `audit_seal_daily` (`70 linhas`): executa `ForensicAuditService.selar_particao_diaria` para todas ou uma partição em `--data` / `--particao`.
   - `audit_verify_integrity` (`82 linhas`): verifica integridade matemática via `ForensicAuditService.verificar_integridade_particao`, levantando `CommandError` se houver quebra.
   - `autorizar_google_drive` (`226 linhas`): sobe `HTTPServer` local (`--porta` padrão `8080`) para capturar callback OAuth 2.0, troca o `code` por `refresh_token`, grava `GOOGLE_DRIVE_REFRESH_TOKEN` no `.env` e testa conexão/cota.
   - `gerenciar_storage_drive` (`174 linhas`): oferece `--diagnostico`, `--auditar-permissoes` e `--trocar-email-cliente` (`--cliente-id`, `--novo-email`).
   - `sincronizar_storage_drive` (`128 linhas`): inventaria `AnexoPedido` e `AnexoComentario` faltantes em `RegistroSincronizacaoDrive` e executa `_executar_sincronizacao_em_thread` de forma síncrona (`--cliente-id`, `--forcar`, `--apenas-erros`).
   - `run_mail_server` (`22 linhas`): inicia `tools/mail-server/dev_mail_server.py` (SMTP `1025` + Web UI `8025`).
   - `seed_demo_data` (`606 linhas`): popula usuários, 3 clientes demo, contratos, pedidos, ciclos, tarefas, saldo, comentários e notificações.

#### 2.11.3 Achados Técnicos e Limitações Observadas (`core`) 🟢
1. **Precedência de operadores em `IsEmpresaUser.has_permission` (`permissions.py:12-15`):** A expressão `request.user and request.user.is_authenticated and request.user.role in (...) or request.user.is_staff` não possui parênteses agrupando os papéis/staff; em Python, `and` tem precedência sobre `or`, permitindo que um objeto com `is_staff=True` e `is_authenticated=False` (ou `request.user` sem `role` quando `is_staff=True`) passe na verificação.
2. **Permissão permissiva por fallback em `IsClienteGerente.has_object_permission` (`permissions.py:27-31`):** Quando `obj` não possui atributo `pedido` nem `cliente_id`, o método retorna `True` em vez de negar acesso.
3. **Upload de `.svg` sem sanitização XSS e ausência de inspeção de magic bytes (`validators.py:13,34-62,107,134-144`):** Arquivos `.svg` são aceitos tanto em anexos quanto em `validar_imagem_branding` sem sanitização de scripts embutidos (e o Pillow só verifica rasters `png/jpg/jpeg/webp`); `validar_arquivo_anexo` valida apenas extensão e tamanho.
4. **Duplicação de utilitários entre `utils.py` e `storage/paths.py`, e entre `schedule` e `core`:** `calcular_hash_sha256` existe em `apps/core/utils.py:23-80` e em `apps/core/storage/paths.py:58-85` com assinaturas/comportamentos distintos (a versão de `paths.py` não suporta `str` nem `.chunks()`), e `_resolver_caminho_service_account` é duplicada entre `GoogleDriveStorageService` e `GoogleCalendarService`.
5. **Dependência de `unittest.mock.MagicMock` em produção (`google_drive_service.py:62-70`):** `_tem_credenciais_configuradas` importa `MagicMock` em runtime para detectar mocks de teste.
6. **Interpolação direta na query `q=` da Google Drive API (`google_drive_service.py:213,311`):** `self.root_folder_name` e `nome_subpasta` são interpolados sem escape de aspas simples na query string `q=`.
7. **Ausência de validação de formato em `ConfiguracaoBranding.cor_primaria_hex` (`models.py:152-156`, `serializers.py`):** O campo aceita qualquer string de até 7 caracteres sem validar padrão hexadecimal (`^#[0-9A-Fa-f]{6}$`), sendo propagado para CSS/PDF.
8. **Cache de instância ORM por 3600s em `ConfiguracaoBranding.get_instancia()` (`models.py:196-227`):** `save()` invalida a chave `"shm_configuracao_branding"`, porém updates em lote (`QuerySet.update()`) ou backends de cache em memória local (`LocMemCache`) entre múltiplos workers podem servir branding desatualizado.
9. **Resiliência limitada das threads daemon de sincronização/expurgo (`storage/sync.py:129-162`):** Erros transitórios ficam em `status=ERRO` sem retry automático (dependendo de `sincronizar_storage_drive`), threads daemon podem ser interrompidas no desligamento do processo, e `agendar_expurgo_arquivo_drive` dispara antes do `on_commit`.
10. **Dados/credenciais pessoais ou fixos em código (`google_drive_service.py:47`, `autorizar_google_drive.py:40,63,117`, `seed_demo_data.py:45,60`):** O e-mail `proj.eng.sw@gmail.com` está hardcoded como fallback/texto de UI, e `seed_demo_data` define senhas fixas (`admin123`, `tecnico123`).
11. **`ConfiguracaoBranding.delete()` silencioso (`models.py:192-194`):** Impede apenas exclusão via instância, não via `QuerySet.delete()`.
12. **`gdrive_shared_at` gravado mesmo se o compartilhamento falhar (`google_drive_service.py:286-290`):** `obter_ou_criar_pasta_cliente` não verifica o retorno de `compartilhar_pasta_com_cliente` antes de salvar `gdrive_shared_at`.

#### 2.11.4 Metadados, Constantes e Configurações (`core`)
- Limite de anexos gerais: **`25 MB`** (`25 * 1024 * 1024` bytes, `validators.py:5-6`); imagens de branding: **`5 MB`** (`5 * 1024 * 1024` bytes, `validators.py:106`) 🟢.
- Constantes criptográficas: `GENESIS_HASH` (`"0" * 64`) e `EMPTY_PAYLOAD_HASH` (`sha256(b"")`, `canonical_json.py:8-9`) 🟢.
- Cache de branding: chave `"shm_configuracao_branding"`, TTL `3600` segundos (`models.py:190,203,216`) 🟢.
- Variáveis de ambiente Google Drive: `GOOGLE_DRIVE_ROOT_FOLDER` (default `"SHM-Storage"`), `GOOGLE_DRIVE_ROOT_FOLDER_ID`, `GOOGLE_DRIVE_REFRESH_TOKEN`, `GOOGLE_DRIVE_USER_EMAIL`, `GOOGLE_DRIVE_OAUTH_CLIENT_ID`, `GOOGLE_DRIVE_OAUTH_CLIENT_SECRET`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_SERVICE_ACCOUNT_JSON`, `GOOGLE_SERVICE_ACCOUNT_FILE` (`google_drive_service.py:20-81`) 🟢.
- Dependências de módulo: `accounts` (`AUTH_USER_MODEL`), `clientes` (`Cliente`), `pedidos` (`AnexoPedido` em `sincronizar_storage_drive`), `comunicacao` (`AnexoComentario` em `sincronizar_storage_drive`), `contratos` (`ForensicAuditService`, `ForensicAuditLog` em `audit_*` e `seed_demo_data`) 🟢.


---

### 2.12 Módulo `frontend` (`frontend/src/`)

> Analisado em 2026-12-15 | Confiança: 🟢 CONFIRMADO (`frontend/package.json`, `frontend/vite.config.ts`, `frontend/nginx.conf`, `frontend/src/`)

#### 2.12.1 Arquitetura da SPA, Provedores, Roteamento e Cliente HTTP 🟢
- **Stack e Versão (`frontend/package.json:1-33`)** 🟢:
  - Aplicação `shm-frontend` versão `2.6.0` construída com **React `^19.0.0`**, **TypeScript `^5.7.3`**, **Vite `^6.1.0`**, **React Router DOM `^7.2.0`**, **TanStack Query `^5.66.0`**, **Axios `^1.7.9`**, **Tailwind CSS `^3.4.17`**, **Lucide React `^0.475.0`** e **`@breezystack/lamejs ^1.2.7`** (codificação MP3 no navegador).
- **Bootstrap e Árvore de Provedores (`frontend/src/main.tsx:1-26`, `App.tsx:47-103`)** 🟢:
  - `main.tsx` instancia `QueryClient` com `refetchOnWindowFocus: false`, `staleTime: 120_000ms` (2 minutos) e `retry: 1`, envolvendo `<App />` com `<ErrorBoundary>` (`ErrorBoundary.tsx:13-56`) e `<QueryClientProvider>`.
  - `App.tsx` organiza os contextos globais na ordem: `ThemeProvider` → `BrowserRouter` → `ToastProvider` → `AuthProvider` → `Routes`.
  - **`ThemeContext.tsx` (`L1-102`)** 🟢: persiste preferência em `localStorage["shm_theme"]`, adota fallback via `window.matchMedia('(prefers-color-scheme: dark)')`, sincroniza a classe `.dark` e `document.documentElement.style.colorScheme`, e aplica `useTransition` em `toggleTheme()`/`setTheme()`.
  - **`ToastContext.tsx` (`L1-113`)** 🟢: gerencia pilha flutuante de notificações (`success`, `error`, `info`) com `aria-live="polite"`, remoção automática em `3000ms` e barra regressiva CSS (`toastCountdown`).
  - **`AuthContext.tsx` (`L1-82`)** 🟢: hidrata o usuário autenticado no mount via `localStorage["shm_access_token"]` + `clientService.auth.me()`; expõe `login()`, `loginGoogle()`, `logout()` (limpa tokens e executa `window.location.href = '/login'`) e flags RBAC derivadas (`isEmpresa`, `isEmpresaGerente`, `isCliente`, `canApprove`).
- **Guards e Mapa de Rotas (`frontend/src/App.tsx:33-98`)** 🟢:
  - `ProtectedRoute` (`L33-38`): bloqueia acesso sem `user`, redirecionando para `/login`.
  - `PublicOnlyRoute` (`L40-45`): redireciona usuários já autenticados para `/dashboard`.
  - **Restrição admin por página** (`LogHashChainingPage.tsx:119-121`, `ConfiguracoesSistemaPage.tsx:88-90`, `ConfiguracoesNotificacoesPage.tsx:44-46`, `ConfiguracoesBrandingPage.tsx`): páginas exclusivas da gerência verificam `isGerenteEmpresa` (`isEmpresaGerente || user?.role === 'EMPRESA_ADMIN' || user?.is_superuser`) e retornam `<Navigate to="/dashboard" replace />` quando negadas.
  - **Rotas autenticadas gerais**: `/dashboard`, `/pedidos/novo` (redirect para `/dashboard?novo=true` via `NovoPedidoPage.tsx:8-10`), `/pedidos/:id`, `/contratos`, `/contratos/:id/extrato`, `/clientes`, `/schedule`, `/perfil`, `/documentacao/auditoria-forense` (alias `/documentacao/auditoria`), `/documentacao/storage` (alias `/documentacao/drive`).
  - **Rotas administrativas (`/admin/*`)**: `/admin/dashboard`, `/admin/contratos`, `/admin/clientes`, `/admin/schedule` (redirect → `/schedule`), `/admin/configuracoes/notificacoes`, `/admin/configuracoes/calendar` (alias `/admin/configuracoes/sistema`), `/admin/configuracoes/branding` (alias `/admin/branding`), `/admin/auditoria/hash-chaining` (alias `/admin/log-hash-chaining`), `/admin/pedidos/:id/analise`, `/admin/ciclos/:id/execucao`, `/admin/documentacao/storage` (alias `/admin/storage`).
  - **Rotas públicas (sem JWT)**: `/login`, `/aceite-contrato/:token` e `/publico/contrato/:token`, `/aceite-cliente/:token` e `/publico/cliente/:token`, `/confirmar-notificacao/:token` e `/publico/notificacao/:token`, `/publico/auditoria-forense` (`isPublicView={true}`), `/magic-link/:token` e `/publico/ciclo/:token`.
  - Fallback `*` redireciona para `/dashboard`.
- **Cliente HTTP e Renovação JWT Single-Flight (`frontend/src/api/client.ts:28-475`)** 🟢:
  - Instância Axios `api` (`L28-33`) com `baseURL: '/api/v1'` e `Content-Type: application/json`.
  - `normalizeArray<T>` (`L36-40`): normaliza respostas paginadas DRF (`{ count, results: [] }`) ou arrays puros em `T[]`.
  - **Request interceptor (`L42-51`)**: anexa `Authorization: Bearer <shm_access_token>` e remove `Content-Type` quando `config.data instanceof FormData` para o navegador definir o `boundary` multipart.
  - **Response interceptor (`L53-106`)**: em HTTP `401` (exceto chamadas a `/auth/token/` e já retentadas via `_retry`), utiliza a promise compartilhada `refreshTokenPromise` (*single-flight*) para chamar `POST /api/v1/auth/token/refresh/` apenas uma vez mesmo sob múltiplas requisições simultâneas, atualiza `shm_access_token` (e `shm_refresh_token` se rotacionado) e repete a requisição original; sem refresh token ou em falha, remove ambos os tokens do `localStorage`.
  - **`clientService` (`L108-475`)**: agrupa 14 namespaces tipados cobrindo a API REST (`auth`, `contratos`, `clientes` + `clientes.usuarios`, `pedidos`, `ciclos`, `tarefas`, `comunicacao`, `notificacoes`, `configuracoesNotificacoes`, `saldo`, `auditoria`, `schedule`, `branding`, `system`), incluindo downloads binários via `responseType: 'blob'` (`downloadDocumento` e `downloadExtratoPdf` com leitura dos headers `content-disposition` e `x-sha256-checksum`).

#### 2.12.2 Fluxos de Controle, Algoritmos Client-Side e Componentes Principais 🟢
1. **Autenticação Tradicional e Google OAuth2 Dual-Mode (`LoginPage.tsx:1-142`, `GoogleLoginButton.tsx:1-225`)**:
   - `LoginPage` redireciona para `/admin/dashboard` quando o usuário logado possui `EMPRESA_ADMIN`, `EMPRESA_TECNICO` ou `is_staff`, ou para `/dashboard` para usuários de cliente (`L22-23,39-40`).
   - `GoogleLoginButton` lê `import.meta.env.VITE_GOOGLE_CLIENT_ID` (`L20`), injeta o script oficial `https://accounts.google.com/gsi/client` (`L104-117`) e inicializa simultaneamente o fluxo de popup OAuth2 (`google.accounts.oauth2.initTokenClient`, escopo `openid email profile`, `prompt: 'select_account'`, enviando `access_token`) e o fluxo Google One-Tap (`google.accounts.id.initialize` + `prompt()`, enviando `credential` ID token), ambos consumidos pelo mesmo endpoint `POST /api/v1/auth/google/`.
2. **Layout Global, Branding Institucional e Polling de Notificações (`AppLayout.tsx`, `Header.tsx:1-715`, `SidebarContratos.tsx`)**:
   - `Header.tsx` busca `branding.getPublico()` (`L35-37`) para renderizar logotipo, `nome_fantasia`, `slogan` e `telefone_suporte` dinamicamente, além de `system.status()` (`L159-161`) para badge de release.
   - Mantém polling de `notificacoes.list` a cada `10000ms` (`L178`), calcula contador de não lidas e aciona `marcarLida` / `marcarTodasLidas`.
3. **Dashboard, Kanban 6 Colunas e Abertura de Pedido (`DashboardPage.tsx:1-112`, `KanbanBoard.tsx:1-229`, `NovoPedidoModal.tsx:1-625`, `NovoPedidoPage.tsx:1-10`)**:
   - `DashboardPage` sincroniza contrato selecionado via query string `?contrato=<id>`, detecta `?novo=true` ou `?novo_pedido=true` para abrir o `NovoPedidoModal` removendo a flag via `replace: true` (`L22-30`), e faz polling de `pedidos.kanban` a cada `5000ms` (`L53-57`).
   - `KanbanBoard` organiza 6 colunas fixas (`aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`), soma `horas_realizadas` e `horas_estimadas` de `ciclos_resumo`, e implementa **algoritmo de drag-to-scroll horizontal** (`L31-73`) que usa `hasMovedRef` com limiar `Math.abs(walk) > 4` para distinguir arraste de clique no card.
   - `NovoPedidoModal` trava o scroll do `body` enquanto aberto (`L183-191`), intercepta `Escape` e fechamento com confirmação de descarte se `hasDirtyFields` (`L193-233`), valida até `10` arquivos e `25 MB` por anexo contra `EXTENSOES_PERMITIDAS` (25 extensões) e `EXTENSOES_PROIBIDAS` (12 extensões) (`L21-33,259-280`), exibe prévia `<audio>` via `URL.createObjectURL` e integra o `GravadorAudio`.
4. **Gravador de Áudio e Codificador MP3 em Tempo Real (`GravadorAudio.tsx:1-409`, `utils/mp3Encoder.ts:1-108`)**:
   - `GravadorAudio` solicita captura via `navigator.mediaDevices.getUserMedia` com `echoCancellation`, `noiseSuppression` e `autoGainControl` (`L109-115`), conecta `AudioContext` + `AnalyserNode` (`fftSize=64`) com loop `requestAnimationFrame` para medidor de volume em tempo real (`L119-142`), seleciona codec `MediaRecorder` por ordem de suporte (`audio/webm;codecs=opus` → `audio/webm` → `audio/ogg;codecs=opus` → `audio/mp4`, chunks de `100ms`, `maxDuracaoSegundos = 600` [10 min]) e suporta pausa/retomada e limpeza de streams no unmount (`L66-97`).
   - `mp3Encoder.ts` decodifica o áudio capturado via `AudioContext.decodeAudioData` (`L68-78`), converte amostras `Float32Array` para `Int16Array` (`convertFloat32ToInt16`, `L6-14`), codifica frames de `1152` amostras em `128 kbps` (mono ou estéreo) usando `Mp3Encoder` (`@breezystack/lamejs`, `L19-61`), nomeia como `{prefixo}_YYYY-MM-DD_HH-mm-ss.mp3` e aplica fallback para o blob original com MIME `audio/mp3` caso a decodificação falhe (`L90-107`).
5. **Ciclos, Threads de Comentários e Avaliação (`CicloCarousel.tsx:1-1772`, `AnalisePedidoPage.tsx`, `ExecucaoCicloPage.tsx`, `DetalhePedidoPage.tsx`, `MagicLinkPage.tsx`)**:
   - `CicloCarousel` (maior componente da SPA, 1772 linhas) faz polling de `comunicacao.list` a cada `4000ms` (`L906`), gerencia comentários em árvore com anexos (`MAX_ARQUIVOS_COMENTARIO = 3`, `25 MB`), edição/exclusão, remoção de anexo e reações (`reagir`), além de acionar toda a máquina de estados do ciclo (`apresentarOrcamento`, `aprovar`, `rejeitar`, `aceitar` com campo de `justificativa_excedente` em `L1548-1562`, `recusar`, `avaliar` 1–5 estrelas via `StarRating`/`AvaliacaoModal` e `reenviarMagicLink`).
   - `DetalhePedidoPage` (`L165-193`) realiza polling duplo (`pedidos.get` a cada `5000ms` e `pedidos.statusStorage` a cada `10000ms`) e aciona sincronização manual `pedidos.sincronizarStorage`.
   - `AnalisePedidoPage` (784 linhas) decompõe pedidos em ciclos, referencia/desvincula anexos (`referenciarAnexo`/`desvincularAnexo`) e apresenta orçamentos; `ExecucaoCicloPage` (350 linhas) gerencia tarefas e solicita aceite; `MagicLinkPage` (383 linhas) executa aprovação, aceite com justificativa de excedente e avaliação sem necessidade de login JWT.
6. **Clientes, Contratos, Saldo e Extrato Oficial (`ClientesPage.tsx`, `NovoClienteModal.tsx`, `ContratosPage.tsx`, `NovoContratoModal.tsx`, `ExtratoContratoPage.tsx`, modais auxiliares e páginas públicas de aceite)**:
   - `NovoClienteModal` (1365 linhas) gerencia cadastro PF/PJ e consulta diretamente a API externa **ViaCEP** (`https://viacep.com.br/ws/${limpo}/json/` em `L200`) para autopreenchimento de endereço por CEP.
   - `ExtratoContratoPage` (923 linhas) faz polling do extrato a cada `6000ms` (`L62`), baixa PDF oficial via `downloadExtratoPdf` exibindo os 16 primeiros caracteres de `X-SHA256-Checksum` (`L96-123`), abre modais de documentos (`DocumentosContratoModal`), envio de extrato (`EnviarExtratoModal`), gestão de e-mails (`GerenteClienteEmailsModal`), migração de saldo (`MigracaoSaldoModal`) e exibe `TimelineAuditoriaContrato`.
7. **Auditoria Forense, Hash Chaining e Script Pericial (`LogHashChainingPage.tsx`, `TimelineAuditoriaContrato.tsx`, `DocumentacaoAuditoriaPage.tsx`, `DocumentacaoStoragePage.tsx`, `utils/verificador_script.ts`)**:
   - `LogHashChainingPage` (587 linhas, restrita a `isGerenteEmpresa`) exibe indicadores de `auditoria.painelIntegridade`, filtra `auditoria.listarSelosDiarios` por tipo (`todas`, `contratos`, `clientes`, `global`) e busca textual (partição/digest/data), dispara `auditoria.executarAuditoriaDiaria` e copia digests para a área de transferência.
   - `DocumentacaoAuditoriaPage` e `DocumentacaoStoragePage` sincronizam destaque de TOC lateral com scroll da janela e a primeira oferece download do script Python autocontido via `downloadScriptVerificador()` (`verificador_script.ts:193-203`).
8. **Schedule / Google Calendar, Branding e Notificações (`SchedulePage.tsx`, `ModalAgendamento.tsx`, `ConfiguracoesSistemaPage.tsx`, `ConfiguracoesBrandingPage.tsx`, `ConfiguracoesNotificacoesPage.tsx`, `PerfilPage.tsx`)**:
   - `SchedulePage` (1281 linhas) mantém polling a cada `30000ms` (`L120`), alterna entre visão de calendário mensal e listas separadas de reuniões Próximas vs Histórico (`L259-310`).
   - `ModalAgendamento` (1589 linhas) define 5 `PRESETS_REUNIAO` (`alinhamento`, `orcamento`, `homologacao`, `suporte_emergencial`, `avulso`, `L70-140`) que geram título e pauta dinâmica preservando edições manuais do usuário, com duração padrão de `45` minutos (`L174`).
   - `ConfiguracoesSistemaPage` (352 linhas) exibe diagnóstico da Service Account, atualiza `calendar_id` e testa conexão em tempo real (`testarConexaoGoogle`) com abertura de `ManualGoogleCalendarModal`.
   - `ConfiguracoesBrandingPage` (705 linhas) aplica máscaras `formatCNPJ` e `formatPhone` (`L25-41`), envia alterações multipart com flags `remover_logotipo` / `remover_assinatura` (`L117-147`) e invalida `['branding-publico']`.
   - `ConfiguracoesNotificacoesPage` (578 linhas) permite editar matriz de destinatários/canais por evento, resetar padrões e disparar teste.
9. **Helpers de Domínio e Testes (`types/index.ts`, `__tests__/`)**:
   - `getUserRoleBadgeInfo` (`types/index.ts:28-76`): normaliza qualquer objeto `User` ou string para `{ org: 'Empresa' | 'Cliente', roleType: 'Gerente' | 'Analista', fullLabel }`.
   - `frontend/src/__tests__/` contém apenas 2 arquivos de asserções diretas (`NovoPedidoModal.test.ts` e `verificador_script.test.ts`), sem framework de execução de testes (Vitest/Jest) declarado em `frontend/package.json`.

#### 2.12.3 Achados Técnicos e Divergências Observadas (`frontend`) 🟢
1. **Divergência algorítmica no script pericial offline (`frontend/src/utils/verificador_script.ts:61-68,88-120` vs `backend/apps/core/canonical_json.py:64-80`):** O script Python embutido em `SCRIPT_PYTHON_VERIFICADOR` espera campos `sequence_number`, `partition` e `payload`, calculando `SHA-256(previous_hash + canonicalize_rfc8785(payload))`, enquanto a implementação oficial do backend (`calculate_current_hash`) utiliza os campos `sequencia`, `particao` e calcula `SHA-256("{prev}|{sequencia}|{timestamp_iso}|{user_str}|{tipo_evento}|{payload_hash}")`. Um arquivo JSON exportado diretamente do modelo `ForensicAuditLog` falharia na verificação offline com esse script.
2. **Conflito de roteamento `/admin/` em `frontend/nginx.conf:44-51`:** O bloco `location /admin/ { proxy_pass http://backend:8001; }` encaminha todas as URLs iniciadas por `/admin/` para o backend Django. Como o SPA define 13 rotas `/admin/*` em `App.tsx:64-76,92-93` (como `/admin/dashboard`, `/admin/configuracoes/branding` e `/admin/auditoria/hash-chaining`), recarregar a página (F5) ou acessar diretamente essas rotas em um container servido por `frontend/nginx.conf` resulta em resposta do backend (Django Admin/404) em vez do fallback SPA `/index.html`.
3. **Integração externa client-side não documentada no backend (`NovoClienteModal.tsx:200`):** O modal de clientes realiza requisição `fetch` direta do navegador para `https://viacep.com.br/ws/${limpo}/json/`.
4. **Divergência nas listas de extensões permitidas/proibidas (`NovoPedidoModal.tsx:24-33` & `CicloCarousel.tsx:39-48` vs `backend/apps/core/validators.py:9-23`):** O frontend lista 25 extensões permitidas (inclui `tar` e `gz`) e 12 proibidas, enquanto o validador backend aceita 23 extensões (`tar`/`gz` ausentes da whitelist) e bloqueia 14 (inclui `pif` e `ps1`). Além disso, as listas estão duplicadas entre `NovoPedidoModal.tsx` e `CicloCarousel.tsx`.
5. **Ausência de test runner no `package.json` (`frontend/package.json:6-10`):** O script `build` executa `tsc && vite build`, porém não há script `test` nem dependência de Vitest/Jest; os arquivos em `src/__tests__/` executam asserções top-level ao serem importados.

#### 2.12.4 Metadados, Configurações e Polling (`frontend`) 🟢
- **Variável de ambiente**: `VITE_GOOGLE_CLIENT_ID` (`frontend/.env.example:7`, `GoogleLoginButton.tsx:20`).
- **Chaves `localStorage`**: `shm_access_token`, `shm_refresh_token` (`AuthContext.tsx`, `client.ts`), `shm_theme` (`ThemeContext.tsx:14`).
- **Proxy Vite dev (`vite.config.ts:16-25`)**: `/api` e `/media` → `http://127.0.0.1:8001` (porta dev `5173`).
- **Intervalos de polling (`refetchInterval`)**:
  - `CicloCarousel.tsx:906` (`comentarios`): `4000ms`
  - `DashboardPage.tsx:56` (`kanban`), `AdminDashboardPage.tsx:300,314` (`contratos`, `admin_pedidos`), `DetalhePedidoPage.tsx:169` (`pedido`): `5000ms`
  - `ExtratoContratoPage.tsx:62` (`extrato`): `6000ms`
  - `Header.tsx:178` (`notificacoes`), `DetalhePedidoPage.tsx:176` (`storage_status`): `10000ms`
  - `SchedulePage.tsx:120` (`schedule_agendamentos`): `30000ms`
- **Dependências de módulos**: consome todas as APIs de `accounts`, `clientes`, `contratos`, `pedidos`, `ciclos`, `tarefas`, `saldo`, `comunicacao`, `notificacoes`, `schedule` e `core`.
