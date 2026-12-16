# Módulo `clientes` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências base disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `Pillow` para `ImageField`, `google-api-python-client` / SDK Drive em `core`). 🟢
- [ ] Apps `core` (`TimeStampedModel`, `IsEmpresaAdmin`, `get_client_ip`, `get_client_user_agent`, `GoogleDriveStorageService`), `accounts` (`User`, `UserRole`, `PasswordlessLoginToken`), `contratos` (`ForensicAuditService`, `Contrato`), `pedidos` (`Pedido`) e `notificacoes` (`Notification`, `NotificacaoConfigService`, `NotificacaoService`) disponíveis. 🟢
- [ ] Variáveis de ambiente documentadas: `FRONTEND_URL`, `DEFAULT_FROM_EMAIL`, `EMAIL_*` e credenciais/configuração do Google Drive corporativo. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar enums e validadores matemáticos `validar_cnpj` e `validar_cpf`**
  - Origem no legado: `backend/apps/clientes/models.py:9-57`
  - Critério de pronto: `TipoCliente` (`PF`, `PJ`), `StatusCliente` (`pendente_aprovacao`, `ativo`, `suspenso`, `inativo`), `TipoEventoClienteAudit` (`CRIACAO`, `ALTERACAO`, `APROVACAO`, `EXCLUSAO`), `validar_cnpj` (14 dígitos, módulo 11) e `validar_cpf` (11 dígitos, módulo 11) implementados e rejeitando sequências repetidas.
  - Confiança: 🟢

- [ ] **T-02 — Implementar o modelo `Cliente` com unicidade de CPF/CNPJ**
  - Origem no legado: `backend/apps/clientes/models.py:59-146`
  - Critério de pronto: Tabela `shm_cliente` criada herdando `TimeStampedModel`, com campos PF/PJ e restrição de unicidade para `cnpj` (PJ) e `cpf` (PF) (`questions.md#pergunta-4`), endereço, branding (`logo`, `cor_primaria_hex`, `emails_notificacao_padrao`), status default `pendente_aprovacao`, campos de aprovação/verificação de e-mail, campos Google Drive (`email_google_drive`, `gdrive_folder_id`, `gdrive_folder_url`, `gdrive_shared_at`), properties `display_name`/`logo_url` e validação condicional em `clean()`/`save()`.
  - Confiança: 🟢

- [ ] **T-03 — Implementar modelos `ClienteAceiteLink` e `ClienteAuditLog`**
  - Origem no legado: `backend/apps/clientes/models.py:149-212`
  - Critério de pronto: Tabelas `shm_cliente_aceite_link` (UUID único, expiração, `usado`, IP/UA e property `is_expirado`) e `shm_cliente_audit_log` (sem FK para `Cliente`, preservando `cliente_id`, nome, documento, justificativa e dados do autor) criadas.
  - Confiança: 🟢

- [ ] **T-04 — Criar serializers de cliente, aprovação pública e colaboradores**
  - Origem no legado: `backend/apps/clientes/serializers.py:1-226`
  - Critério de pronto: `ClienteSerializer` (validação PF/PJ com `validar_cnpj`/`validar_cpf`, métricas `total_contratos`, `contratos_ativos`, `total_usuarios`, `saldo_total_horas` usando `_prefetched_objects_cache`, e campos `aceite_*`), `ClienteAprovacaoDetailSerializer`, `ClienteUserSerializer`, `ClienteUserCreateSerializer` (`email__iexact` único e escolha restrita a `CLIENTE_GERENTE`/`CLIENTE_ANALISTA`) e `ClienteUserUpdateSerializer` implementados.
  - Confiança: 🟢

- [ ] **T-05 — Implementar `ClienteUsuarioEmailService` para aprovação cadastral e convites**
  - Origem no legado: `backend/apps/clientes/email_service.py:10-270`
  - Critério de pronto: E-mails HTML + texto gerados com links `{FRONTEND_URL}/aceite-cliente/{token}` (7 dias) e `{FRONTEND_URL}/magic-link/{token}` (48h), respeitando toggles `CLIENTE_APROVACAO_CADASTRO` e `CLIENTE_CONVITE_USUARIO` em `NotificacaoConfigService` e usando `EmailMultiAlternatives(..., fail_silently=False)` com captura de erro.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `ClienteService.formalizar_aceite` e `reenviar_aprovacao_cliente`**
  - Origem no legado: `backend/apps/clientes/services.py:22-120, 236-253`
  - Critério de pronto: `formalizar_aceite` (`@transaction.atomic`) trata 404/409/410, marca link como usado com IP/UA, promove `Cliente` para `ativo` + `email_verificado=True` e dispara notificações `CLIENTE_CADASTRO_CONFIRMADO`; `reenviar_aprovacao_cliente` reutiliza link válido ou cria novo de 7 dias e envia e-mail.
  - Confiança: 🟢

