# Módulo `core` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/`)
Montados em `backend/config/urls.py:45` via `include("apps.core.urls")` (`backend/apps/core/urls.py:4-7`). O endpoint global de health check (`/api/v1/status/`) reside em `backend/config/urls.py:10-24`: 🟢

| Método | Caminho | Entrada | Saída | Status codes |
|--------|---------|---------|-------|--------------|
| `GET` | `/api/v1/branding/` | — (`AllowAny`) | `BrandingPublicoSerializer` (`7` campos públicos) | `200` |
| `GET` | `/api/v1/admin/branding/` | — (`IsEmpresaAdmin`) | `ConfiguracaoBrandingAdminSerializer` (`20` campos de leitura) | `200`, `401`, `403` |
| `PUT` | `/api/v1/admin/branding/` | `ConfiguracaoBrandingAdminSerializer` (`partial=False`, JSON/Multipart/Form) | `ConfiguracaoBrandingAdminSerializer` | `200`, `400`, `401`, `403` |
| `PATCH` / `POST` | `/api/v1/admin/branding/` | `ConfiguracaoBrandingAdminSerializer` (`partial=True`, suporta `remover_logotipo` / `remover_assinatura`) | `ConfiguracaoBrandingAdminSerializer` | `200`, `400`, `401`, `403` |
| `GET` | `/api/v1/status/` *(global `config/urls.py`)* | — | JSON de versão/release (`service`, `version`, `timestamp`, ...) | `200` |

### Classes, Models, Helpers, Serviços e Comandos CLI

