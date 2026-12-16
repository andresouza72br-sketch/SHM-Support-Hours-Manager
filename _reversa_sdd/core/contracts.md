# Módulo `core` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL HTTP:** `/api/v1/` (`backend/config/urls.py:45`, `backend/apps/core/urls.py:4-7`). 🟢
- **Autenticação e Permissões:**
  - `GET /api/v1/branding/` é público (`AllowAny`, `views.py:14`). 🟢
  - `/api/v1/admin/branding/` exige JWT/Session autenticado + `IsEmpresaAdmin` (`role == "EMPRESA_ADMIN"` ou `is_superuser` ou `is_staff`, `views.py:27`, `permissions.py:3-8`). 🟢
- **Parsers aceitos em `/api/v1/admin/branding/`:** `MultiPartParser`, `FormParser`, `JSONParser` (`views.py:28`). 🟢
- **Handler Global de Erros DRF:** `apps.core.exceptions.custom_exception_handler` (`settings.py:196`, `exceptions.py:9-28`):
  - `django.core.exceptions.ValidationError` → HTTP `400 Bad Request` (`message_dict`, `{"detail": messages}` ou `{"detail": str(exc)}`). 🟢
  - Exceção não tratada → HTTP `500 Internal Server Error` com `{"detail": "Ocorreu um erro interno no servidor."}`. 🟢
- **Mídia local:** Arquivos salvos sob `MEDIA_ROOT` (`branding/logos/`, `branding/assinaturas/`, `clientes/{cliente_id}/...`) e servidos em `MEDIA_URL` quando `DEBUG=True` (`config/urls.py:48-49`). 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/branding/`
Retorna os metadados públicos de identidade visual da prestadora para renderização na tela de login, cabeçalho e portais públicos (`BrandingPublicoView`, `views.py:9-19`, `serializers.py:7-30`). 🟢

- **Permissão:** `AllowAny`. 🟢
- **Response `200 OK`:**
  ```json
  {
    "nome_fantasia": "SHM Tecnologia",
    "slogan": "Suporte Sob Medida e Gestão de Horas",
    "logotipo_url": "http://localhost:8001/media/branding/logos/logo.png",
    "telefone_suporte": "(11) 3000-0000",
    "email_suporte": "suporte@shm.com.br",
    "url_shm": "https://shm.empresa.com.br",
    "cor_primaria_hex": "#4F46E5"
  }
  ```
  *(Se não houver logotipo cadastrado, `logotipo_url` é `null`.)* 🟢

### 2.2 `GET /api/v1/admin/branding/`
Retorna o registro completo de configuração institucional, fiscal e chancela do representante legal (`BrandingAdminView.get`, `views.py:30-33`, `serializers.py:33-114`). 🟢

- **Permissão:** `IsEmpresaAdmin`. 🟢
- **Response `200 OK`:**
  ```json
  {
    "id": 1,
    "razao_social": "SHM Tecnologia e Gestão de Contratos Ltda.",
    "nome_fantasia": "SHM Tecnologia",
    "cnpj": "12345678000195",
    "logotipo_url": "http://localhost:8001/media/branding/logos/logo.png",
    "telefone_suporte": "(11) 3000-0000",
    "email_suporte": "suporte@shm.com.br",
    "url_shm": "https://shm.empresa.com.br",
    "slogan": "Suporte Sob Medida e Gestão de Horas",
    "endereco_completo": "Av. Paulista, 1000 - São Paulo/SP",
    "representante_nome_completo": "Carlos Diretor",
    "representante_cargo": "Responsável Técnico",
    "representante_documento": "CPF 000.000.000-00",
    "representante_assinatura_url": "http://localhost:8001/media/branding/assinaturas/rubrica.png",
    "mensagem_rodape_relatorio": "Documento emitido eletronicamente com validação de integridade criptográfica.",
    "cor_primaria_hex": "#4F46E5",
    "atualizado_em": "2026-12-15T18:00:00-03:00",
    "atualizado_por": 1,
    "atualizado_por_nome": "Carlos Diretor"
  }
  ```
- **Erros:** `401 Unauthorized` (sem token), `403 Forbidden` (técnico ou usuário de cliente). 🟢

### 2.3 `PUT` / `PATCH` / `POST /api/v1/admin/branding/`
Atualiza o singleton `id=1` de `ConfiguracaoBranding` e invalida o cache `shm_configuracao_branding` (`BrandingAdminView`, `views.py:35-54`, `serializers.py:33-128`). 🟢

- **Permissão:** `IsEmpresaAdmin`. 🟢
- **Semântica dos métodos:** `PUT` executa `partial=False`; `PATCH` e `POST` executam `partial=True` (`views.py:35-42`). 🟢
- **Campos de Entrada (JSON ou `multipart/form-data`):**
  - Texto/URL: `razao_social` (max 200), `nome_fantasia` (max 150), `cnpj` (max 20, validado por `validar_cnpj` se preenchido), `telefone_suporte` (max 25), `email_suporte`, `url_shm` (URL válida, max 255), `slogan` (max 255), `endereco_completo` (max 300), `representante_nome_completo` (max 150), `representante_cargo` (max 100), `representante_documento` (max 50), `mensagem_rodape_relatorio`, `cor_primaria_hex` (max 7). 🟢
  - Arquivos (`write_only`, máx. `5 MB`, `{png, jpg, jpeg, webp, svg}`, Pillow `Image.verify()`): `logotipo`, `representante_assinatura`. 🟢
  - Flags de remoção (`write_only`, `bool`, default `false`): `remover_logotipo`, `remover_assinatura` (chamam `.delete(save=False)` e zeram o campo antes do `super().update()`, `serializers.py:84-96`). 🟢
- **Response `200 OK`:** Mesmo payload de `GET /api/v1/admin/branding/` com `atualizado_por` preenchido com `request.user`. 🟢
- **Erros `400 Bad Request`:** CNPJ com tamanho != 14 / dígitos repetidos / DV inválido; imagem com extensão fora de `{png, jpg, jpeg, webp, svg}`, tamanho `> 5 MB` ou arquivo rasterizado corrompido. 🟢

### 2.4 `GET /api/v1/status/` *(Endpoint de Health Check Global em `config/urls.py:10-24`)*
- **Permissão:** Pública (sem autenticação configurada na view `status_view`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "status": "ok",
    "service": "SHM 2.6 Branding",
    "version": "2.6.0",
    "release": "2.6 Branding — Support Hours Manager",
    "sessao": "Release 2.6 Branding — Branding Corporativo Singleton, Extrato Oficial PDF Dual-Engine, Storage Híbrido Drive & Auditoria Forense",
    "regras_envio": "E-mails de aprovação/aceite restritos exclusivamente ao CLIENTE_GERENTE",
    "avisos_empresa": "Gerente e Técnicos avisados na aprovação do orçamento e concessão do aceite",
    "timestamp": "2026-12-16T01:15:00.000000-03:00"
  }
  ```