- [ ] **T-07 — Implementar `ClienteService.excluir_cliente` com travas e auditoria forense N1**
  - Origem no legado: `backend/apps/clientes/services.py:123-233`
  - Critério de pronto: `@transaction.atomic` bloqueia se houver contratos ou pedidos ou justificativa `< 10` chars, grava `ClienteAuditLog(EXCLUSAO)`, registra `ForensicAuditService` nível `N1` na partição `cliente:{id}` em modo *fail-closed*, notifica `EMPRESA_ADMIN` ativos (exceto autor) e executa `cliente.delete()`.
  - Confiança: 🟢

- [ ] **T-08 — Implementar `ClienteService.criar_colaborador_com_convite` e `reenviar_convite_usuario`**
  - Origem no legado: `backend/apps/clientes/services.py:256-329`
  - Critério de pronto: `@transaction.atomic` gera `username` único normalizado, senha temporária `secrets.token_urlsafe(12)`, `PasswordlessLoginToken` de 48h e envia e-mail `CLIENTE_CONVITE_USUARIO`.
  - Confiança: 🟢

- [ ] **T-09 — Implementar `ClienteViewSet` (CRUD, isolamento multi-tenant, exclusão e reenvio seguro)**
  - Origem no legado: `backend/apps/clientes/views.py:35-52, 143-230`
  - Critério de pronto: `IsEmpresaAdmin` exigido em `create`, `update`, `partial_update`, `destroy`, `excluir`, `reenviar_aprovacao` e `sincronizar_drive` (`questions.md#pergunta-3`); `get_queryset` isola clientes por `user.cliente_id`; `perform_create` gera link de 7 dias e envia e-mail; `destroy`/`excluir` lê `justificativa` do body ou query param; `aceite_token` / `token` ocultados quando `DEBUG=False` e para não-admins (`questions.md#pergunta-3`).
  - Confiança: 🟢

- [ ] **T-10 — Implementar actions de Google Drive e autoatendimento de perfil em `ClienteViewSet`**
  - Origem no legado: `backend/apps/clientes/views.py:54-141, 187-202, 233-273`
  - Critério de pronto: `sincronizar_drive` (`IsEmpresaAdmin`), `trocar_email_drive` (com validação de `@`, `ClienteAuditLog(ALTERACAO)` e notificação aos `EMPRESA_ADMIN`), sync resiliente em `perform_update` e `atualizar_perfil` (restringindo ações da empresa a `EMPRESA_ADMIN`, retirando `EMPRESA_TECNICO` — `questions.md#pergunta-5`, além de `CLIENTE_GERENTE` do próprio cliente, com limite de 5 MB na `logo`) funcionais.
  - Confiança: 🟢

- [ ] **T-11 — Implementar actions de gestão de colaboradores (`/usuarios/`) em `ClienteViewSet`**
  - Origem no legado: `backend/apps/clientes/views.py:278-396`
  - Critério de pronto: Endpoints `usuarios` (`GET`/`POST`), `usuario_detail` (`PATCH`/`DELETE` com soft-delete), `reenviar_convite` e `alternar_status` implementados com anti-privilege escalation, anti-lockout e ocultação de `token` quando `DEBUG=False`.
  - Confiança: 🟢

- [ ] **T-12 — Implementar `AceiteClienteView` e roteamento `/api/v1/clientes/`**
  - Origem no legado: `backend/apps/clientes/views.py:399-451`, `backend/apps/clientes/urls.py:1-11`, `backend/config/urls.py:35`
  - Critério de pronto: Rotas `aprovacao/<uuid:token>/` e `aceite/<uuid:token>/` registradas com `authentication_classes=[]` e `AllowAny`, retornando dados públicos no `GET` e formalizando aceite no `POST` com IP/UA.
  - Confiança: 🟢

- [ ] **T-13 — Registrar models no Django Admin**
  - Origem no legado: `backend/apps/clientes/admin.py:1-23`
  - Critério de pronto: `ClienteAdmin`, `ClienteAceiteLinkAdmin` e `ClienteAuditLogAdmin` (com todos os campos em `readonly_fields`) registrados.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Testes de criação PJ/PF e validação matemática de CNPJ/CPF**
  - Origem no legado: `backend/tests/test_clientes_e_usuarios.py:81-112`
  - Critério de pronto: Cobre criação PJ válida (HTTP 201), rejeição de CNPJ repetitivo/inválido (HTTP 400) e cenários equivalentes de PF/CPF. 🟢 (PJ) / 🟡 (PF)
