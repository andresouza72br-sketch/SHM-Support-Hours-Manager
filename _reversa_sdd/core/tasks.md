# Módulo `core` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências Python instaladas (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `Pillow`, `requests`, `google-auth`, `python-dotenv`). 🟢
- [ ] App `apps.core` registrado em `INSTALLED_APPS` (`backend/config/settings.py:50`), `EXCEPTION_HANDLER` apontando para `"apps.core.exceptions.custom_exception_handler"` (`settings.py:196`), `MEDIA_ROOT`/`MEDIA_URL` configurados (`settings.py:140-141`) e rotas incluídas em `/api/v1/` (`config/urls.py:45`). 🟢
- [ ] Dependências cruzadas disponíveis: `clientes.Cliente` (FK de `RegistroSincronizacaoDrive`), `accounts.User` (FK `atualizado_por` em `ConfiguracaoBranding`), `contratos.ForensicAuditService`/`ForensicAuditLog` (para CLIs forenses), `pedidos.AnexoPedido` e `comunicacao.AnexoComentario` (para backfill CLI). 🟢
- [ ] Variáveis de ambiente documentadas: `GOOGLE_DRIVE_REFRESH_TOKEN`, `GOOGLE_DRIVE_OAUTH_CLIENT_ID`, `GOOGLE_DRIVE_OAUTH_CLIENT_SECRET`, `GOOGLE_DRIVE_USER_EMAIL`, `GOOGLE_DRIVE_ROOT_FOLDER`, `GOOGLE_DRIVE_ROOT_FOLDER_ID`, `GOOGLE_SERVICE_ACCOUNT_JSON`, `GOOGLE_SERVICE_ACCOUNT_FILE` (e opcionalmente `backend/config/google_oauth_client.json`). 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar `TimeStampedModel`, `StatusSincronizacaoDrive`, `RegistroSincronizacaoDrive` e `ConfiguracaoBranding` (`migrations` `0001`–`0002`)**
  - Origem no legado: `backend/apps/core/models.py:1-265`, `backend/apps/core/apps.py:1-5`, `backend/apps/core/migrations/0001_initial.py`, `backend/apps/core/migrations/0002_configuracaobranding.py`
  - Critério de pronto: Tabelas `shm_registro_sincronizacao_drive` (UUID PK e índices `[origem_modelo, origem_id]` e `[status, tentativas]`) e `shm_configuracao_branding` (singleton `id=1`, seed `RunPython(criar_branding_padrao)`) criadas; `get_instancia()`, cache `shm_configuracao_branding` (TTL `3600s`), `delete()` no-op, `obter_logo_base64()` e `obter_assinatura_base64()` operacionais.
  - Confiança: 🟢

- [ ] **T-02 — Implementar serialização canônica RFC 8785 e encadeamento criptográfico (`canonical_json.py`)**
  - Origem no legado: `backend/apps/core/canonical_json.py:1-80`
  - Critério de pronto: `GENESIS_HASH` (`"0"*64`), `EMPTY_PAYLOAD_HASH`, `_normalize_canonical_value`, `canonical_json_dumps`, `canonical_json_bytes`, `sha256_canonical_json` e `calculate_current_hash` produzem saída determinística idêntica entre reordenações de chaves, com `Decimal` formatado em 2 casas e datas ISO 8601.
  - Confiança: 🟢

- [ ] **T-03 — Implementar permissões RBAC globais (`permissions.py`)**
  - Origem no legado: `backend/apps/core/permissions.py:1-39`
  - Critério de pronto: Classes `IsEmpresaAdmin`, `IsEmpresaUser`, `IsClienteGerente` (com `has_object_permission` por `cliente_id`) e `IsClienteUser` disponíveis para importação pelos apps de domínio, respeitando ou corrigindo conscientemente `EC-CORE-01`.
  - Confiança: 🟢

