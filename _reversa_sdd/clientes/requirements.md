# Módulo `clientes` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `clientes` gerencia o cadastro corporativo multi-tenant de empresas e titulares tomadores de suporte (**Pessoa Jurídica** e **Pessoa Física**) no **SHM — Support Hours Manager** (`backend/apps/clientes/`). 🟢  
Ele cobre validação matemática de CPF/CNPJ, onboarding sem atrito via Magic Link público de 7 dias com validação automática de e-mail, exclusão auditada com trava de integridade referencial e hash chaining forense nível N1, integração e rotação de permissões no Google Drive corporativo, autoatendimento de perfil/logo do cliente e gestão de colaboradores vinculados com convites passwordless de 48 horas. 🟢

## Responsabilidades
- Persistir e validar dados cadastrais de clientes PJ e PF, endereço, identidade visual (`logo`, `cor_primaria_hex`), listas de notificação (`emails_notificacao_padrao`) e ciclo de vida (`StatusCliente`) (`backend/apps/clientes/models.py:13-146`). 🟢
- Conduzir o onboarding cadastral via `ClienteAceiteLink` (validade de 7 dias) e formalização pública com captura de metadados forenses (`aprovado_em`, `aprovado_por_nome/email`, `aprovado_ip`, `aprovado_user_agent`) e ativação automática (`backend/apps/clientes/services.py:23-120`, `backend/apps/clientes/views.py:399-451`). 🟢
- Garantir exclusão definitiva segura e auditada com bloqueio para clientes com contratos/pedidos, justificativa mínima de 10 caracteres, gravação em `ClienteAuditLog` e encadeamento criptográfico `ForensicAuditService` nível `N1` (`backend/apps/clientes/services.py:124-233`). 🟢
- Prover endpoints de autoatendimento para atualização de perfil/branding do cliente (`atualizar_perfil`), sincronização e rotação auditada de pasta no Google Drive (`sincronizar_drive`, `trocar_email_drive`) e métricas agregadas de contratos, usuários e saldo (`backend/apps/clientes/views.py:54-141, 241-273`, `backend/apps/clientes/serializers.py:107-128`). 🟢
- Gerenciar colaboradores vinculados ao cliente (`/usuarios/`), com provisionamento de login único, token passwordless de 48h, envio de convite HTML/texto, reenvio de convite, edição de papel, alternância de status e bloqueios anti-privilege escalation e anti-lockout (`backend/apps/clientes/services.py:257-329`, `backend/apps/clientes/views.py:278-396`). 🟢