- [ ] **TT-02 — Testes de onboarding Magic Link de 7 dias, aceite público e reenvio**
  - Origem no legado: `backend/tests/test_clientes_e_usuarios.py:174-267`
  - Critério de pronto: Cobre criação em `pendente_aprovacao`, consulta pública `GET`, aprovação `POST` (200), bloqueio de reuso (409), link expirado (410), token inexistente (404) e `reenviar_aprovacao`. 🟢 (200/409/reenvio) / 🟡 (410/404)
- [ ] **TT-03 — Testes de exclusão auditada, travas de integridade e falha forense**
  - Origem no legado: `backend/tests/test_clientes_e_usuarios.py:268-333`
  - Critério de pronto: Cobre bloqueio com contrato/pedido vinculado (400), justificativa < 10 chars (400), bloqueio para não-admin (403), exclusão bem-sucedida com gravação de `ClienteAuditLog` + evento forense N1 e rollback se `ForensicAuditService` falhar. 🟢 (contrato/justificativa/403/sucesso) / 🟡 (pedido/rollback forense)
- [ ] **TT-04 — Testes de gestão de colaboradores, isolamento multi-tenant, anti-privilege escalation e anti-lockout**
  - Origem no legado: `backend/tests/test_clientes_e_usuarios.py:113-173`
  - Critério de pronto: Cobre listagem, criação com token 48h, bloqueio de `EMPRESA_ADMIN` por `CLIENTE_GERENTE`, isolamento entre clientes (403/404), `alternar_status`, `DELETE` lógico, `PATCH` e anti-lockout. 🟢
- [ ] **TT-05 — Testes de integração Google Drive (`sincronizar_drive` e `trocar_email_drive`)**
  - Origem no legado: `backend/tests/test_storage_hibrido_drive.py:230-260`
  - Critério de pronto: Cobre rotação de e-mail do Drive, criação de `ClienteAuditLog(ALTERACAO)`, notificações e erro 400 para e-mail inválido/falha do serviço. 🟢
- [ ] **TT-06 — Testes de `atualizar_perfil` e limite de upload de 5 MB**
  - Origem no legado: `backend/apps/clientes/views.py:241-273`
  - Critério de pronto: Cobre atualização por `CLIENTE_GERENTE` do próprio cliente, rejeição de logo > 5 MB com HTTP 400 e bloqueio para `CLIENTE_ANALISTA` (HTTP 403). 🟡

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migrations do módulo `clientes` em ordem**
  - Origem no legado: `backend/apps/clientes/migrations/0001_initial.py` até `0006_cliente_email_google_drive_cliente_gdrive_folder_id_and_more.py`
  - Critério de pronto: Tabelas `shm_cliente`, `shm_cliente_aceite_link` e `shm_cliente_audit_log` criadas com todas as colunas de branding, aprovação Magic Link e Google Drive antes ou em conjunto com a migration `0001_initial` de `accounts` (que referencia `clientes.Cliente`). 🟢

## Ordem Sugerida
1. **T-01, T-02 e T-03 + TM-01** primeiro (por dependência cruzada de FK com `accounts.User.cliente`).
2. **T-04** e **T-05** (serializers e camada de templates/envio de e-mails).
3. **T-06, T-07 e T-08** (regras transacionais em `ClienteService`).
4. **T-09, T-10, T-11, T-12 e T-13** (views, rotas e Django Admin), seguidos por **TT-01..TT-06**.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢)
- **Sigilo de `aceite_token` / `token` (`questions.md#pergunta-3`, 2026-12-16):** `ClienteSerializer.aceite_token` e o campo `token` de `POST /reenviar_aprovacao/` devem ser ocultados quando `settings.DEBUG = False` e restringidos para não expor o token a perfis não administrativos (`CLIENTE_ANALISTA`). 🟢
- **Autorização de `sincronizar_drive` (`questions.md#pergunta-3`, 2026-12-16):** `POST /api/v1/clientes/{id}/sincronizar_drive/` deve exigir `IsEmpresaAdmin`. 🟢
- **Restrição administrativa a `EMPRESA_ADMIN` (`questions.md#pergunta-5`, 2026-12-16):** Ações administrativas em `clientes` (criar/desativar colaboradores, trocar e-mail do Drive, atualizar perfil) devem ser restritas a `EMPRESA_ADMIN` (retirando de `EMPRESA_TECNICO`). 🟢
- **Unicidade de `cnpj` e `cpf` (`questions.md#pergunta-4`, 2026-12-16):** `Cliente.cnpj` (PJ) e `Cliente.cpf` (PF) devem possuir restrição de unicidade para impedir múltiplos cadastros com o mesmo documento. 🟢