---

## 3. Contratos Internos Python (`apps.core`)

### 3.1 `apps.core.canonical_json` (`canonical_json.py:1-80`)
- **`GENESIS_HASH`:** `"0" * 64` (64 zeros). 🟢
- **`EMPTY_PAYLOAD_HASH`:** `hashlib.sha256(b"").hexdigest()` (`"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"`). 🟢
- **`canonical_json_dumps(data: Any) -> str`:** Retorna `"{}"` se `data is None or data == {}`; caso contrário normaliza `dict` (chaves ordenadas), `list`/`tuple`, `Decimal` (`f"{val:.2f}"`), `datetime`/`date` (`.isoformat()`), `uuid.UUID` (`str(val)`) e serializa com `json.dumps(..., ensure_ascii=False, sort_keys=True, separators=(",", ":"))`. 🟢
- **`canonical_json_bytes(data: Any) -> bytes`:** `canonical_json_dumps(data).encode("utf-8")`. 🟢
- **`sha256_canonical_json(data: Any) -> str`:** Retorna `EMPTY_PAYLOAD_HASH` quando `data in (None, {}, "")`; caso contrário `hashlib.sha256(canonical_json_bytes(data)).hexdigest()`. 🟢
- **`calculate_current_hash(previous_hash, sequencia, timestamp_iso, usuario_id, tipo_evento, payload_hash) -> str`:** `sha256(f"{previous_hash or GENESIS_HASH}|{sequencia}|{timestamp_iso}|{str(usuario_id) if usuario_id is not None else ''}|{tipo_evento}|{payload_hash}".encode("utf-8"))`. 🟢