| Símbolo | Assinatura / Tipo | Retorno / Comportamento | Origem |
|---------|-------------------|-------------------------|--------|
| `TimeStampedModel` | `models.Model` (`abstract = True`) | `criado_em` (`db_index=True`), `atualizado_em` | `models.py:5-10` 🟢 |
| `StatusSincronizacaoDrive` | `models.TextChoices` | `pendente`, `sincronizando`, `sincronizado`, `erro`, `excluido` | `models.py:13-18` 🟢 |
| `RegistroSincronizacaoDrive` | `TimeStampedModel` (`shm_registro_sincronizacao_drive`) | Inventário de espelhamento VPS → Google Drive (UUID PK) | `models.py:21-63` 🟢 |
| `ConfiguracaoBranding` | `TimeStampedModel` (`shm_configuracao_branding`) | Singleton `id=1`; `get_instancia()`, `obter_logo_base64()`, `obter_assinatura_base64()`, `clean()`, `save()`, `delete()` | `models.py:66-265` 🟢 |
| `canonical_json_dumps` | `(data: Any) -> str` | Serialização determinística RFC 8785 (chaves ordenadas, sem espaços, `Decimal` 2 casas) | `canonical_json.py:30-46` 🟢 |
| `canonical_json_bytes` | `(data: Any) -> bytes` | Bytes UTF-8 de `canonical_json_dumps(data)` | `canonical_json.py:49-51` 🟢 |
| `sha256_canonical_json` | `(data: Any) -> str` | SHA-256 hex (ou `EMPTY_PAYLOAD_HASH` para `None`, `{}`, `""`) | `canonical_json.py:54-61` 🟢 |
| `calculate_current_hash` | `(previous_hash, sequencia, timestamp_iso, usuario_id, tipo_evento, payload_hash) -> str` | SHA-256 de `"{prev}\|{seq}\|{ts}\|{uid}\|{tipo}\|{phash}"` | `canonical_json.py:64-80` 🟢 |
| `IsEmpresaAdmin` / `IsEmpresaUser` / `IsClienteGerente` / `IsClienteUser` | `rest_framework.permissions.BasePermission` | Controle de acesso por `user.role`, `is_staff`, `is_superuser` e `cliente_id` | `permissions.py:3-39` 🟢 |
| `validar_arquivo_anexo` | `(arquivo) -> None` | Valida blacklist, whitelist e teto `25 MB` | `validators.py:34-62` 🟢 |
| `validar_cnpj` | `(valor: str) -> str` | Higieniza para 14 dígitos e valida DVs da RFB | `validators.py:65-103` 🟢 |
| `validar_imagem_branding` | `(arquivo) -> None` | Valida `{png, jpg, jpeg, webp, svg}`, teto `5 MB` e integridade Pillow | `validators.py:110-144` 🟢 |
| `get_client_ip` / `get_client_user_agent` | `(request) -> str` | Extrai IP (`X-Forwarded-For` / `REMOTE_ADDR`) e `User-Agent` | `utils.py:1-20` 🟢 |
| `calcular_hash_sha256` | `(arquivo_ou_caminho) -> str` | SHA-256 em streaming de `64 KB` para bytes, path ou file-like | `utils.py:23-80` 🟢 |
| `custom_exception_handler` | `(exc, context) -> Response` | Converte `DjangoValidationError` em `400` e não tratadas em `500` | `exceptions.py:9-28` 🟢 |
| `BrandingPublicoView` / `BrandingAdminView` | `APIView` | Consulta pública (`AllowAny`) e CRUD singleton (`IsEmpresaAdmin`) | `views.py:9-54` 🟢 |
| `sanitizar_nome_arquivo` / `caminho_anexo_pedido` / `caminho_anexo_comentario` | `storage/paths.py` | Gera caminhos locais determinísticos sob `clientes/{cliente_id}/...` | `storage/paths.py:7-55` 🟢 |
| `GoogleDriveStorageService` | `class` (`root_folder_name="SHM-Storage"`) | Autenticação OAuth2/SA, pastas, permissões `reader`, rotação de e-mail, upload/delete | `storage/google_drive_service.py:11-556` 🟢 |
| `agendar_sincronizacao_arquivo` | `(origem_modelo, origem_id, caminho_local, nome_arquivo, tamanho_bytes=0, hash_sha256="", cliente=None) -> RegistroSincronizacaoDrive` | Cria/atualiza registro `PENDENTE` e agenda thread após `transaction.on_commit` | `storage/sync.py:93-139` 🟢 |
| `agendar_expurgo_arquivo_drive` | `(gdrive_file_id: Optional[str]) -> None` | Dispara thread daemon para `excluir_arquivo()` e marca `EXCLUIDO` | `storage/sync.py:142-162` 🟢 |
| `audit_seal_daily` / `audit_verify_integrity` | `BaseCommand` | Fechamento diário pericial e auditoria matemática da trilha RFC 8785 | `audit_seal_daily.py`, `audit_verify_integrity.py` 🟢 |
| `autorizar_google_drive` / `gerenciar_storage_drive` / `sincronizar_storage_drive` | `BaseCommand` | Setup OAuth2 5 TB, diagnóstico/auditoria/troca de e-mail e backfill Drive | `commands/*.py` 🟢 |
| `run_mail_server` / `seed_demo_data` | `BaseCommand` | SMTP local de testes e seed completo de demonstração | `run_mail_server.py`, `seed_demo_data.py` 🟢 |

## Fluxo Principal

### Fluxo 1 — Gestão e Consumo do Branding Corporativo (`ConfiguracaoBranding`)
1. Ao migrar `apps.core` (`0002_configuracaobranding.py:8-25, 65`), `RunPython(criar_branding_padrao)` garante a existência do registro `id=1` com defaults institucionais. 🟢
2. Consumidores internos (`ExtratoPdfService`, `EmailService`, `BrandingPublicoView`, `BrandingAdminView`) invocam `ConfiguracaoBranding.get_instancia()` (`models.py:197-227`), que consulta `cache.get("shm_configuracao_branding")`; em cache miss, lê `id=1` (ou cria caso ausente) e armazena por `3600s`. 🟢
3. Para renderização de PDFs via WeasyPrint/ReportLab (`backend/apps/contratos/pdf_service.py:689`), `obter_logo_base64()` e `obter_assinatura_base64()` leem o arquivo de `MEDIA_ROOT` e retornam Data URI `data:image/<mime>;base64,...` (`models.py:229-265`). 🟢
4. Em `BrandingAdminView._salvar()` (`views.py:44-54`), `ConfiguracaoBrandingAdminSerializer` valida `cnpj` (`validar_cnpj`), `logotipo` e `representante_assinatura` (`validar_imagem_branding`, máx. 5 MB + Pillow), processa eventuais flags `remover_logotipo` / `remover_assinatura` (`serializers.py:84-96`) e salva com `atualizado_por=request.user`, disparando `ConfiguracaoBranding.save()` que força `self.id = 1` e executa `cache.delete("shm_configuracao_branding")` (`models.py:186-190`). 🟢