- [ ] **T-04 — Implementar validadores de anexos (25 MB), CNPJ (RFB) e mídias de branding (5 MB + Pillow)**
  - Origem no legado: `backend/apps/core/validators.py:1-145`
  - Critério de pronto: `validar_arquivo_anexo` valida `EXTENSOES_PROIBIDAS`, `EXTENSOES_PERMITIDAS` e teto `25 MB`; `validar_cnpj` valida 14 dígitos e DVs módulo 11; `validar_imagem_branding` valida `{png, jpg, jpeg, webp, svg}`, teto `5 MB` e integridade via `PIL.Image.verify()` preservando ponteiro do stream.
  - Confiança: 🟢

- [ ] **T-05 — Implementar utilitários HTTP/hash (`utils.py`) e handler global de exceções (`exceptions.py`)**
  - Origem no legado: `backend/apps/core/utils.py:1-81`, `backend/apps/core/exceptions.py:1-28`
  - Critério de pronto: `get_client_ip`, `get_client_user_agent` e `calcular_hash_sha256` (chunks de `64 KB` para bytes, paths e file-likes) funcionais; `custom_exception_handler` converte `DjangoValidationError` em HTTP `400` e erros inesperados em HTTP `500` padronizado com log.
  - Confiança: 🟢

- [ ] **T-06 — Implementar serializers, views e rotas da API de Branding (`/api/v1/branding/` e `/api/v1/admin/branding/`)**
  - Origem no legado: `backend/apps/core/serializers.py:1-128`, `backend/apps/core/views.py:1-54`, `backend/apps/core/urls.py:1-7`
  - Critério de pronto: `BrandingPublicoView` (`AllowAny`) retorna apenas os 7 campos públicos; `BrandingAdminView` (`IsEmpresaAdmin`, `GET/PUT/PATCH/POST`, `MultiPartParser`/`FormParser`/`JSONParser`) valida CNPJ/imagens, suporta `remover_logotipo`/`remover_assinatura` e grava `atualizado_por=request.user`.
  - Confiança: 🟢

- [ ] **T-07 — Implementar sanitização e geração de caminhos determinísticos de storage (`storage/paths.py`)**
  - Origem no legado: `backend/apps/core/storage/paths.py:1-85`, `backend/apps/core/storage/__init__.py:1-23`
  - Critério de pronto: `sanitizar_nome_arquivo`, `caminho_anexo_pedido` (`clientes/{cliente_id}/pedidos/{pedido_id}/{ano}/{nome}`) e `caminho_anexo_comentario` (`clientes/{cliente_id}/ciclos/{ciclo_id}/{ano}/{nome}`) disponíveis e reexportados por `apps.core.storage`.
  - Confiança: 🟢

- [ ] **T-08 — Implementar `GoogleDriveStorageService` (auth OAuth2/SA, modo simulação, pastas, permissões e upload/exclusão)**
  - Origem no legado: `backend/apps/core/storage/google_drive_service.py:1-556`
  - Critério de pronto: Autenticação OAuth2 (`GOOGLE_DRIVE_REFRESH_TOKEN`) e fallback Service Account funcionais; sem credenciais opera em modo `mock_*`; `testar_conexao`, `obter_ou_criar_pasta_raiz`, `obter_ou_criar_pasta_cliente`, `obter_ou_criar_subpasta`, `compartilhar_pasta_com_cliente`, `listar_permissoes`, `revogar_permissao_por_email`, `trocar_email_compartilhamento`, `upload_arquivo` e `excluir_arquivo` implementados com timeouts `8s`/`10s`/`25s`.
  - Confiança: 🟢

- [ ] **T-09 — Implementar orquestração assíncrona de sincronização e expurgo (`storage/sync.py`)**
  - Origem no legado: `backend/apps/core/storage/sync.py:1-162`
  - Critério de pronto: `agendar_sincronizacao_arquivo()` grava `RegistroSincronizacaoDrive` (`PENDENTE`) e agenda `_executar_sincronizacao_em_thread` via `transaction.on_commit`; worker atualiza `SINCRONIZANDO` → `SINCRONIZADO`/`ERRO` com `hash_sha256` e link Drive; `agendar_expurgo_arquivo_drive` exclui remoto e marca `EXCLUIDO`.
  - Confiança: 🟢