### 3.2 `apps.core.permissions` (`permissions.py:1-39`)
| Classe | `has_permission(request, view)` | `has_object_permission(request, view, obj)` |
|--------|----------------------------------|---------------------------------------------|
| `IsEmpresaAdmin` | Autenticado e (`role == "EMPRESA_ADMIN"` or `is_superuser` or `is_staff`) | Herdado (`True`) |
| `IsEmpresaUser` | `(autenticado and role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")) or is_staff` *(ver `EC-CORE-01`)* | Herdado (`True`) |
| `IsClienteGerente` | Autenticado e (`role == "CLIENTE_GERENTE"` or `is_superuser`) | `True` se `is_superuser`; se `CLIENTE_GERENTE`, compara `user.cliente_id == pedido.cliente_id` (ou `True` se objeto não tiver `pedido` nem `cliente_id`, ver `EC-CORE-01`) |
| `IsClienteUser` | Autenticado e `role in ("CLIENTE_GERENTE", "CLIENTE_ANALISTA")` | Herdado (`True`) |

### 3.3 `apps.core.validators` (`validators.py:1-145`)
- **`TAMANHO_MAXIMO_ANEXO_BYTES`:** `25 * 1024 * 1024` (`25 MB`). 🟢
- **`EXTENSOES_PERMITIDAS`:** `{"pdf", "docx", "doc", "xlsx", "xls", "csv", "txt", "odt", "ods", "rtf", "png", "jpg", "jpeg", "webp", "gif", "svg", "mp3", "wav", "ogg", "m4a", "zip", "rar", "7z", "tar", "gz"}`. 🟢
- **`EXTENSOES_PROIBIDAS`:** `{"exe", "bat", "cmd", "sh", "bin", "com", "scr", "vbs", "js", "msi", "jar", "apk", "app", "pif"}`. 🟢
- **`TAMANHO_MAXIMO_IMAGEM_BRANDING_BYTES`:** `5 * 1024 * 1024` (`5 MB`); **`EXTENSOES_IMAGEM_BRANDING`:** `{"png", "jpg", "jpeg", "webp", "svg"}`. 🟢
- Todas as funções de validação lançam `django.core.exceptions.ValidationError` em erro; `validar_cnpj(valor)` retorna dígitos limpos (`str` de 14 dígitos ou `""`). 🟢

### 3.4 `apps.core.utils` (`utils.py:1-81`)
- **`get_client_ip(request) -> str`:** Primeiro item de `HTTP_X_FORWARDED_FOR` ou `REMOTE_ADDR`, ou `""`. 🟢
- **`get_client_user_agent(request) -> str`:** `HTTP_USER_AGENT` ou `""`. 🟢
- **`calcular_hash_sha256(arquivo_ou_caminho) -> str`:** Aceita `bytes`/`bytearray`, caminho `str`, objetos com `.chunks(chunk_size=65536)` ou `.read(65536)`, preservando ponteiro do stream. 🟢

### 3.5 `apps.core.storage` (`storage/__init__.py`, `paths.py`, `sync.py`, `google_drive_service.py`)
- **`caminho_anexo_pedido(instance, filename) -> str`:** `clientes/{cliente_id|geral}/pedidos/{pedido_id|avulso}/{YYYY}/{nome_sanitizado}`. 🟢
- **`caminho_anexo_comentario(instance, filename) -> str`:** `clientes/{cliente_id|geral}/ciclos/{ciclo_id|geral}/{YYYY}/{nome_sanitizado}`. 🟢
- **`agendar_sincronizacao_arquivo(origem_modelo, origem_id, caminho_local, nome_arquivo, tamanho_bytes=0, hash_sha256="", cliente=None) -> RegistroSincronizacaoDrive`:** Cria/atualiza `RegistroSincronizacaoDrive` e dispara thread pós-commit. 🟢
- **`agendar_expurgo_arquivo_drive(gdrive_file_id: Optional[str]) -> None`:** Exclui no Drive em thread daemon e marca `StatusSincronizacaoDrive.EXCLUIDO`. 🟢
- **`GoogleDriveStorageService` (retornos de contrato):**
  - `testar_conexao() -> Dict`: `{"sucesso": bool, "status_conexao": "conectado"|"mock_desenvolvimento"|"erro", "modo": "ativo"|"simulacao"|"erro", "latencia_ms": int, "service_account_email": str|None, ...}`. 🟢
  - `obter_ou_criar_pasta_cliente(cliente) -> Dict[str, str]`: `{"folder_id": str, "folder_url": str}`. 🟢
  - `compartilhar_pasta_com_cliente(folder_id, email_cliente) -> Dict`: `{"sucesso": bool, ...}`. 🟢
  - `revogar_permissao_por_email(folder_id, email_alvo) -> Dict`: `{"sucesso": bool, "removidos": list[str], ...}`. 🟢
  - `trocar_email_compartilhamento(cliente, novo_email) -> Dict`: `{"sucesso": bool, "email_anterior": str|None, "email_novo": str, "folder_id": str, "folder_url": str, "permissoes_revogadas": list, "shared_at": str}` ou `{"sucesso": False, "erro": str}`. 🟢
  - `upload_arquivo(caminho_local_ou_bytes, nome_arquivo, parent_folder_id, content_type=None) -> Dict`: `{"sucesso": True, "file_id": str, "web_view_link": str}` ou `{"sucesso": False, "erro": str}`. 🟢
  - `excluir_arquivo(file_id) -> bool`: `True` em HTTP `200`/`204`/`404` ou simulação; `False` em erro. 🟢