### Fluxo 2 — Canonicalização RFC 8785 e Encadeamento Criptográfico (`ForensicAuditService`)
1. `ForensicAuditService` invoca `sha256_canonical_json(payload)` (`canonical_json.py:54-61`). 🟢
2. Se `payload` não for vazio (`None`, `{}` ou `""`), `_normalize_canonical_value()` ordena chaves de `dict` recursivamente, converte `Decimal` via `f"{val:.2f}"`, `date`/`datetime` via `.isoformat()` e `UUID` para `str`, e `canonical_json_dumps()` gera JSON compacto UTF-8 (`separators=(",", ":")`, `ensure_ascii=False`) para hash SHA-256 (`canonical_json.py:12-61`). 🟢
3. Em seguida, `calculate_current_hash()` concatena `"{previous_hash or GENESIS_HASH}|{sequencia}|{timestamp_iso}|{usuario_id_str}|{tipo_evento}|{payload_hash}"` e calcula o SHA-256 do elo corrente (`canonical_json.py:64-80`). 🟢

### Fluxo 3 — Storage Híbrido Local-First e Espelhamento Assíncrono
1. Na gravação de anexos (`AnexoPedido`, `AnexoComentario`) ou extratos (`ExtratoPdfService`), o caminho local em `MEDIA_ROOT` é determinado por `caminho_anexo_pedido` / `caminho_anexo_comentario` com `sanitizar_nome_arquivo()` (`storage/paths.py:7-55`), e o SHA-256 é calculado em streaming de 64 KB (`utils.py:23-80` / `paths.py:58-85`). 🟢
2. O chamador invoca `agendar_sincronizacao_arquivo()` (`storage/sync.py:93-139`), que faz `get_or_create` em `RegistroSincronizacaoDrive` (chave `(origem_modelo, origem_id)`) com `status=PENDENTE` e registra `_disparar()` em `transaction.on_commit`. 🟢
3. Após o commit, a thread daemon executa `_executar_sincronizacao_em_thread(registro_id)` (`storage/sync.py:14-90`): marca `SINCRONIZANDO`, incrementa `tentativas`, valida existência local em `MEDIA_ROOT`, garante `hash_sha256`, resolve a pasta do cliente (`obter_ou_criar_pasta_cliente`) e subpasta do módulo (`obter_ou_criar_subpasta`), e chama `GoogleDriveStorageService.upload_arquivo()` (`multipart` até 25s timeout). 🟢
4. Em sucesso, grava `status=SINCRONIZADO`, `gdrive_file_id`, `gdrive_web_view_link`, `sincronizado_em` e limpa `ultimo_erro`; em falha, grava `status=ERRO` e `ultimo_erro` (`storage/sync.py:64-90`). 🟢
5. Na exclusão do anexo (`post_delete`), `agendar_expurgo_arquivo_drive(gdrive_file_id)` dispara thread daemon que chama `GoogleDriveStorageService.excluir_arquivo()` e atualiza `RegistroSincronizacaoDrive.status = EXCLUIDO` (`storage/sync.py:142-162`). 🟢

### Fluxo 4 — Autenticação e Governança Google Drive (`GoogleDriveStorageService` & CLIs)
1. `_obter_sessao_autenticada()` (`google_drive_service.py:72-144`) chama `load_dotenv()`, verifica primeiro `GOOGLE_DRIVE_REFRESH_TOKEN` + credenciais OAuth (env ou `backend/config/google_oauth_client.json`) trocando por `access_token` via `POST https://oauth2.googleapis.com/token`; caso indisponível, tenta Service Account (`GOOGLE_SERVICE_ACCOUNT_JSON` ou `GOOGLE_SERVICE_ACCOUNT_FILE`) com escopos `drive` e `drive.file`. 🟢
2. `obter_ou_criar_pasta_cliente()` cria a pasta `"{cliente.id} - {identificador}"` sob a pasta raiz (`SHM-Storage`) e compartilha (`role="reader"`, `type="user"`, `sendNotificationEmail=false`) com `email_google_drive or email_contato` (`google_drive_service.py:238-301, 334-361`). 🟢
3. `trocar_email_compartilhamento(cliente, novo_email)` lista e revoga permissões do `email_google_drive` anterior (`DELETE /files/{id}/permissions/{perm_id}`), concede permissão `reader` ao novo e-mail e atualiza `cliente.email_google_drive` e `cliente.gdrive_shared_at` (`google_drive_service.py:363-465`). 🟢

