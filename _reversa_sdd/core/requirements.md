# Módulo `core` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `core` (`backend/apps/core/`) constitui a camada transversal de infraestrutura, segurança, integridade criptográfica, governança documental e identidade visual do **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`, `config/urls.py:13-16`) (`ADR-011`, `ADR-015`, `ADR-017`, `ADR-019`). 🟢  
Ele fornece a classe abstrata `TimeStampedModel`, permissões RBAC globais (`permissions.py`), serialização canônica RFC 8785 e encadeamento de hashes (`canonical_json.py`), validadores de anexos (25 MB), CNPJ (RFB) e imagens de branding (5 MB + Pillow), utilitários forenses (`get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256`), tratamento padronizado de exceções DRF (`custom_exception_handler`), o Singleton de Branding Corporativo (`ConfiguracaoBranding` e endpoints `/api/v1/branding/` e `/api/v1/admin/branding/`), o subsistema de Storage Híbrido Local-First VPS + Google Drive (`RegistroSincronizacaoDrive`, `GoogleDriveStorageService`, `paths.py`, `sync.py`) e 7 comandos CLI de auditoria pericial, armazenamento em nuvem e operação. 🟢

## Responsabilidades
- Prover modelos base e persistência transversal em `backend/apps/core/models.py:1-265`: `TimeStampedModel` (`criado_em`, `atualizado_em`), `StatusSincronizacaoDrive` (`pendente`, `sincronizando`, `sincronizado`, `erro`, `excluido`), `RegistroSincronizacaoDrive` (`shm_registro_sincronizacao_drive`, UUID PK) e `ConfiguracaoBranding` (`shm_configuracao_branding`, singleton `id=1` com cache e conversão Base64 para PDF). 🟢
- Garantir serialização determinística RFC 8785 (JCS) e encadeamento criptográfico SHA-256 em `backend/apps/core/canonical_json.py:1-80` (`GENESIS_HASH`, `EMPTY_PAYLOAD_HASH`, `canonical_json_dumps`, `canonical_json_bytes`, `sha256_canonical_json`, `calculate_current_hash`), consumido pela trilha forense `ForensicAuditService` (`backend/apps/contratos/forensic_service.py:11`). 🟢
- Definir classes de permissão DRF reutilizáveis em `backend/apps/core/permissions.py:1-39`: `IsEmpresaAdmin`, `IsEmpresaUser`, `IsClienteGerente` (com `has_object_permission`) e `IsClienteUser`. 🟢
- Validar uploads e documentos fiscais em `backend/apps/core/validators.py:1-145`: `validar_arquivo_anexo` (teto de 25 MB, lista de bloqueio `EXTENSOES_PROIBIDAS` e whitelist `EXTENSOES_PERMITIDAS`), `validar_cnpj` (14 dígitos + cálculo dos dígitos verificadores da Receita Federal) e `validar_imagem_branding` (teto de 5 MB, `{png, jpg, jpeg, webp, svg}` e verificação via `PIL.Image.verify()`). 🟢
- Fornecer helpers HTTP/criptográficos e handler global de exceções DRF em `backend/apps/core/utils.py:1-81` (`get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256`) e `backend/apps/core/exceptions.py:1-28` (`custom_exception_handler`). 🟢
- Expor a API REST de identidade visual corporativa em `backend/apps/core/serializers.py:1-128`, `backend/apps/core/views.py:1-54` e `backend/apps/core/urls.py:1-7`: consulta pública (`GET /api/v1/branding/`) e gestão administrativa (`GET/PUT/PATCH/POST /api/v1/admin/branding/`). 🟢
- Orquestrar o Storage Híbrido Local-First com espelhamento assíncrono no Google Drive em `backend/apps/core/storage/`: `paths.py:1-85` (sanitização e caminhos determinísticos por cliente/pedido/ciclo/ano), `google_drive_service.py:1-556` (OAuth 2.0 5 TB + fallback Service Account + modo simulação, pastas, permissões `reader`, rotação de e-mail, upload multipart e exclusão) e `sync.py:1-162` (enfileiramento via `transaction.on_commit` + worker em `threading.Thread` daemon e expurgo assíncrono). 🟢
- Disponibilizar 7 comandos CLI Django em `backend/apps/core/management/commands/`: `audit_seal_daily` (selo pericial diário), `audit_verify_integrity` (verificação matemática de hash chaining), `autorizar_google_drive` (fluxo OAuth2 local), `gerenciar_storage_drive` (diagnóstico, auditoria de permissões e troca de e-mail), `sincronizar_storage_drive` (varredura e backfill de anexos), `run_mail_server` (SMTP/web local para dev) e `seed_demo_data` (carga inicial de demonstração). 🟢