- [ ] **T-10 — Implementar comandos CLI de auditoria forense (`audit_seal_daily`, `audit_verify_integrity`)**
  - Origem no legado: `backend/apps/core/management/commands/audit_seal_daily.py:1-70`, `backend/apps/core/management/commands/audit_verify_integrity.py:1-82`
  - Critério de pronto: `audit_seal_daily` aceita `--data` (`AAAA-MM-DD`) e `--particao` lavrando selos diários via `ForensicAuditService.selar_particao_diaria`; `audit_verify_integrity` aceita `--particao` e `--contrato-id` e lança `CommandError` em qualquer partição corrompida.
  - Confiança: 🟢

- [ ] **T-11 — Implementar comandos CLI de governança Google Drive (`autorizar_google_drive`, `gerenciar_storage_drive`, `sincronizar_storage_drive`)**
  - Origem no legado: `backend/apps/core/management/commands/autorizar_google_drive.py:1-226`, `gerenciar_storage_drive.py:1-174`, `sincronizar_storage_drive.py:1-128`
  - Critério de pronto: `autorizar_google_drive --porta` conclui fluxo OAuth2 e grava `GOOGLE_DRIVE_REFRESH_TOKEN` no `.env`; `gerenciar_storage_drive` suporta `--diagnostico`, `--auditar-permissoes` e `--trocar-email-cliente`; `sincronizar_storage_drive` inventaria `AnexoPedido`/`AnexoComentario` e sincroniza com flags `--cliente-id`, `--forcar`, `--apenas-erros`.
  - Confiança: 🟢

- [ ] **T-12 — Implementar comandos CLI utilitários de desenvolvimento (`run_mail_server`, `seed_demo_data`)**
  - Origem no legado: `backend/apps/core/management/commands/run_mail_server.py:1-22`, `backend/apps/core/management/commands/seed_demo_data.py:1-606`
  - Critério de pronto: `run_mail_server` inicia `tools/mail-server/dev_mail_server.py`; `seed_demo_data` cria usuários, clientes, contratos, documentos, pedidos, ciclos, tarefas, comentários, notificações e configurações de notificação de forma idempotente.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Testes de Branding Singleton, validação CNPJ, upload/remoção e limite 5 MB**
  - Origem no legado: `backend/tests/test_branding.py:1-179` (`7` testes existentes) 🟢
- [ ] **TT-02 — Testes de canonicalização RFC 8785 e cálculo determinístico de hashes**
  - Origem no legado: `backend/tests/test_canonical_json_hashing.py:1-106` (`7` testes existentes) 🟢
- [ ] **TT-03 — Testes de validação de anexos gerais (25 MB, extensões permitidas e proibidas)**
  - Origem no legado: `backend/tests/test_anexos_validations.py:1-66` (`8` testes existentes) 🟢
- [ ] **TT-04 — Testes de Storage Híbrido VPS + Google Drive (paths, SHA-256, modo simulação, sync, expurgo e rotação de e-mail)**
  - Origem no legado: `backend/tests/test_storage_hibrido_drive.py:1-250` (`9` testes existentes) 🟢
- [ ] **TT-05 — Testes de `permissions.py` e `custom_exception_handler` (incluindo regressão de `EC-CORE-01` e `EC-CORE-07`)**
  - Origem no legado: Sem suíte unitária dedicada a `apps/core/permissions.py` nem `apps/core/exceptions.py` (cobertura de regressão a criar conforme `questions.md#pergunta-5.1, 19.1`). 🟡
- [ ] **TT-06 — Testes dos comandos CLI forenses (`audit_seal_daily`, `audit_verify_integrity`)**
  - Origem no legado: Lacuna — validar cobertura direta via `call_command` além dos testes de serviço em `test_audit_daily_seal_api.py` e `test_audit_integrity_verifier.py` 🟡