## Fluxos Alternativos
- **Modo simulação sem credenciais Google Drive:** Quando `_tem_credenciais_configuradas()` retorna `False` (exceto quando `_obter_sessao_autenticada` é um `MagicMock` de teste), `GoogleDriveStorageService` opera offline retornando IDs `mock_root_shm_storage_id`, `mock_cliente_folder_{id}`, `mock_subpasta_{nome}`, `mock_gdrive_file_{hash}` e status `"mock_desenvolvimento"` (`google_drive_service.py:62-70, 153-162, 206-207, 246-254, 307-308, 477-484`). 🟢
- **Fallback de `ConfiguracaoBranding.get_instancia()` em migrations:** Se a tabela `shm_configuracao_branding` ainda não existir no banco, o `except Exception` retorna instância transitória em memória sem persistência (`models.py:217-226`). 🟢
- **Execução fora de bloco atômico em `agendar_sincronizacao_arquivo`:** Caso `transaction.on_commit` lance exceção (ex.: em backends/mocks sem suporte a `on_commit`), o bloco `except Exception:` executa `_disparar()` imediatamente (`backend/apps/core/storage/sync.py:133-137`). 🟢
- **Arquivo local ausente na thread de sync:** `_executar_sincronizacao_em_thread` marca `status=ERRO`, registra `ultimo_erro` com o caminho ausente e encerra sem subir exceção (`storage/sync.py:30-34`). 🟢
- **Interceptação de `DjangoValidationError` no DRF:** `custom_exception_handler` traduz `ValidationError` do Django (com `message_dict`, `messages` ou `str(exc)`) para HTTP `400 Bad Request` (`exceptions.py:13-20`). 🟢
- **Conversão de erro inesperado no DRF:** Exceções não tratadas pelo handler padrão do DRF são logadas com `exc_info=True` e devolvem HTTP `500` genérico (`exceptions.py:22-26`). 🟢

## Dependências

### Módulos que consomem `apps.core` (dependências de entrada)
- **`accounts`, `clientes`, `contratos`, `pedidos`, `ciclos`, `tarefas`, `saldo`, `comunicacao`, `notificacoes`, `schedule`:** Herdam `TimeStampedModel` (`models.py`), usam `permissions.py` (`IsEmpresaAdmin`, `IsEmpresaUser`, `IsClienteGerente`), `utils.py` (`get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256`), `validators.py` (`validar_arquivo_anexo`, `validar_cnpj`, `validar_imagem_branding`) e `storage/*` (`caminho_anexo_pedido`, `caminho_anexo_comentario`, `agendar_sincronizacao_arquivo`, `agendar_expurgo_arquivo_drive`, `GoogleDriveStorageService`). 🟢
- **`contratos` (`forensic_service.py`, `pdf_service.py`, `email_service.py`):** Consomem `canonical_json.py` (RFC 8785 / `calculate_current_hash`), `ConfiguracaoBranding.get_instancia()` e `agendar_sincronizacao_arquivo` (para espelhamento de `ExtratoOficialGerado`). 🟢
- **`config` (`settings.py`, `urls.py`):** Registra `apps.core` em `INSTALLED_APPS`, define `EXCEPTION_HANDLER = "apps.core.exceptions.custom_exception_handler"` e inclui `apps.core.urls` em `/api/v1/`. 🟢
- **`frontend` (`BrandingContext`, `ConfiguracoesBrandingPage`, `DocumentacaoStoragePage`, `Header.tsx`):** Consomem `/api/v1/branding/` e `/api/v1/admin/branding/`. 🟢