## Regras de Negócio
- **RN-CORE-01 — Singleton Institucional de Branding (`ConfiguracaoBranding`):** A tabela `shm_configuracao_branding` mantém exatamente 1 registro (`id=1`, criado inicialmente pela migration `0002_configuracaobranding.py:8-25` ou sob demanda por `ConfiguracaoBranding.get_instancia()`, `models.py:186-227`). `save()` força `self.id = 1` e invalida a chave de cache `"shm_configuracao_branding"`; `delete()` é no-op para impedir exclusão; caso o banco esteja indisponível (ex.: durante migrations), `get_instancia()` retorna instância padrão em memória (`models.py:217-226`). 🟢
- **RN-CORE-02 — Princípio da Não-Retroatividade Forense do Branding (`ADR-017`):** Atualizações em `ConfiguracaoBranding` passam a valer para novas emissões de extratos PDF (`ExtratoPdfService`), e-mails (`EmailService`) e cabeçalho da SPA, preservando inalterados documentos PDF históricos já arquivados e seus hashes SHA-256 (`models.py:66-265`, `views.py:22-54`, `_reversa_sdd/adrs/017-branding-corporativo-singleton-e-validacao-5mb.md:16`). 🟢
- **RN-CORE-03 — Segregação Pública vs. Administrativa de Dados de Branding:** `GET /api/v1/branding/` (`AllowAny`) retorna somente `nome_fantasia`, `slogan`, `logotipo_url`, `telefone_suporte`, `email_suporte`, `url_shm` e `cor_primaria_hex` (`BrandingPublicoSerializer`, `serializers.py:7-30`). Dados fiscais e jurídicos (`razao_social`, `cnpj`, `endereco_completo`, `representante_nome_completo`, `representante_cargo`, `representante_documento`, `representante_assinatura_url`, `mensagem_rodape_relatorio`, `atualizado_em`, `atualizado_por`, `atualizado_por_nome`) exigem `IsEmpresaAdmin` em `/api/v1/admin/branding/` (`views.py:22-54`). 🟢
- **RN-CORE-04 — Validação Matemática de CNPJ (Receita Federal):** `validar_cnpj()` remove caracteres não numéricos, exige exatamente 14 dígitos, rejeita sequências de dígitos repetidos (ex.: `00000000000000`) e valida ambos os dígitos verificadores módulo 11 com pesos `[5,4,3,2,9,8,7,6,5,4,3,2]` e `[6,5,4,3,2,9,8,7,6,5,4,3,2]` (`validators.py:65-103`). String vazia retorna `""` sem erro (campo `cnpj` opcional no model, `models.py:83-88`). 🟢
- **RN-CORE-05 — Validação de Mídias de Branding (Teto 5 MB + Pillow):** `validar_imagem_branding()` exige extensão em `{png, jpg, jpeg, webp, svg}`, tamanho `<= 5 MB` (`5 * 1024 * 1024` bytes) e, para imagens rasterizadas (`png`, `jpg`, `jpeg`, `webp`), executa `Image.open(arquivo)` + `img.verify()` via Pillow restaurando a posição do ponteiro do arquivo (`validators.py:106-144`). `ConfiguracaoBrandingAdminSerializer` também suporta remoção explícita das mídias via flags booleanas `remover_logotipo` e `remover_assinatura` (`serializers.py:41-42, 84-96`). 🟢
- **RN-CORE-06 — Validação de Anexos Gerais (Teto 25 MB + Whitelist/Blacklist):** `validar_arquivo_anexo()` bloqueia primeiramente extensões executáveis/perigosas em `EXTENSOES_PROIBIDAS` (`exe, bat, cmd, sh, bin, com, scr, vbs, js, msi, jar, apk, app, pif`), exige pertencimento a `EXTENSOES_PERMITIDAS` (documentos/planilhas, imagens, áudios `mp3/wav/ogg/m4a` e compactados `zip/rar/7z/tar/gz`) e limita o tamanho a `25 MB` (`25 * 1024 * 1024` bytes) (`validators.py:5-62`). 🟢
- **RN-CORE-07 — Serialização Canônica RFC 8785 e Encadeamento Criptográfico (`RN-10`):** `canonical_json_dumps()` normaliza dicionários ordenando chaves recursivamente (`sort_keys=True`), `Decimal` como string com 2 casas (`f"{val:.2f}"`), `date`/`datetime` via `.isoformat()` e `uuid.UUID` como `str`, serializando com `separators=(",", ":")` e `ensure_ascii=False` (`canonical_json.py:12-46`). Payloads `None`, `{}` ou `""` produzem `EMPTY_PAYLOAD_HASH = sha256(b"")`; caso contrário `sha256(canonical_json_bytes(data))` (`canonical_json.py:9, 54-61`). O hash do elo é `sha256(f"{previous_hash or GENESIS_HASH}|{sequencia}|{timestamp_iso}|{usuario_id_str}|{tipo_evento}|{payload_hash}")`, onde `GENESIS_HASH = "0" * 64` (`canonical_json.py:8, 64-80`). 🟢
- **RN-CORE-08 — Storage Híbrido Local-First e Caminhos Determinísticos (`ADR-015`):** Arquivos são gravados primeiramente no disco local (`MEDIA_ROOT`) usando `sanitizar_nome_arquivo()` (preservando `\w.\-_`) sob `clientes/{cliente_id}/pedidos/{pedido_id}/{ano}/{nome}` ou `clientes/{cliente_id}/ciclos/{ciclo_id}/{ano}/{nome}` (`storage/paths.py:7-55`), com cálculo de SHA-256 em blocos de 64 KB (`utils.py:23-80`, `storage/paths.py:58-85`). Após o commit da transação (`transaction.on_commit`), `agendar_sincronizacao_arquivo()` cria/atualiza `RegistroSincronizacaoDrive` (`status=PENDENTE`) e dispara thread daemon para upload no Google Drive (`storage/sync.py:14-139`). Na exclusão do anexo, `agendar_expurgo_arquivo_drive()` remove o arquivo remoto e atualiza `RegistroSincronizacaoDrive.status = EXCLUIDO` (`storage/sync.py:142-162`). 🟢
- **RN-CORE-09 — Autenticação e Isolamento de Pastas no Google Drive (`ADR-019`):** `GoogleDriveStorageService` prioriza OAuth 2.0 (`GOOGLE_DRIVE_REFRESH_TOKEN` + `client_id`/`client_secret` via env ou `backend/config/google_oauth_client.json`), faz fallback para Service Account (`GOOGLE_SERVICE_ACCOUNT_JSON` ou `GOOGLE_SERVICE_ACCOUNT_FILE`) e opera em modo simulação (`mock_*`) quando sem credenciais (`google_drive_service.py:45-144, 153-162`). Cada cliente recebe uma pasta `{cliente.id} - {identificador}` dentro da pasta raiz (`GOOGLE_DRIVE_ROOT_FOLDER`, padrão `"SHM-Storage"`), com subpastas por módulo (`pedidos`, `comunicacao`, etc.) e compartilhamento restrito `role: reader`, `type: user`, `sendNotificationEmail=false` para `email_google_drive or email_contato` (`google_drive_service.py:201-361`). A troca de e-mail revoga permissões do e-mail antigo antes de conceder acesso ao novo e atualiza `email_google_drive` e `gdrive_shared_at` (`google_drive_service.py:417-465`). 🟢
- **RN-CORE-10 — Controle de Acesso RBAC Global (`permissions.py`):** `IsEmpresaAdmin` autoriza `role == "EMPRESA_ADMIN"` ou `is_superuser` ou `is_staff`; `IsEmpresaUser` autoriza `role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO")` (observando anomalia de precedência booleana em `EC-CORE-01`); `IsClienteGerente` autoriza `role == "CLIENTE_GERENTE"` ou `is_superuser`, restringindo acesso a objeto quando há `pedido.cliente_id` ou `obj.cliente_id`; `IsClienteUser` autoriza `role in ("CLIENTE_GERENTE", "CLIENTE_ANALISTA")` (`permissions.py:3-39`). 🟢
- **RN-CORE-11 — Padronização Global de Exceções DRF:** `custom_exception_handler` intercepta exceções não tratadas pelo handler padrão do DRF: converte `django.core.exceptions.ValidationError` em resposta HTTP `400 Bad Request` (preservando `message_dict`, `messages` ou `str(exc)`) e converte qualquer outra exceção não tratada em HTTP `500 Internal Server Error` com payload `{"detail": "Ocorreu um erro interno no servidor."}`, registrando traceback em logger (`exceptions.py:9-28`, `config/settings.py:196`). 🟢
- **RN-CORE-12 — Governança Operacional e Pericial via CLI:** `audit_seal_daily` lavra o selo diário (`ForensicAuditService.selar_particao_diaria`) para uma partição ou todas até `--data`; `audit_verify_integrity` verifica matematicamente todas as partições (ou `--particao` / `--contrato-id`) falhando com `CommandError` em caso de quebra; `sincronizar_storage_drive` inventaria `AnexoPedido` e `AnexoComentario` faltantes e reprocessa pendências/erros (`--apenas-erros`, `--forcar`, `--cliente-id`) (`management/commands/*.py`). 🟢
- **RN-CORE-13 — Hardening e Requisitos-Alvo Validados (`EC-CORE-01` a `EC-CORE-08`):** Corrigir `core/permissions.py` para *fail-closed* (`questions.md#pergunta-5.1`); migrar threads daemon para fila durável / recuperação de `SINCRONIZANDO`, unificar `calcular_hash_sha256` e incluir `ExtratoOficialGerado`/`ContratoDocumento` no backfill (`questions.md#pergunta-18.2`); sanitizar `.svg` e validar MIME/magic bytes (`questions.md#pergunta-18.3`); adotar Redis + validação hex em `ConfiguracaoBranding`, remover `MagicMock`, cachear `access_token` OAuth2, parametrizar e-mail corporativo padrão, adicionar trava em `seed_demo_data`, padronizar versão `2.6.0`, validar `HTTP_X_FORWARDED_FOR` confiável e controlar erros em `DEBUG=True` (`questions.md#pergunta-19.1`). Detalhes em `_reversa_sdd/core/edge-cases.md`. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-CORE-01 | Prover modelo abstrato `TimeStampedModel` com `criado_em` (`auto_now_add`, indexado) e `atualizado_em` (`auto_now`) para todos os apps de domínio | Must | Todas as entidades que herdam `TimeStampedModel` preenchem automaticamente criação e atualização (`models.py:5-10`) 🟢 |
| RF-CORE-02 | Expor endpoint público `GET /api/v1/branding/` retornando apenas identidade visual pública sem dados fiscais/jurídicos | Must | Usuário anônimo recebe HTTP 200 com `nome_fantasia`, `slogan`, `logotipo_url`, `telefone_suporte`, `email_suporte`, `url_shm` e `cor_primaria_hex` (`views.py:9-19`, `serializers.py:7-30`) 🟢 |
| RF-CORE-03 | Expor endpoints administrativos `GET/PUT/PATCH/POST /api/v1/admin/branding/` restritos a `IsEmpresaAdmin`, com suporte a multipart, validação de CNPJ/mídia (5 MB), flags `remover_logotipo`/`remover_assinatura` e auditoria de `atualizado_por` | Must | Não-admins recebem 401/403; admin atualiza dados/imagens, invalida cache e persiste `atualizado_por` (`views.py:22-54`, `serializers.py:33-128`) 🟢 |
| RF-CORE-04 | Garantir padrão Singleton `id=1` em `ConfiguracaoBranding` com cache TTL 3600s, fallback em memória e exportação Data URI Base64 (`obter_logo_base64`, `obter_assinatura_base64`) | Must | `get_instancia()` retorna sempre `id=1`; `delete()` não remove o registro; métodos Base64 retornam `data:image/...;base64,...` ou `None` (`models.py:186-265`) 🟢 |
| RF-CORE-05 | Implementar canonicalização RFC 8785 (`canonical_json_dumps`, `canonical_json_bytes`, `sha256_canonical_json`) e encadeamento SHA-256 (`calculate_current_hash`) | Must | Dicionários com mesma informação em ordens distintas produzem hash idêntico; `Decimal` formata com 2 casas; payload vazio retorna `EMPTY_PAYLOAD_HASH` (`canonical_json.py:8-80`) 🟢 |
| RF-CORE-06 | Validar anexos gerais (`<= 25 MB`, blacklist `EXTENSOES_PROIBIDAS`, whitelist `EXTENSOES_PERMITIDAS`), imagens de branding (`<= 5 MB` + Pillow) e CNPJ (14 dígitos + DVs RFB) | Must | Entradas inválidas lançam `ValidationError` com mensagem descritiva em pt-BR (`validators.py:34-144`) 🟢 |
| RF-CORE-07 | Prover classes de permissão RBAC (`IsEmpresaAdmin`, `IsEmpresaUser`, `IsClienteGerente`, `IsClienteUser`) para os ViewSets e APIViews do projeto | Must | Endpoints protegidos aplicam corretamente as permissões de papel e tenant (`permissions.py:3-39`) 🟢 |
| RF-CORE-08 | Prover utilitários HTTP/hash (`get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256`) e `custom_exception_handler` no DRF | Must | `DjangoValidationError` resulta em HTTP 400; erro inesperado resulta em HTTP 500 padronizado e logado (`utils.py:1-81`, `exceptions.py:9-28`) 🟢 |
| RF-CORE-09 | Gerenciar caminhos determinísticos locais e persistir inventário `RegistroSincronizacaoDrive` com sincronização assíncrona pós-commit e expurgo remoto | Must | `agendar_sincronizacao_arquivo()` grava `PENDENTE` e após `on_commit` executa upload para Drive; `agendar_expurgo_arquivo_drive()` remove no Drive e marca `EXCLUIDO` (`storage/paths.py:7-55`, `storage/sync.py:14-162`) 🟢 |
| RF-CORE-10 | Operar integração com Google Drive API v3 (OAuth 2.0 5 TB + fallback Service Account + modo simulação) incluindo pastas por cliente, subpastas, compartilhamento `reader`, listagem/revogação e troca de e-mail | Must | Com credenciais realiza chamadas REST reais; sem credenciais retorna respostas `mock_*` sem interromper uploads locais (`google_drive_service.py:11-556`) 🟢 |
| RF-CORE-11 | Executar fechamento diário pericial (`audit_seal_daily`) e auditoria matemática de integridade (`audit_verify_integrity`) via CLI | Should | `audit_seal_daily` lavra selos por partição; `audit_verify_integrity` retorna sucesso quando íntegro ou lança `CommandError` se corrompido (`audit_seal_daily.py:9-70`, `audit_verify_integrity.py:8-82`) 🟢 |
| RF-CORE-12 | Prover CLIs de governança do Drive (`autorizar_google_drive`, `gerenciar_storage_drive`, `sincronizar_storage_drive`) | Should | Comandos executam fluxo OAuth2 local, diagnóstico/auditoria/rotação de e-mail e backfill de `AnexoPedido`/`AnexoComentario` (`management/commands/*.py`) 🟢 |
| RF-CORE-13 | Prover utilitários CLI de desenvolvimento/demonstração (`run_mail_server`, `seed_demo_data`) | Could | `run_mail_server` inicia SMTP na porta 1025/painel 8025; `seed_demo_data` cria massa demo idempotente para usuários, clientes, contratos, pedidos, ciclos e notificações (`run_mail_server.py:15-22`, `seed_demo_data.py:25-606`) 🟢 |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Separação de privilégio entre rota pública (`AllowAny`) e rota administrativa (`IsEmpresaAdmin`), endurecimento de `SECRET_KEY` e `ALLOWED_HOSTS` quando `DEBUG=False`, e ocultação de stacktrace em HTTP 500 no `custom_exception_handler` | `views.py:14, 27`, `config/settings.py:17-31`, `exceptions.py:22-26` | 🟢 |
| Segurança | Bloqueio estrito de extensões executáveis (`EXTENSOES_PROIBIDAS`) e verificação binária Pillow em imagens rasterizadas de branding | `validators.py:21-23, 46-49, 134-144` | 🟢 |
| Segurança | Compartilhamento no Google Drive restrito a `role: reader`, `type: user` e `sendNotificationEmail=false` (sem links públicos) | `storage/google_drive_service.py:342-348` | 🟢 |
| Performance | Cálculo de SHA-256 em streaming com chunks de `64 KB` (`65536` bytes) para evitar sobrecarga de memória em arquivos até 25 MB | `utils.py:42, 53, 70`, `storage/paths.py:76` | 🟢 |
| Performance | Cache da instância `ConfiguracaoBranding` por `3600s` (`1h`) com invalidação explícita em `save()` e índices compostos `(origem_modelo, origem_id)` e `(status, tentativas)` em `shm_registro_sincronizacao_drive` | `models.py:57-60, 189-190, 202-216` | 🟢 |
| Performance / Resiliência | Timeouts explícitos em chamadas HTTP ao Google OAuth2 e Drive API: `8s` (testar conexão, subpasta, permissões), `10s` (pasta raiz/cliente, exclusão, refresh token), `15s` (troca code→token OAuth), `25s` (upload multipart) | `storage/google_drive_service.py:105, 168, 217, 229, 275, 315, 326, 351, 374, 403, 521, 552`, `autorizar_google_drive.py:160` | 🟢 |
| Disponibilidade / Desacoplamento | Espelhamento e expurgo no Google Drive executados em `threading.Thread(..., daemon=True)` após `transaction.on_commit`, mantendo operação local-first resiliente a falhas de rede | `storage/sync.py:129-137, 161-162` | 🟢 |
| Disponibilidade / Persistência | Fallback em memória em `ConfiguracaoBranding.get_instancia()` durante migrations; configuração SQLite com `timeout=30` e `transaction_mode="IMMEDIATE"` (ou PostgreSQL via `POSTGRES_DB`) | `models.py:217-226`, `config/settings.py:99-121` | 🟢 |