## Regras de Negócio
- **RN-CLI-01 — Dualidade Pessoa Jurídica (PJ) / Pessoa Física (PF), validação e unicidade de CPF/CNPJ:** Clientes `PJ` exigem `razao_social` e `cnpj` válido (14 dígitos numéricos, não todos iguais, dois dígitos verificadores em módulo 11); clientes `PF` exigem `nome_completo` e `cpf` válido (11 dígitos numéricos, não todos iguais, dois dígitos verificadores em módulo 11) (`backend/apps/clientes/models.py:9-57, 132-146`, `backend/apps/clientes/serializers.py:142-164`). 🟢 **Spec alvo (unicidade):** Os campos `cnpj` (PJ) e `cpf` (PF) **devem possuir restrição de unicidade** (`unique=True` / validação de domínio) para impedir múltiplos cadastros com o mesmo documento *(validado pelo usuário em `_reversa_sdd/questions.md#pergunta-4`, 2026-12-16)*. 🟢
- **RN-CLI-02 — Onboarding em estado pendente com Magic Link de 7 dias:** Todo novo cliente nasce com `status = "pendente_aprovacao"` e `email_verificado = False` por padrão; ao ser criado via API, gera automaticamente um `ClienteAceiteLink` com expiração de 7 dias e dispara e-mail `CLIENTE_APROVACAO_CADASTRO` para `email_contato` (`backend/apps/clientes/models.py:92, 97, 149-162`, `backend/apps/clientes/views.py:169-185`, `backend/apps/clientes/email_service.py:237-270`). 🟢
- **RN-CLI-03 — Formalização pública de aceite cadastral (uso único):** O acesso às rotas públicas `/aprovacao/<uuid:token>/` e `/aceite/<uuid:token>/` valida o token sem exigir autenticação; no `POST`, marca o link como `usado = True` (com timestamp, IP e User-Agent), ativa `status = "ativo"`, define `email_verificado = True`, preenche dados de aprovação e notifica os destinatários configurados em `CLIENTE_CADASTRO_CONFIRMADO` (`backend/apps/clientes/services.py:23-120`, `backend/apps/clientes/views.py:399-451`, `backend/apps/clientes/urls.py:9-10`). 🟢
- **RN-CLI-04 — Reenvio de aprovação cadastral e sigilo de `aceite_token`:** `reenviar_aprovacao` (restrito a `IsEmpresaAdmin`) reaproveita o `ClienteAceiteLink` ativo mais recente (`usado=False` e `data_expiracao > now()`) ou cria um novo de 7 dias; se o disparo SMTP retornar `False`, responde com HTTP 400 (`backend/apps/clientes/services.py:236-253`, `backend/apps/clientes/views.py:212-230`). 🟢 **Spec alvo (sigilo):** O `aceite_token` em `ClienteSerializer` e o campo `token` em `POST /reenviar_aprovacao/` devem ser ocultados quando `settings.DEBUG = False` e nunca expostos a perfis não administrativos (`CLIENTE_ANALISTA`) *(validado em `_reversa_sdd/questions.md#pergunta-3`, 2026-12-16)*. 🟢
- **RN-CLI-05 — Trava de integridade e justificativa mínima na exclusão:** Apenas `IsEmpresaAdmin` pode excluir cliente (`DELETE /{id}/` ou `DELETE/POST /{id}/excluir/`); a exclusão é bloqueada se `cliente.contratos.count() > 0` ou `cliente.pedidos.count() > 0`, e exige `justificativa` com no mínimo 10 caracteres após `.strip()` (`backend/apps/clientes/services.py:124-158`, `backend/apps/clientes/views.py:41-52, 143-167`). 🟢
- **RN-CLI-06 — Auditoria dupla indelével e supressão ao autor na exclusão:** Toda exclusão aprovada grava `ClienteAuditLog(tipo_evento="EXCLUSAO")` (sem FK para `Cliente`, preservando `cliente_id`, nome e documento), registra evento criptográfico `CLIENTE_EXCLUSAO` nível `N1` via `ForensicAuditService` na partição `cliente:{id}` em modo *fail-closed* (falha forense aborta toda a transação), e envia `Notification` in-app aos `EMPRESA_ADMIN` ativos excluindo o autor (`backend/apps/clientes/services.py:160-233`). 🟢
- **RN-CLI-07 — Isolamento multi-tenant nas listagens e detalhes:** Em `ClienteViewSet.get_queryset()`, usuários internos (`user.is_empresa`) enxergam todos os clientes; usuários externos vinculados (`user.cliente_id`) enxergam apenas o próprio `Cliente`; usuários sem vínculo recebem queryset vazio (`backend/apps/clientes/views.py:204-210`). 🟢
- **RN-CLI-08 — Autoatendimento de perfil e limite de logo de 5 MB:** No legado, `atualizar_perfil` autorizava `is_empresa` (incluindo `EMPRESA_TECNICO`) ou `CLIENTE_GERENTE` do próprio cliente (`backend/apps/clientes/views.py:233-273`). **Spec alvo (RBAC):** Ações administrativas sobre perfil do cliente, colaboradores e Drive devem ser restritas a `EMPRESA_ADMIN` (retirando de `EMPRESA_TECNICO`), mantendo `CLIENTE_GERENTE` do próprio cliente quando aplicável no autoatendimento *(validado em `_reversa_sdd/questions.md#pergunta-5`, 2026-12-16)*. 🟢
- **RN-CLI-09 — Provisionamento de colaboradores e convite de 48h:** Ao cadastrar colaborador em `/usuarios/`, o e-mail é validado de forma case-insensitive (`email__iexact` único na base `User`), o `username` é gerado a partir do prefixo do e-mail com sufixo numérico se já existir, é criada senha aleatória `secrets.token_urlsafe(12)` e emitido `PasswordlessLoginToken` com validade de 48 horas, seguido de e-mail `CLIENTE_CONVITE_USUARIO` (`backend/apps/clientes/serializers.py:41-45`, `backend/apps/clientes/services.py:257-309`). 🟢
- **RN-CLI-10 — Anti-privilege escalation na gestão de colaboradores:** Usuários de cliente (`CLIENTE_GERENTE`) só podem criar ou editar colaboradores com papéis `CLIENTE_GERENTE` ou `CLIENTE_ANALISTA`; tentativas de atribuir papéis internos da empresa resultam em erro 400 (via `ChoiceField`/`validate_role`) ou 403 (`PermissionDenied`) (`backend/apps/clientes/serializers.py:35-38, 53-56`, `backend/apps/clientes/views.py:302-304, 340-342`). 🟢
- **RN-CLI-11 — Anti-lockout e desativação lógica (soft-delete) de colaboradores:** `DELETE /usuarios/{user_id}/` não remove o registro do usuário, apenas define `is_active = False`; nenhum operador pode desativar ou alternar o status da própria conta (`target_user.id == request.user.id`) via `DELETE`, `PATCH` (`is_active=False`) ou `alternar_status` (`backend/apps/clientes/views.py:329-334, 344-346, 385-390`). 🟢
- **RN-CLI-12 — Governança de pasta e rotação de e-mail no Google Drive:** `sincronizar_drive` provisiona/compartilha a pasta corporativa do cliente; `trocar_email_drive` exige `_check_cliente_gerente_access`, rotaciona a permissão no Drive, grava `ClienteAuditLog(tipo_evento="ALTERACAO")` e cria `Notification` para todos os `EMPRESA_ADMIN` ativos; alteração de `email_google_drive` via `PATCH`/`PUT` (`perform_update`) também sincroniza o Drive de forma resiliente sem gravar `ClienteAuditLog` (`backend/apps/clientes/views.py:54-141, 187-202`). 🟢
- **RN-CLI-13 — Respeito à governança declarativa de notificações:** Os envios de `CLIENTE_CONVITE_USUARIO` e `CLIENTE_APROVACAO_CADASTRO` consultam `NotificacaoConfigService.obter_configuracao(...)` e suprimem o disparo SMTP quando `ativo_email` está desabilitado, retornando `True` (`backend/apps/clientes/email_service.py:104-108, 238-242`). 🟢
- **RN-CLI-14 — Autorização estrita em `sincronizar_drive` (`IsEmpresaAdmin`):** No legado (`backend/apps/clientes/views.py:40-43, 54-66`), `sincronizar_drive` permitia qualquer `IsAuthenticated` (inclusive `CLIENTE_ANALISTA`). **Spec alvo:** `POST /api/v1/clientes/{id}/sincronizar_drive/` **deve exigir `IsEmpresaAdmin`** *(validado pelo usuário em `_reversa_sdd/questions.md#pergunta-3`, 2026-12-16)*. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | CRUD administrativo de clientes PF/PJ (`GET/POST /api/v1/clientes/`, `GET/PUT/PATCH/DELETE /api/v1/clientes/{id}/`) com isolamento multi-tenant na leitura. 🟢 | Must | `IsEmpresaAdmin` cria/atualiza/exclui; `is_empresa` lista todos; usuário cliente vê apenas seu próprio registro; documento inválido retorna HTTP 400. |
| RF-02 | Validação matemática de CPF (PF) e CNPJ (PJ) e obrigatoriedade condicional de `razao_social`/`nome_completo`. 🟢 | Must | Sequências repetidas (ex.: `11111111111111`) e dígitos verificadores inválidos são rejeitados com HTTP 400 em `ClienteSerializer.validate`. |
| RF-03 | Emissão automática de `ClienteAceiteLink` (7 dias) no cadastro e reenvio administrativo via `POST /api/v1/clientes/{id}/reenviar_aprovacao/`. 🟢 | Must | Cadastro cria link com expiração +7d e dispara `CLIENTE_APROVACAO_CADASTRO`; reenvio reutiliza link válido ou gera novo e falha com HTTP 400 se SMTP falhar. |
| RF-04 | Consulta e formalização pública do aceite cadastral (`GET/POST /api/v1/clientes/aprovacao/<uuid:token>/` e `/aceite/<uuid:token>/`). 🟢 | Must | `GET` retorna dados sem exigir login; `POST` ativa cliente (`ativo`), valida e-mail, grava IP/UA, retorna 409 no reuso, 410 se expirado e 404 se inexistente. |
| RF-05 | Exclusão definitiva auditada (`DELETE /api/v1/clientes/{id}/` e `DELETE/POST /api/v1/clientes/{id}/excluir/`) com travas de integridade e auditoria forense N1. 🟢 | Must | Bloqueia com HTTP 400 se houver contratos, pedidos ou `justificativa < 10` chars; grava `ClienteAuditLog` + `ForensicAuditService` N1 e notifica admins. |
| RF-06 | Exposição de métricas agregadas e estado do último aceite em `ClienteSerializer` (`total_contratos`, `contratos_ativos`, `total_usuarios`, `saldo_total_horas`, `aceite_*`). 🟢 | Should | Campos calculados via cache de prefetch quando disponível ou queries/agregação direta em fallback. |
| RF-07 | Autoatendimento de perfil do cliente (`POST/PATCH /api/v1/clientes/{id}/atualizar_perfil/`) incluindo upload de `logo` até 5 MB. 🟢 | Should | `is_empresa` e `CLIENTE_GERENTE` do próprio cliente atualizam dados e logo <= 5 MB; logo > 5 MB retorna HTTP 400; outros papéis recebem HTTP 403. |
| RF-08 | Provisionamento e compartilhamento de pasta corporativa no Google Drive (`POST /api/v1/clientes/{id}/sincronizar_drive/`). 🟢 | Should | Aciona `GoogleDriveStorageService.obter_ou_criar_pasta_cliente` e retorna `gdrive_folder_id`, `gdrive_folder_url` e `email_compartilhado`. |
| RF-09 | Rotação auditada de e-mail de compartilhamento no Google Drive (`POST /api/v1/clientes/{id}/trocar_email_drive/` e sync em `perform_update`). 🟢 | Should | Valida `@`, delega para `trocar_email_compartilhamento`, grava `ClienteAuditLog(ALTERACAO)` e notifica admins ativos (ou HTTP 400 em falha do Drive). |
| RF-10 | Listagem e criação de colaboradores do cliente (`GET/POST /api/v1/clientes/{id}/usuarios/`) com geração de `PasswordlessLoginToken` de 48h e envio de convite. 🟢 | Must | `GET` liberado a `is_empresa` ou usuário do mesmo cliente; `POST` restrito a `is_empresa`/`CLIENTE_GERENTE` do cliente, cria `User` + token 48h e retorna HTTP 201. |
| RF-11 | Edição e desativação lógica de colaboradores (`PATCH/DELETE /api/v1/clientes/{id}/usuarios/{user_id}/`) com proteção anti-privilege escalation e anti-lockout. 🟢 | Must | `PATCH` bloqueia papéis internos quando operador é cliente e bloqueia autodesativação; `DELETE` marca `is_active=False` exceto no próprio usuário. |
| RF-12 | Reenvio de convite 48h (`POST .../reenviar_convite/`) e alternância de status (`POST .../alternar_status/`) de colaboradores. 🟢 | Should | Reenvio cria novo `PasswordlessLoginToken` de 48h; `alternar_status` inverte `is_active` e bloqueia autoalteração com HTTP 400. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Integridade / Atomicidade | Formalização de aceite, exclusão de cliente e criação de colaborador com token/convite executam dentro de `@transaction.atomic`. | `backend/apps/clientes/services.py:22, 123, 256` | 🟢 |
| Segurança / Auditoria | Exclusão de cliente opera em modo *fail-closed* para auditoria forense criptográfica N1: qualquer exceção em `ForensicAuditService` aborta e faz rollback da exclusão. | `backend/apps/clientes/services.py:184-210` | 🟢 |
| Segurança | Endpoint público `AceiteClienteView` desabilita classes de autenticação (`authentication_classes = []`) para evitar falha por JWT expirado no cliente. | `backend/apps/clientes/views.py:404-405` | 🟢 |
| Segurança | Endpoints de convite de colaboradores (`usuarios`, `reenviar_convite`) ocultam o UUID do token na resposta HTTP quando `settings.DEBUG = False`. | `backend/apps/clientes/views.py:316, 372` | 🟢 |
| Segurança | Registro forense de IP real (`get_client_ip`) e `User-Agent` (`get_client_user_agent`) tanto no aceite público quanto na exclusão e troca de e-mail do Drive. | `backend/apps/clientes/views.py:91-92, 152-153, 432-433` | 🟢 |
| Performance | `ClienteViewSet` aplica `prefetch_related("contratos", "usuarios", "aceite_links")` e `ClienteSerializer` reutiliza `_prefetched_objects_cache` e `_cached_ultimo_aceite_link` para mitigar N+1. | `backend/apps/clientes/views.py:36, 207, 209`, `backend/apps/clientes/serializers.py:98-128` | 🟢 |
| Capacidade / Upload | Upload de logo corporativa em `atualizar_perfil` impõe limite máximo explícito de 5 MB (`5 * 1024 * 1024` bytes). | `backend/apps/clientes/views.py:264-265` | 🟢 |
| Disponibilidade / Resiliência | Falhas no disparo de notificações pós-aceite, na auditoria/notificação de `trocar_email_drive` e no sync de Drive em `perform_update` são registradas em log/ignoradas sem derrubar o fluxo principal. | `backend/apps/clientes/services.py:117-118`, `backend/apps/clientes/views.py:111-112, 134-135, 199-200` | 🟡 |