### Dependências de saída de `apps.core`
- **`clientes` (`clientes.Cliente`):** FK `RegistroSincronizacaoDrive.cliente` (`models.py:23-30`) e uso nos métodos de pasta/compartilhamento do Drive + `gerenciar_storage_drive`. 🟢
- **`contratos`, `pedidos`, `comunicacao`, `accounts`, `ciclos`, `tarefas`, `saldo`, `notificacoes`:** Importados pelos management commands `audit_seal_daily`, `audit_verify_integrity`, `sincronizar_storage_drive` e `seed_demo_data`. 🟢
- **`tools/mail-server/dev_mail_server.py`:** Importado em tempo de execução por `run_mail_server.py:8-12`. 🟢
- **Bibliotecas externas:** `Django`, `djangorestframework`, `Pillow` (`PIL.Image`), `requests`, `google-auth` (`google.oauth2.service_account`), `python-dotenv`. 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Armazenamento Local-First na VPS com espelhamento assíncrono em thread pós-commit (`ADR-015`) | `storage/sync.py:14-139`, `storage/paths.py:19-55` | 🟢 |
| Autorização OAuth 2.0 com Refresh Token (5 TB) prioritária sobre Service Account + fallback simulação (`ADR-019`) | `storage/google_drive_service.py:62-162`, `autorizar_google_drive.py:62-226` | 🟢 |
| Singleton `ConfiguracaoBranding` (`id=1`) com cache de 1h, bloqueio de `delete()` e fallback em memória (`ADR-017`) | `models.py:66-227`, `migrations/0002_configuracaobranding.py:8-25` | 🟢 |
| Padronização de JSON Canônico RFC 8785 (`Decimal` 2 casas, ISO 8601, ordenação alfabética) para integridade pericial (`ADR-011`) | `canonical_json.py:12-80` | 🟢 |
| Validação de imagens de branding com teto de `5 MB` e `Image.verify()` via Pillow (`ADR-017` Emenda E001) | `validators.py:106-144` | 🟢 |
| Tradução global de `DjangoValidationError` para HTTP 400 e ocultação de stacktrace em HTTP 500 | `exceptions.py:9-28`, `config/settings.py:196` | 🟢 |
| Isolamento de dados públicos vs. fiscais/jurídicos em serializers distintos de Branding | `serializers.py:7-128`, `views.py:9-54` | 🟢 |

## Estado Interno
- **Tabela `shm_registro_sincronizacao_drive` (`RegistroSincronizacaoDrive`, `models.py:21-63`):**
  - Chave primária `id` (`UUIDField`), FK opcional `cliente` (`clientes.Cliente`, `CASCADE`, `related_name="arquivos_drive"`).
  - Rastreamento: `origem_modelo` (`CharField(100)`, indexado), `origem_id` (`CharField(100)`, indexado), `caminho_local` (`CharField(500)`), `nome_arquivo` (`CharField(255)`), `tamanho_bytes` (`BigIntegerField`), `hash_sha256` (`CharField(64)`, indexado).
  - Metadados Drive: `gdrive_file_id` (`CharField(128)`, indexado), `gdrive_web_view_link` (`URLField(500)`).
  - Máquina de estados (`status`, indexado): `pendente` → `sincronizando` → `sincronizado` | `erro`; exclusão → `excluido`, além de `tentativas`, `ultimo_erro` e `sincronizado_em`.
  - Índices compostos: `(origem_modelo, origem_id)` e `(status, tentativas)`.
- **Tabela `shm_configuracao_branding` (`ConfiguracaoBranding`, `models.py:66-170`):**
  - Singleton `id=1` (`BigAutoField`, default `1`).
  - Campos institucionais e fiscais: `razao_social`, `nome_fantasia`, `cnpj`, `logotipo` (`branding/logos/`), `telefone_suporte`, `email_suporte`, `url_shm`, `slogan`, `endereco_completo`, `cor_primaria_hex` (default `#4F46E5`), `mensagem_rodape_relatorio`.
  - Chancela jurídica: `representante_nome_completo`, `representante_cargo`, `representante_documento`, `representante_assinatura` (`branding/assinaturas/`).
  - Auditoria: `atualizado_por` (`AUTH_USER_MODEL`, `SET_NULL`), `criado_em`, `atualizado_em`.