> Inferido a partir do código. Validar parâmetros operacionais (timeouts, workers, cache distribuído) com a equipe de operações.

## Critérios de Aceitação

```gherkin
# Cenário 1: Consulta pública de Branding (caminho feliz)
Dado que existe o registro singleton ConfiguracaoBranding (id=1) configurado com dados institucionais e logotipo
Quando um cliente não autenticado envia GET /api/v1/branding/
Então a API retorna HTTP 200 OK contendo apenas nome_fantasia, slogan, logotipo_url, telefone_suporte, email_suporte, url_shm e cor_primaria_hex
E não expõe cnpj, razao_social, endereco_completo nem dados ou assinatura do representante legal

# Cenário 2: Atualização administrativa de Branding e controle de acesso (caminho feliz e falha)
Dado um usuário autenticado com role EMPRESA_ADMIN
Quando envia PATCH /api/v1/admin/branding/ com CNPJ válido "11.222.333/0001-81" e logotipo PNG de 2 MB
Então a API retorna HTTP 200 OK, atualiza o registro id=1, grava atualizado_por com o usuário atual e invalida a chave de cache "shm_configuracao_branding"
Quando um usuário com role CLIENTE_GERENTE ou anônimo envia PATCH /api/v1/admin/branding/
Então a API rejeita com HTTP 403 Forbidden ou HTTP 401 Unauthorized

# Cenário 3: Validação de CNPJ e mídia de branding > 5 MB / corrompida (falha)
Dado um administrador autenticado enviando PATCH /api/v1/admin/branding/
Quando informa cnpj inválido (ex.: "11111111111111" ou dígito verificador incorreto) ou envia logotipo > 5 MB ou imagem PNG corrompida
Então a API retorna HTTP 400 Bad Request com mensagem de validação correspondente e não altera o registro persistido

# Cenário 4: Remoção explícita de mídias de Branding (caminho feliz)
Dado que ConfiguracaoBranding possui logotipo e representante_assinatura cadastrados
Quando o administrador envia PATCH /api/v1/admin/branding/ com remover_logotipo=true
Então o arquivo de logotipo é excluído via FieldFile.delete(save=False), o campo logotipo passa a None e logotipo_url retorna null

# Cenário 5: Determinismo RFC 8785 e Hash Chaining (caminho feliz e borda)
Dado dois dicionários Python com as mesmas chaves em ordens diferentes, Decimal("10.5") e um UUID v4
Quando sha256_canonical_json() e calculate_current_hash() são executados para ambos
Então canonical_json_dumps() serializa chaves ordenadas sem espaços e Decimal como "10.50"
E ambos produzem exatamente o mesmo payload_hash e current_hash
Quando o payload é None, {} ou ""
Então sha256_canonical_json() retorna EMPTY_PAYLOAD_HASH (SHA-256 de b"")

# Cenário 6: Validação de anexos gerais (caminho feliz e falhas)
Dado um upload de anexo de suporte
Quando o arquivo tem extensão ".mp3" ou ".pdf" e tamanho <= 25 MB
Então validar_arquivo_anexo() conclui sem exceções
Quando o arquivo possui extensão ".exe" (proibida), extensão desconhecida ou tamanho > 25 MB
Então validar_arquivo_anexo() lança django.core.exceptions.ValidationError

# Cenário 7: Storage Híbrido Local-First e modo simulação sem credenciais (caminho feliz)
Dado que não há variáveis GOOGLE_DRIVE_REFRESH_TOKEN nem GOOGLE_SERVICE_ACCOUNT_* configuradas
Quando agendar_sincronizacao_arquivo() é invocado e _executar_sincronizacao_em_thread() processa o arquivo existente em MEDIA_ROOT
Então o arquivo é mantido localmente, o hash SHA-256 é calculado caso ausente e RegistroSincronizacaoDrive passa para status "sincronizado" com gdrive_file_id iniciando por "mock_gdrive_file_"

# Cenário 8: Rotação de e-mail do cliente no Google Drive (caminho feliz e falha)
Dado um cliente com gdrive_folder_id existente e email_google_drive "antigo@cliente.com"
Quando GoogleDriveStorageService.trocar_email_compartilhamento(cliente, "novo@cliente.com") é executado com sucesso
Então a permissão do e-mail antigo é revogada, o novo e-mail recebe role "reader" e cliente.email_google_drive e gdrive_shared_at são atualizados
Quando a concessão ao novo e-mail falha na API do Drive
Então o método retorna {"sucesso": False, ...} e não atualiza cliente.email_google_drive

# Cenário 9: Conversão global de DjangoValidationError para HTTP 400 (falha tratada)
Dado uma view DRF protegida por custom_exception_handler
Quando uma camada de serviço ou model lança django.core.exceptions.ValidationError
Então custom_exception_handler intercepta a exceção e retorna HTTP 400 Bad Request em vez de HTTP 500

# Cenário 10: Auditoria pericial CLI com quebra de cadeia (falha pericial)
Dado uma partição na trilha ForensicAuditLog com alteração indevida em registro histórico
Quando o operador executa python manage.py audit_verify_integrity
Então o comando imprime o alerta da sequência rompida com hash calculado vs armazenado e encerra com CommandError
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| `canonical_json.py` (RFC 8785 / Hash Chaining) | Must | Núcleo criptográfico imutável consumido pela trilha forense e verificador offline |
| `TimeStampedModel` e `permissions.py` (RBAC global) | Must | Herdado/importado por praticamente todos os apps de domínio do backend |
| `ConfiguracaoBranding` + `/api/v1/branding/` + `/api/v1/admin/branding/` | Must | Requisito institucional central para PDFs, e-mails e interface (ADR-017) |
| `validators.py` (Anexos 25 MB, CNPJ, Branding 5 MB) | Must | Barreira primária de segurança de uploads e integridade fiscal/branding |
| Storage Híbrido (`paths.py`, `sync.py`, `google_drive_service.py`, `RegistroSincronizacaoDrive`) | Must | Arquitetura definida para persistência de anexos e extratos com redundância cloud |
| `utils.py` e `exceptions.py` (`custom_exception_handler`) | Must | Infraestrutura global de tratamento de erros do DRF e captura de metadados forenses |
| CLIs de auditoria e governança Drive (`audit_seal_daily`, `audit_verify_integrity`, `autorizar_google_drive`, `gerenciar_storage_drive`, `sincronizar_storage_drive`) | Should | Operação crítica em produção/manutenção, porém executável via API/cron ou contingência |
| CLIs de desenvolvimento (`run_mail_server`, `seed_demo_data`) | Could | Ferramentas auxiliares de ambiente local e demonstração |

> Prioridade inferida pela centralidade na cadeia de dependências (`spec-impact-matrix.md:28`) e cobertura de testes em `backend/tests/`.

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/core/models.py` | `TimeStampedModel`, `StatusSincronizacaoDrive`, `RegistroSincronizacaoDrive`, `ConfiguracaoBranding` | 🟢 |
| `backend/apps/core/canonical_json.py` | `GENESIS_HASH`, `EMPTY_PAYLOAD_HASH`, `_normalize_canonical_value`, `canonical_json_dumps`, `canonical_json_bytes`, `sha256_canonical_json`, `calculate_current_hash` | 🟢 |
| `backend/apps/core/permissions.py` | `IsEmpresaAdmin`, `IsEmpresaUser`, `IsClienteGerente`, `IsClienteUser` | 🟢 |
| `backend/apps/core/validators.py` | `extrair_extensao`, `validar_arquivo_anexo`, `validar_cnpj`, `validar_imagem_branding` | 🟢 |
| `backend/apps/core/utils.py` | `get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256` | 🟢 |
| `backend/apps/core/exceptions.py` | `custom_exception_handler` | 🟢 |
| `backend/apps/core/serializers.py` | `BrandingPublicoSerializer`, `ConfiguracaoBrandingAdminSerializer` | 🟢 |
| `backend/apps/core/views.py` | `BrandingPublicoView`, `BrandingAdminView` | 🟢 |
| `backend/apps/core/urls.py` | Rotas `branding/` e `admin/branding/` | 🟢 |
| `backend/apps/core/apps.py` | `CoreConfig` | 🟢 |
| `backend/apps/core/storage/__init__.py` | Reexportações públicas do submódulo `storage` | 🟢 |
| `backend/apps/core/storage/paths.py` | `sanitizar_nome_arquivo`, `caminho_anexo_pedido`, `caminho_anexo_comentario`, `calcular_hash_sha256` | 🟢 |
| `backend/apps/core/storage/google_drive_service.py` | `GoogleDriveStorageService` | 🟢 |
| `backend/apps/core/storage/sync.py` | `_executar_sincronizacao_em_thread`, `agendar_sincronizacao_arquivo`, `agendar_expurgo_arquivo_drive` | 🟢 |
| `backend/apps/core/management/commands/audit_seal_daily.py` | `Command` (`audit_seal_daily`) | 🟢 |
| `backend/apps/core/management/commands/audit_verify_integrity.py` | `Command` (`audit_verify_integrity`) | 🟢 |
| `backend/apps/core/management/commands/autorizar_google_drive.py` | `OAuthCallbackHandler`, `Command` (`autorizar_google_drive`) | 🟢 |
| `backend/apps/core/management/commands/gerenciar_storage_drive.py` | `Command` (`gerenciar_storage_drive`) | 🟢 |
| `backend/apps/core/management/commands/sincronizar_storage_drive.py` | `Command` (`sincronizar_storage_drive`) | 🟢 |
| `backend/apps/core/management/commands/run_mail_server.py` | `Command` (`run_mail_server`) | 🟢 |
| `backend/apps/core/management/commands/seed_demo_data.py` | `Command` (`seed_demo_data`) | 🟢 |
| `backend/apps/core/migrations/0001_initial.py` | Criação da tabela `shm_registro_sincronizacao_drive` | 🟢 |
| `backend/apps/core/migrations/0002_configuracaobranding.py` | Criação da tabela `shm_configuracao_branding` + `criar_branding_padrao` | 🟢 |
| `backend/config/settings.py` e `backend/config/urls.py` | Registro de `apps.core`, `EXCEPTION_HANDLER`, `TIME_ZONE`, `MEDIA_ROOT`, include `/api/v1/` e `status_view` | 🟢 |