- [ ] **TT-07 — Testes dos comandos CLI de Storage Drive (`sincronizar_storage_drive`, `gerenciar_storage_drive`, `autorizar_google_drive`)**
  - Origem no legado: Sem suíte automatizada dedicada aos 3 management commands de Drive (cobertura de backfill completo conforme `questions.md#pergunta-18.2`). 🟡

## Tarefas de Migração de Dados

- [ ] **TM-01 — Garantir execução da migration `0002_configuracaobranding` (`RunPython(criar_branding_padrao)`)**
  - Origem no legado: `backend/apps/core/migrations/0002_configuracaobranding.py:8-25, 65` 🟢
- [ ] **TM-02 — Executar backfill de anexos legados via `python manage.py sincronizar_storage_drive` após provisionamento de credenciais Drive**
  - Origem no legado: `backend/apps/core/management/commands/sincronizar_storage_drive.py:29-128` 🟢

## Ordem Sugerida
1. **`T-01` (`TimeStampedModel` e models base), `T-02` (`canonical_json`), `T-03` (`permissions`), `T-04` (`validators`), `T-05` (`utils`/`exceptions`):** Devem ser implementadas primeiro, pois todos os demais módulos do backend importam esses contratos na inicialização do Django.
2. **`T-07` (`storage/paths`), `T-08` (`GoogleDriveStorageService`) e `T-09` (`storage/sync`):** Dependem de `T-01` (`RegistroSincronizacaoDrive`) e `clientes.Cliente` antes de conectar signals de `pedidos`, `comunicacao` e `contratos`.
3. **`T-06` (API de Branding):** Depende de `T-01`, `T-03` e `T-04`.
4. **`T-10`, `T-11`, `T-12` (CLIs) e `TT-01`..`TT-07`:** Dependem da conclusão dos módulos consumidores (`contratos`, `pedidos`, `comunicacao`, `notificacoes`) devido ao acoplamento inverso dos management commands.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢 / 🟡)
- **Política *fail-closed* em `core/permissions.py` (`EC-CORE-01`, `questions.md#pergunta-5.1`, 2026-12-16):** Corrigir precedência `and`/`or` e incluir `is_superuser` em `IsEmpresaUser`, e retornar `False` (*fail-closed*) em `IsClienteGerente.has_object_permission` quando ausente `pedido`/`cliente_id`. 🟢
- **Cache compartilhado e validação hex (`EC-CORE-02`, `questions.md#pergunta-19.1`, 2026-12-16):** Especificar Redis compartilhado e validação hex para `ConfiguracaoBranding` em ambiente multi-worker. 🟢
- **Segurança de uploads (`EC-CORE-03`, `questions.md#pergunta-18.3`, 2026-12-16):** Sanitizar `.svg` contra XSS (ou remover da whitelist) e validar MIME/magic bytes reais. 🟢
- **Fila durável e backfill completo (`EC-CORE-04`, `EC-CORE-06`, `questions.md#pergunta-18.2`, 2026-12-16):** Migrar threads daemon para fila durável / job de recuperação de registros presos em `SINCRONIZANDO`, unificar `calcular_hash_sha256` e incluir `ExtratoOficialGerado` / `ContratoDocumento` no backfill de `sincronizar_storage_drive`. 🟢
- **Hardening Drive, CLIs, versão e auditoria (`EC-CORE-05`, `EC-CORE-06`, `EC-CORE-07`, `questions.md#pergunta-19.1`, 2026-12-16):** Remover `unittest.mock.MagicMock` em produção, cachear `access_token` OAuth2, parametrizar e-mail corporativo padrão, adicionar trava de ambiente em `seed_demo_data`, padronizar versão `2.6.0` em `SPECTACULAR_SETTINGS`, definir política de `HTTP_X_FORWARDED_FOR` confiável e exibição controlada de erros em `DEBUG=True`. 🟢 *(Escolha específica da engine de fila durável registrada como item moderado em `gaps.md` 🟡.)*