- **Cache em memória (`django.core.cache`):** Chave `"shm_configuracao_branding"` com TTL de `3600` segundos, invalidada no `ConfiguracaoBranding.save()` (`models.py:189-190, 203-216`). 🟢
- **Estado em instância (`GoogleDriveStorageService`):** `self.root_folder_name` e `self._cached_root_folder_id` inicializado a partir de `GOOGLE_DRIVE_ROOT_FOLDER_ID` e cacheado na instância após `obter_ou_criar_pasta_raiz()` (`google_drive_service.py:19-21, 209-232`). 🟢

## Observabilidade
- **`apps.core.exceptions` (`exceptions.py:7, 22`):** `logger.error(f"Unhandled Exception: {exc}", exc_info=True)` para exceções HTTP 500 não tratadas pelo DRF. 🟢
- **`apps.core.storage.sync` (`sync.py:12, 74, 79, 82, 157, 159`):** Logs `info` em upload/expurgo concluídos e `warning`/`exception` em falhas de upload, expurgo ou worker em thread. 🟢
- **`apps.core.storage.google_drive_service` (`google_drive_service.py:9, 116-118, 142, 234, 294-296, 330, 357-360, 378-380, 406, 535, 555`):** Logs de renovação OAuth, Service Account, criação de pastas, permissões, upload e exclusão; `testar_conexao()` calcula e retorna `latencia_ms` em milissegundos (`google_drive_service.py:151-199`). 🟢
- **Saídas estruturadas CLI:** Os 7 management commands emitem relatórios detalhados em `self.stdout` usando `self.style.SUCCESS`, `WARNING`, `ERROR`, `NOTICE` e `MIGRATE_HEADING`. 🟢

## Riscos e Lacunas
- 🟢 **`EC-CORE-01` (`questions.md#pergunta-5.1`, 2026-12-16):** Corrigir `core/permissions.py` para *fail-closed* (parênteses explícitos em `IsEmpresaUser`, incluir `is_superuser`, e `return False` em `IsClienteGerente.has_object_permission` quando ausente `pedido`/`cliente_id`).
- 🟢 **`EC-CORE-02` (`questions.md#pergunta-19.1`, 2026-12-16):** Adotar cache compartilhado (Redis) e validação hex para `ConfiguracaoBranding` em ambiente multi-worker.
- 🟢 **`EC-CORE-03` (`questions.md#pergunta-18.3`, 2026-12-16):** Sanitizar uploads `.svg` contra XSS (ou remover da whitelist) e validar MIME/magic bytes reais.
- 🟢 **`EC-CORE-04` (`questions.md#pergunta-18.2`, 2026-12-16):** Migrar threads daemon do Storage Híbrido para fila durável / job de recuperação para registros presos em `SINCRONIZANDO` e unificar `calcular_hash_sha256` *(sub-itens técnicos complementares como `UniqueConstraint` e `on_commit` no expurgo preservados como melhorias recomendadas 🟡)*.
- 🟢 **`EC-CORE-05` (`questions.md#pergunta-19.1`, 2026-12-16):** Remover import de `unittest.mock.MagicMock` em produção, implementar cache de `access_token` OAuth2 e parametrizar o e-mail corporativo padrão *(sub-itens como escape de aspas em `q` e troca atômica preservados como 🟡)*.
- 🟢 **`EC-CORE-06` (`questions.md#pergunta-18.2, 19.1`, 2026-12-16):** Adicionar trava de ambiente em `seed_demo_data`, padronizar versão `2.6.0` (vs `2.3.0` em `SPECTACULAR_SETTINGS`) e incluir `ExtratoOficialGerado` / `ContratoDocumento` no backfill de `sincronizar_storage_drive`.
- 🟢 **`EC-CORE-07` (`questions.md#pergunta-19.1`, 2026-12-16):** Definir política de `HTTP_X_FORWARDED_FOR` confiável e exibição controlada de erros em `DEBUG=True` no `custom_exception_handler`.
- 🟡 **`EC-CORE-08`:** Invariantes de `canonical_json.py` (`Decimal` com `:.2f`, `datetime.isoformat()` e assimetria `{}` → `EMPTY_PAYLOAD_HASH`) exigem paridade estrita com verificadores offline.