---

## 4. Contratos de Integração Externa (Google OAuth2 & Drive API v3)
- **OAuth 2.0 Token Endpoint:** `POST https://oauth2.googleapis.com/token` (grant `refresh_token` em `google_drive_service.py:97-106`, timeout `10s`; grant `authorization_code` em `autorizar_google_drive.py:151-161`, timeout `15s`). Escopos: `https://www.googleapis.com/auth/drive` e `https://www.googleapis.com/auth/drive.file` (`google_drive_service.py:14-17`). 🟢
- **Drive API v3 (`https://www.googleapis.com/drive/v3`):**
  - `GET /about?fields=user,storageQuota` (timeout `8s`). 🟢
  - `GET /files?q=...&fields=files(id,name)` (timeout `8s`/`10s`). 🟢
  - `POST /files?fields=id,name[,webViewLink]` (criação de pastas, timeout `8s`/`10s`). 🟢
  - `POST /files/{folder_id}/permissions?sendNotificationEmail=false` (`role="reader"`, `type="user"`, `emailAddress`, timeout `8s`). 🟢
  - `GET /files/{folder_id}/permissions?fields=permissions(id,type,role,emailAddress,displayName)` (timeout `8s`). 🟢
  - `DELETE /files/{folder_id}/permissions/{perm_id}` e `DELETE /files/{file_id}` (timeout `8s`/`10s`). 🟢
- **Drive Upload API v3 (`https://www.googleapis.com/upload/drive/v3`):**
  - `POST /files?uploadType=multipart&fields=id,name,webViewLink` (partes `data` JSON + `file`, timeout `25s`). 🟢

---

## 5. Contratos de CLI (`python manage.py <comando>`)

| Comando | Flags / Argumentos | Comportamento e Saída | Origem |
|---------|--------------------|-----------------------|--------|
| `audit_seal_daily` | `--data AAAA-MM-DD`, `--particao <nome>` | Lavra selos diários via `ForensicAuditService.selar_particao_diaria`; lança `CommandError` se `--data` inválida | `audit_seal_daily.py:12-70` 🟢 |
| `audit_verify_integrity` | `--particao <nome>`, `--contrato-id <int>` | Verifica cadeias `ForensicAuditLog`; lança `CommandError` se qualquer partição estiver rompida | `audit_verify_integrity.py:11-82` 🟢 |
| `autorizar_google_drive` | `--porta <int>` (default `8080`) | Abre servidor OAuth2 local (`timeout=120s`), grava `GOOGLE_DRIVE_REFRESH_TOKEN` no `.env` e testa conexão | `autorizar_google_drive.py:65-226` 🟢 |
| `gerenciar_storage_drive` | `--diagnostico`, `--auditar-permissoes`, `--trocar-email-cliente`, `--cliente-id <int>`, `--novo-email <str>` | Diagnóstico de cota/pastas, auditoria de permissões no Drive ou rotação de e-mail por cliente | `gerenciar_storage_drive.py:10-174` 🟢 |
| `sincronizar_storage_drive` | `--cliente-id <int>`, `--forcar`, `--apenas-erros` | Inventaria `AnexoPedido` e `AnexoComentario` existentes em `MEDIA_ROOT` e executa `_executar_sincronizacao_em_thread` de forma síncrona | `sincronizar_storage_drive.py:12-128` 🟢 |
| `run_mail_server` | — | Executa `tools/mail-server/dev_mail_server.py` (SMTP `:1025`, Web `:8025`) | `run_mail_server.py:15-22` 🟢 |
| `seed_demo_data` | — | Popula usuários, 3 clientes, contratos, pedidos, ciclos, tarefas, comentários, notificações e configs de notificação | `seed_demo_data.py:25-606` 🟢 |
