# Mapeamento do Legado — Módulo `core`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/core/models.py` | 1–265 | `TimeStampedModel` (L5–10), `StatusSincronizacaoDrive` (L13–18), `RegistroSincronizacaoDrive` (L21–63), `ConfiguracaoBranding` (L66–265: `clean` L174–184, `save` L186–190, `delete` L192–194, `get_instancia` L196–227, `obter_logo_base64` L229–246, `obter_assinatura_base64` L248–265) |
| `backend/apps/core/canonical_json.py` | 1–80 | `GENESIS_HASH` (L8), `EMPTY_PAYLOAD_HASH` (L9), `_normalize_canonical_value` (L12–27), `canonical_json_dumps` (L30–46), `canonical_json_bytes` (L49–51), `sha256_canonical_json` (L54–61), `calculate_current_hash` (L64–80) |
| `backend/apps/core/permissions.py` | 1–39 | `IsEmpresaAdmin` (L3–8), `IsEmpresaUser` (L10–15), `IsClienteGerente` (L17–32), `IsClienteUser` (L34–39) |
| `backend/apps/core/validators.py` | 1–145 | `TAMANHO_MAXIMO_ANEXO_BYTES` (L5), `EXTENSOES_PERMITIDAS` (L9–18), `EXTENSOES_PROIBIDAS` (L21–23), `extrair_extensao` (L26–31), `validar_arquivo_anexo` (L34–62), `validar_cnpj` (L65–103), `TAMANHO_MAXIMO_IMAGEM_BRANDING_BYTES` (L106), `validar_imagem_branding` (L110–144) |
| `backend/apps/core/utils.py` | 1–81 | `get_client_ip` (L1–12), `get_client_user_agent` (L14–20), `calcular_hash_sha256` (L23–80) |
| `backend/apps/core/exceptions.py` | 1–28 | `custom_exception_handler` (L9–28) |
| `backend/apps/core/serializers.py` | 1–128 | `BrandingPublicoSerializer` (L7–30), `ConfiguracaoBrandingAdminSerializer` (L33–128) |
| `backend/apps/core/views.py` | 1–54 | `BrandingPublicoView` (L9–19), `BrandingAdminView` (L22–54) |
| `backend/apps/core/urls.py` | 1–7 | Rotas `branding/` e `admin/branding/` |
| `backend/apps/core/apps.py` | 1–5 | `CoreConfig` (`apps.core`) |
| `backend/apps/core/storage/__init__.py` | 1–23 | Reexportações públicas do submódulo `storage` |
| `backend/apps/core/storage/paths.py` | 1–85 | `sanitizar_nome_arquivo` (L7–16), `caminho_anexo_pedido` (L19–34), `caminho_anexo_comentario` (L37–55), `calcular_hash_sha256` (L58–85) |
| `backend/apps/core/storage/google_drive_service.py` | 1–556 | `GoogleDriveStorageService` (`__init__` L19–21, `_resolver_caminho_service_account` L24–43, `obter_service_account_email` L45–60, `_tem_credenciais_configuradas` L62–70, `_obter_sessao_autenticada` L72–144, `testar_conexao` L146–199, `obter_ou_criar_pasta_raiz` L201–236, `obter_ou_criar_pasta_cliente` L238–301, `obter_ou_criar_subpasta` L303–332, `compartilhar_pasta_com_cliente` L334–361, `listar_permissoes` L363–382, `revogar_permissao_por_email` L384–415, `trocar_email_compartilhamento` L417–465, `upload_arquivo` L467–536, `excluir_arquivo` L538–556) |
| `backend/apps/core/storage/sync.py` | 1–162 | `_executar_sincronizacao_em_thread` (L14–90), `agendar_sincronizacao_arquivo` (L93–139), `agendar_expurgo_arquivo_drive` (L142–162) |
| `backend/apps/core/management/commands/audit_seal_daily.py` | 1–70 | `Command` de fechamento diário pericial (`--data`, `--particao`) |
| `backend/apps/core/management/commands/audit_verify_integrity.py` | 1–82 | `Command` de auditoria matemática de hash chaining (`--particao`, `--contrato-id`) |
| `backend/apps/core/management/commands/autorizar_google_drive.py` | 1–226 | `OAuthCallbackHandler` (L10–59), `Command` de autorização OAuth2 5 TB (`--porta`) |
| `backend/apps/core/management/commands/gerenciar_storage_drive.py` | 1–174 | `Command` de diagnóstico, auditoria de permissões e rotação de e-mail Drive |
| `backend/apps/core/management/commands/sincronizar_storage_drive.py` | 1–128 | `Command` de varredura e espelhamento síncrono de `AnexoPedido` e `AnexoComentario` |
| `backend/apps/core/management/commands/run_mail_server.py` | 1–22 | `Command` wrapper para `tools/mail-server/dev_mail_server.py` |
| `backend/apps/core/management/commands/seed_demo_data.py` | 1–606 | `Command` de seed completo de demonstração |
| `backend/apps/core/migrations/0001_initial.py` | 1–43 | Criação de `RegistroSincronizacaoDrive` e índices |
| `backend/apps/core/migrations/0002_configuracaobranding.py` | 1–66 | Criação de `ConfiguracaoBranding` e `criar_branding_padrao` via `RunPython` |