> Inferido a partir do código. Validar com equipe de operações e segurança.

## Critérios de Aceitação

```gherkin
# Fluxo 1: Cadastro de Cliente e Validação de Documento
Dado que um administrador autenticado (EMPRESA_ADMIN) envia dados de cliente PJ com CNPJ válido "11222333000181"
Quando envia POST /api/v1/clientes/
Então a API cria o cliente com status "pendente_aprovacao", cria um ClienteAceiteLink válido por 7 dias, envia o e-mail de aprovação e retorna HTTP 201

Dado que um administrador autenticado envia CNPJ inválido "11111111111111" ou CPF inválido
Quando envia POST /api/v1/clientes/
Então a API rejeita a criação com HTTP 400 detalhando o erro no campo "cnpj" ou "cpf"

# Fluxo 2: Aprovação Cadastral Pública via Magic Link (7 dias)
Dado um ClienteAceiteLink válido, não usado e dentro do prazo de 7 dias
Quando um gestor não autenticado envia POST /api/v1/clientes/aprovacao/{token}/
Então o link é marcado como usado com IP/User-Agent, o cliente passa a status "ativo" com email_verificado=true e retorna HTTP 200

Dado um ClienteAceiteLink já utilizado anteriormente
Quando ocorre novo POST /api/v1/clientes/aprovacao/{token}/
Então a API retorna HTTP 409 Conflict preservando os dados da primeira aprovação

Dado um ClienteAceiteLink com data_expiracao no passado
Quando ocorre POST /api/v1/clientes/aprovacao/{token}/
Então a API retorna HTTP 410 Gone informando que o prazo de 7 dias expirou

# Fluxo 3: Exclusão Auditada com Travas e Forense N1
Dado um cliente sem contratos e sem pedidos vinculados
Quando EMPRESA_ADMIN envia DELETE /api/v1/clientes/{id}/ com justificativa de pelo menos 10 caracteres
Então o sistema grava ClienteAuditLog (EXCLUSAO), registra evento forense N1 na partição "cliente:{id}", notifica demais EMPRESA_ADMIN, remove o cliente e retorna HTTP 200

Dado um cliente que possui ao menos 1 contrato ou 1 pedido vinculado (ou justificativa < 10 caracteres)
Quando EMPRESA_ADMIN envia DELETE /api/v1/clientes/{id}/
Então a API bloqueia a exclusão com HTTP 400 e mantém o registro do cliente intacto

Dado um usuário autenticado que não é EMPRESA_ADMIN
Quando tenta excluir um cliente via DELETE /api/v1/clientes/{id}/
Então a API bloqueia com HTTP 403 Forbidden

# Fluxo 4: Gestão de Colaboradores, Tenant Isolation e Anti-Lockout
Dado um CLIENTE_GERENTE autenticado no próprio cliente
Quando envia POST /api/v1/clientes/{id}/usuarios/ com e-mail inédito e role "CLIENTE_ANALISTA"
Então o sistema cria o User, emite PasswordlessLoginToken de 48h, dispara e-mail de convite e retorna HTTP 201

Dado um CLIENTE_GERENTE autenticado
Quando tenta criar usuário com role "EMPRESA_ADMIN" ou acessar /api/v1/clientes/{outro_id}/usuarios/
Então a API rejeita a operação com HTTP 400, 403 ou 404 conforme a trava violada

Dado um CLIENTE_GERENTE autenticado
Quando tenta desativar a si próprio via POST /api/v1/clientes/{id}/usuarios/{proprio_id}/alternar_status/
Então a API bloqueia com HTTP 400 impedindo auto-bloqueio

# Fluxo 5: Perfil e Rotação de E-mail no Google Drive
Dado um CLIENTE_GERENTE do próprio cliente ou usuário interno da empresa
Quando envia POST /api/v1/clientes/{id}/trocar_email_drive/ com novo_email válido
Então o GoogleDriveStorageService atualiza o compartilhamento, grava ClienteAuditLog (ALTERACAO), notifica EMPRESA_ADMIN e retorna HTTP 200

Dado um upload de logo superior a 5 MB
Quando é enviado para POST /api/v1/clientes/{id}/atualizar_perfil/
Então a API rejeita o arquivo com HTTP 400 informando o limite de 5MB
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01 e RF-02 (CRUD PF/PJ + validação CPF/CNPJ) | Must | Entidade raiz multi-tenant referenciada por `accounts`, `contratos`, `pedidos`, `schedule` e `core`. 🟢 |
| RF-03 e RF-04 (Onboarding Magic Link 7d + Aceite público) | Must | Garante ativação homologada e validação de e-mail cadastral (ADR-005), com suíte E2E dedicada. 🟢 |
| RF-05 (Exclusão auditada + trava + forense N1) | Must | Protege integridade jurídica/contábil e trilha pericial (ADR-011), amplamente testado. 🟢 |
| RF-10 e RF-11 (Gestão de colaboradores + RBAC + anti-lockout) | Must | Controla acesso de usuários dos clientes e previne escalação de privilégio e auto-bloqueio. 🟢 |
| RF-06, RF-07, RF-08, RF-09 e RF-12 (Métricas, perfil/logo, Drive, reenvio convite/status) | Should | Funcionalidades operacionais importantes que dependem do núcleo já estabelecido (Drive possui fallback local). 🟢 |

> Prioridade inferida por frequência de chamada, papel na cadeia de dependências e cobertura de testes.

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/clientes/models.py` | `TipoCliente`, `StatusCliente`, `TipoEventoClienteAudit`, `validar_cnpj`, `validar_cpf`, `Cliente`, `ClienteAceiteLink`, `ClienteAuditLog` | 🟢 |
| `backend/apps/clientes/services.py` | `ClienteService` (`formalizar_aceite`, `excluir_cliente`, `reenviar_aprovacao_cliente`, `criar_colaborador_com_convite`, `reenviar_convite_usuario`) | 🟢 |
| `backend/apps/clientes/email_service.py` | `ClienteUsuarioEmailService` (`gerar_corpo_email_convite`, `enviar_convite_usuario`, `gerar_corpo_email_aprovacao_cliente`, `enviar_email_aprovacao_cliente`) | 🟢 |
| `backend/apps/clientes/serializers.py` | `ClienteUserSerializer`, `ClienteUserCreateSerializer`, `ClienteUserUpdateSerializer`, `ClienteSerializer`, `ClienteAprovacaoDetailSerializer` | 🟢 |
| `backend/apps/clientes/views.py` | `ClienteViewSet` (CRUD + 8 actions), `AceiteClienteView` (`get`, `post`) | 🟢 |
| `backend/apps/clientes/urls.py` | Rotas `/api/v1/clientes/` (`aprovacao/<uuid:token>/`, `aceite/<uuid:token>/`, router `ClienteViewSet`) | 🟢 |
| `backend/apps/clientes/admin.py` | `ClienteAdmin`, `ClienteAceiteLinkAdmin`, `ClienteAuditLogAdmin` | 🟢 |
| `backend/apps/clientes/apps.py` | `ClientesConfig` | 🟢 |
