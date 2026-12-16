# Módulo `contratos` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP — Gestão Contratual (`/api/v1/contratos/`)
Mapeados em `backend/config/urls.py:36` → `backend/apps/contratos/urls.py:10-17`. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/contratos/` | Paginação DRF (`page`) | Lista paginada `ContratoSerializer` | 200, 401 | `IsAuthenticated` (escopo tenant) 🟢 |
| POST | `/api/v1/contratos/` | `ContratoSerializer` + campos de migração/compensação | `ContratoSerializer` | 201, 400, 401, 403 | `IsEmpresaAdmin` 🟢 |
| GET | `/api/v1/contratos/{id}/` | `id: int` | `ContratoSerializer` | 200, 401, 404 | `IsAuthenticated` (escopo tenant) 🟢 |
| PUT / PATCH | `/api/v1/contratos/{id}/` | `ContratoSerializer` (parcial/completo) | `ContratoSerializer` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| DELETE | `/api/v1/contratos/{id}/` | — | Erro de validação (exclusão proibida) | 400, 401, 403 | `IsEmpresaAdmin` 🟢 |
| POST | `/api/v1/contratos/{id}/cancelar/` | `{justificativa}` (`>= 5` chars) | `{detail, contrato}` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| POST | `/api/v1/contratos/{id}/concluir/` | — | `{detail, contrato}` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| POST | `/api/v1/contratos/{id}/upload_documento/` | `multipart`: `arquivo` (`<= 25MB`), `tipo_documento` | `ContratoDocumentoSerializer` | 201, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| DELETE / POST | `/api/v1/contratos/{id}/documentos/{doc_id}/` | `{justificativa \| motivo}` (body ou query, `>= 5` chars) | `{detail, documento_nome, documento_hash, hash_sha256, justificativa, motivo}` | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` + check `EMPRESA_ADMIN`/`is_superuser` 🟢 |
| GET | `/api/v1/contratos/{id}/documentos/{doc_id}/download/` | — | Stream binário (`FileResponse`) ou `{url}` | 200, 401, 403, 404 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(spec alvo: retirado `EMPRESA_TECNICO`; `questions.md#pergunta-5.2`)* 🟢 |
| GET / POST | `/api/v1/contratos/{id}/documentos/{doc_id}/verificar/` | — | `{doc_id, nome_original, integro, hash_registrado, hash_calculado, ...}` | 200, 401, 403, 404, 500 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| PATCH / POST | `/api/v1/contratos/{id}/atualizar_emails/` | `{emails_notificacao: list}` | `{detail, emails_notificacao, contrato}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| POST | `/api/v1/contratos/{id}/reenviar_convite_email/` | `{destinatario_id \| email}` | `{detail, destinatario}` *(legado tinha `NameError` — defeito a corrigir, `questions.md#pergunta-11`)* 🟢 | 200, 400, 401, 403, 404, 500 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| POST | `/api/v1/contratos/{id}/reenviar_aceite/` | — | `{detail, token, expira_em}` (`token` oculto em `DEBUG=False`, `questions.md#pergunta-14`) | 200, 400, 401, 403, 404 | `IsEmpresaAdmin` 🟢 |
| POST | `/api/v1/contratos/{id}/auditar_relatorio/` | — | `{detail, log_id, timestamp}` | 200, 401, 403, 404 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| GET | `/api/v1/contratos/{id}/extrato_pdf/` | Query `periodo` (`YYYY-MM`, opcional) | `application/pdf` + `X-SHA256-Checksum` | 200, 401, 403, 404 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| GET | `/api/v1/contratos/{id}/destinatarios_extrato/` | — | `{gestor, destinatarios, total_elegiveis}` | 200, 401, 403, 404 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| POST | `/api/v1/contratos/{id}/enviar_extrato_email/` | `{destinatarios?: list, mensagem_adicional?: str}` | `{sucesso, mensagem, extrato_id, hash_sha256, destinatarios_enviados, audit_log_id}` | 200, 400, 401, 403, 404 | `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` *(`questions.md#pergunta-5.2`)* 🟢 |
| GET | `/api/v1/contratos/{id}/auditoria/` | — | Lista `ContratoAuditLogSerializer` | 200, 401, 404 | `IsAuthenticated` (escopo tenant) 🟢 |
| GET | `/api/v1/contratos/{id}/trilha_forense/` | Query `nivel` (`N1\|N2\|N3`), paginação | Lista (paginada ou simples) `ForensicAuditLogSerializer` | 200, 401, 404 | `IsAuthenticated` (escopo tenant) 🟢 |
| GET / POST | `/api/v1/contratos/{id}/verificar_integridade/` | — | `{status: integro\|rompido, particao, contrato_numero, ...}` | 200, 409, 401, 404 | `IsAuthenticated` (escopo tenant) 🟢 |
| GET | `/api/v1/contratos/{id}/extrato/` | — | `{contrato, historico_ciclos, auditoria, conciliacao, projecao_saldo, demandas_em_andamento}` | 200, 401, 404 | `IsAuthenticated` (escopo tenant) 🟢 |
| GET / POST | `/api/v1/contratos/aceite/<uuid:token>/` | `token: UUID` (path) | `GET`: detalhes do contrato; `POST`: confirmação aceite | 200, 400, 404, 409, 410 | `AllowAny` (`auth=[]`) 🟢 |
| GET / POST | `/api/v1/contratos/confirmar_email/<uuid:token>/` | `token: UUID` (path) | `GET`: metadados do convite; `POST`: confirmação opt-in | 200, 404, 410 | `AllowAny` (`auth=[]`) 🟢 |
| POST | `/api/v1/contratos/recusar_email/<uuid:token>/` | `token: UUID` (path) | `{detail, codigo, email, contrato_numero}` | 200, 404 | `AllowAny` (`auth=[]`) 🟢 |

### Endpoints HTTP — Auditoria Forense Global (`/api/v1/auditoria/`)
Mapeados em `backend/config/urls.py:43` → `backend/apps/contratos/urls_auditoria.py:8-12`. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/auditoria/painel_integridade/` | — | `{total_particoes, particoes_integras, particoes_rompidas, total_eventos_auditados, ultimo_selo_diario}` | 200, 401, 403 | `IsAuthenticated` + `IsEmpresaAdmin` 🟢 |
| GET | `/api/v1/auditoria/selos_diarios/` | Query `particao?`, `limite?` (default 100) | Lista `AuditDailySealSerializer` | 200, 401, 403 | `IsAuthenticated` + `IsEmpresaAdmin` 🟢 |
| POST | `/api/v1/auditoria/executar_diaria/` | — | `{sucesso, mensagem, data_referencia, data_execucao, total_particoes, selos_gerados, particoes_rompidas, latencia_ms, detalhes}` | 200, 401, 403 | `IsAuthenticated` + `IsEmpresaAdmin` 🟢 |

### Interface CLI (Management Command)

| Comando | Argumentos | Efeito | Origem |
|---------|-----------|--------|--------|
| `python manage.py enviar_extratos_mensais` | `--mes` (1-12), `--ano` (YYYY), `--contrato-id` (int), `--forcar` (flag) | Gera `ExtratoOficialGerado` (`MENSAL_AUTOMATICO`) e envia PDF aos elegíveis para contratos `ATIVO` com movimento no período | `management/commands/enviar_extratos_mensais.py:14-144` 🟢 |

### Classes e Funções Principais

| Símbolo | Assinatura / Escopo | Retorno | Observação |
|---------|---------------------|---------|------------|
| `ContratoQuerySet` | `elegiveis_para_migracao(cliente_id, destino_id=None)`, `devedores(cliente_id=None)` | `QuerySet[Contrato]` | Manager padrão de `Contrato` (`models.py:61-83`) 🟢 |
| `Contrato` | Properties `em_carencia`, `saldo_devedor`, `saldo_remanescente` | `bool` / `Decimal` | Tabela `shm_contrato`; `numero` único `CT-YYYY-NNNN` (`models.py:82-173`) 🟢 |
| `ForensicAuditLogQuerySet` / `ForensicAuditLog` | `update()`, `delete()`, `save()`, `get_tipo_evento_display()` | `ValidationError` em mutações | Tabela `shm_forensic_audit_trail`; constraints únicas `(particao, sequencia)` e `(particao, current_hash)` (`models.py:252-372`) 🟢 |
| `AuditDailySeal` | `UniqueConstraint(data_referencia, particao)` | — | Tabela `shm_audit_daily_seal` (`models.py:374-396`) 🟢 |
| `ContratoEmailNotificacao` | Properties `is_expirado`, `status_calculado`, `dias_restantes` | `bool` / `str` / `int` | Tabela `shm_contrato_email_notificacao` (`models.py:410-472`) 🟢 |
| `ExtratoOficialGerado` | `caminho_extrato_contrato(instance, filename)` | `str` | Tabela `shm_extratos_oficiais`; armazena snapshot contábil, SHA-256 e metadados Drive (`models.py:474-528`) 🟢 |
| `ContratoService` | `gerar_numero`, `criar_contrato`, `notificar_e_auditar_migracao_saldo`, `notificar_e_auditar_compensacao_debito`, `formalizar_aceite`, `obter_dados_extrato` | `str` / `Contrato` / `dict` | Orquestra ciclo contratual, aceite 30d e Raio-X em tempo real (`services.py:16-722`) 🟢 |
| `ContratoDocumentoService` | `adicionar_documento`, `excluir_documento`, `verificar_integridade` | `ContratoDocumento` / `dict` | Limites de 5 docs, 25 MB, 11 extensões e SHA-256 (`services.py:724-883`) 🟢 |
| `ForensicAuditService` | `validar_justificativa_n1`, `resolver_particao`, `registrar_evento`, `verificar_integridade_particao`, `selar_particao_diaria` | `ForensicAuditLog` / `dict` / `AuditDailySeal` | Hash Chaining RFC 8785 com `select_for_update()` e escrita dupla reflexa (`forensic_service.py:28-343`) 🟢 |
| `ExtratoPdfService` | `_obter_logo_base64`, `_compilar_pdf_reportlab`, `_compilar_pdf_fallback`, `compilar_html_para_pdf`, `gerar_extrato_pdf` | `bytes` / `(bytes, ExtratoOficialGerado, str)` | Compilação 3-tier + dupla passagem SHA-256 + Drive sync (`pdf_service.py:27-818`) 🟢 |
| `ContratoEmailNotificacaoService` | `sincronizar_destinatarios_contrato`, `processar_confirmacao`, `processar_recusa`, `enviar_email_aceite_contrato`, `enviar_email_contrato_ativado`, `enviar_email_migracao_saldo`, `enviar_email_compensacao_debito`, `obter_destinatarios_elegiveis_extrato`, `enviar_extrato_oficial_email` | `dict` / `bool` | Templates HTML + texto; usa `NotificacaoConfigService` exceto no envio de extrato (`email_service.py:19-1546`) 🟢 |
| `_is_gerente_do_contrato` | `(user, contrato)` | `bool` | Valida `is_superuser`, `is_staff`, ou `CLIENTE_GERENTE` do cliente com e-mail igual a `gestor_email` (ou qualquer gerente se vazio) (`views.py:34-48`) 🟢 |
| Serializers | `ContratoSerializer`, `ContratoDocumentoSerializer`, `ContratoAuditLogSerializer`, `ContratoEmailNotificacaoSerializer`, `ContratoPDFSerializer`, `ForensicAuditLogSerializer`, `AuditDailySealSerializer` | — | Campos calculados, formatação de tamanho e exposição de métricas (`serializers.py:14-280`) 🟢 |

## Fluxo Principal

### 1. Abertura de Contrato, Migração/Compensação e Emissão de Links
1. `POST /api/v1/contratos/` (`IsEmpresaAdmin`) delega a criação para `ContratoService.criar_contrato` dentro de `@transaction.atomic` (`views.py:60-68`, `services.py:48-49`). 🟢
2. Se `numero` não for informado, `gerar_numero()` gera `CT-YYYY-NNNN` sequencial; se informado, valida unicidade em caixa alta (`services.py:18-58`). 🟢
3. O contrato nasce com `saldo = horas_contratadas` e `status = "pendente_aceite"` (padrão) e grava `ContratoAuditLog(CRIACAO)` (`services.py:60-127`). 🟢
4. Se `resgatar_saldo_contrato_id` + `resgatar_saldo_horas > 0` forem informados, aciona `SaldoService.migrar_saldo_contratos_vencidos` em bloco `try/except`; se `compensar_debito_contrato_id` + `compensar_debito_horas > 0`, aciona `SaldoService.compensar_debito_contrato_anterior` em bloco `try/except` (`services.py:130-167`). 🟢
5. Cria `AceiteLink` com expiração de **30 dias**, dispara `CONTRATO_ACEITE_SOLICITADO` via `ContratoEmailNotificacaoService.enviar_email_aceite_contrato` e chama `sincronizar_destinatarios_contrato` para criar tokens de opt-in de **15 dias** (`services.py:169-191`). 🟢

### 2. Aceite Eletrônico Público via Magic Link (30 dias)
1. `GET /api/v1/contratos/aceite/<uuid:token>/` (`authentication_classes=[]`, `AllowAny`) retorna os dados do `ContratoSerializer` e status `expirado`/`usado` (`views.py:570-598`). 🟢
2. `POST /api/v1/contratos/aceite/<uuid:token>/` captura IP e User-Agent e chama `ContratoService.formalizar_aceite` (`@transaction.atomic`) (`views.py:600-604`, `services.py:422-423`). 🟢
3. Valida existência (`404`), não reutilização (`409`) e vigência (`410`); marca `link.usado=True`, promove o contrato para `status="ativo"` com `data_aceite=now()` e grava `ContratoAuditLog(ACEITE)` (`services.py:435-480`). 🟢
4. Resolve destinatários via `NotificacaoConfigService.resolver_destinatarios_evento("CONTRATO_ATIVADO")` para criar `Notification` in-app e envia `enviar_email_contrato_ativado` em bloco `try/except` (`services.py:483-515`). 🟢

### 3. Cofre Documental com Integridade SHA-256
1. `POST /api/v1/contratos/{id}/upload_documento/` (`IsEmpresaAdmin`) chama `ContratoDocumentoService.adicionar_documento`, que impõe máximo de **5 documentos**, **25 MB**, 11 extensões permitidas, calcula `hash_sha256` via `calcular_hash_sha256(arquivo)`, persiste `ContratoDocumento` e grava `ContratoAuditLog(UPLOAD_DOCUMENTO)` (`views.py:168-182`, `services.py:725-786`). 🟢
2. `GET /documentos/{doc_id}/download/` valida `is_empresa` ou `_is_gerente_do_contrato`, grava `ContratoAuditLog(DOWNLOAD_DOCUMENTO)` e retorna `FileResponse` (com fallback para `{url}`) (`views.py:220-255`). 🟢
3. `GET/POST /documentos/{doc_id}/verificar/` valida as mesmas permissões e chama `ContratoDocumentoService.verificar_integridade`, recalculando o SHA-256 do arquivo em disco (`views.py:257-273`, `services.py:825-883`). 🟢
4. `DELETE/POST /documentos/{doc_id}/` exige `EMPRESA_ADMIN`/`is_superuser` e `justificativa`/`motivo >= 5` chars, apaga o arquivo/registro e grava `ContratoAuditLog(EXCLUSAO_DOCUMENTO)` com o `documento_hash` original (`views.py:184-218`, `services.py:788-823`). 🟢

### 4. Opt-in de E-mails de Notificação (15 dias)
1. `PATCH/POST /atualizar_emails/` (`is_empresa` ou `_is_gerente_do_contrato`) salva `contrato.emails_notificacao`, sincroniza `ContratoEmailNotificacao` (criando registros `pendente` com validade de 15 dias e enviando convites; removendo os ausentes) e grava `ContratoAuditLog(ATUALIZACAO_EMAILS)` (`views.py:275-324`, `email_service.py:243-293`). 🟢
2. `GET/POST /confirmar_email/<uuid:token>/` valida o prazo de 15 dias (retornando HTTP 410 e marcando `expirado` se vencido), promove para `confirmado`, sincroniza o array JSON `contrato.emails_notificacao` e grava `CONFIRMACAO_EMAIL` (`views.py:623-684`, `email_service.py:295-358`). 🟢
3. `POST /recusar_email/<uuid:token>/` define `status="recusado"` e `ativo=False`, gravando `RECUSA_EMAIL` (`views.py:687-707`, `email_service.py:360-391`). 🟢

### 5. Extrato Oficial PDF Dual-Engine/3-Tier, Raio-X e Fechamento Mensal
1. `ContratoService.obter_dados_extrato` consolida ciclos `ACEITO`, soma créditos migrados e débitos compensados via `HistoricoSaldo`, apura demandas em andamento (ciclos não aceitos/cancelados + pedidos abertos sem ciclos) e calcula `saldo_projetado` e `previsao_estouro` (`services.py:526-721`). 🟢
2. `ExtratoPdfService.gerar_extrato_pdf` carrega `ConfiguracaoBranding.get_instancia()` e logo do cliente em Base64, renderiza `contratos/extrato_oficial.html` e compila em 3 níveis (`WeasyPrint` → `ReportLab Platypus` → `pydyf`/PDF-1.4) em 2 passagens (para calcular e injetar `hash_sha256`), salva o arquivo em `MEDIA_ROOT`, cria `ExtratoOficialGerado` + `ContratoAuditLog` e agenda espelhamento no Google Drive (`pdf_service.py:619-818`). 🟢
3. `POST /enviar_extrato_email/` gera novo PDF (`MANUAL_EMAIL`), seleciona os e-mails informados ou todos os elegíveis (`gestor_email` + `CONFIRMADO`), envia anexo binário via `EmailMultiAlternatives`, atualiza `destinatarios_notificados` e grava novo `ContratoAuditLog(ENVIO_RELATORIO)` (`views.py:471-512`, `email_service.py:1420-1545`). 🟢
4. O comando `enviar_extratos_mensais` automatiza esse fluxo para contratos `ATIVO` com movimentação no mês anterior (ou todos via `--forcar`) (`management/commands/enviar_extratos_mensais.py:39-144`). 🟢

### 6. Trilha de Auditoria Forense RFC 8785 e Selo Diário Pericial
1. `ForensicAuditService.registrar_evento` valida justificativa `>= 10` chars se `nivel == N1`, resolve a partição (`contrato:{id}`, `cliente:{id}` ou `global`), normaliza `dados_payload` e calcula `payload_hash` via `sha256_canonical_json` (`forensic_service.py:36-112`). 🟢
2. Dentro de `transaction.atomic()`, bloqueia o último registro da partição com `select_for_update()`, define `previous_hash` (`GENESIS_HASH` ou `ultimo_elo.current_hash`) e `sequencia`, calcula `current_hash = calculate_current_hash(...)`, persiste `ForensicAuditLog` e espelha no log legado (`ContratoAuditLog` ou `ClienteAuditLog`) (`forensic_service.py:113-207`). 🟢
3. `verificar_integridade_particao` percorre todos os elos do início ao fim validando `previous_hash`, `payload_hash` e `current_hash`, retornando HTTP 200 (`integro`) ou HTTP 409 (`rompido`) (`forensic_service.py:209-305`, `views.py:539-546`). 🟢
4. `PainelIntegridadeAuditoriaView`, `AuditDailySealListView` e `ExecutarAuditoriaDiariaView` (`/api/v1/auditoria/`, exclusivos de `IsEmpresaAdmin`) verificam todas as partições e lavram `AuditDailySeal` diário com `selo_digest` SHA-256 (`views.py:710-845`, `forensic_service.py:307-343`). 🟢

## Fluxos Alternativos
- **Reenvio de aceite de contrato:** `POST /reenviar_aceite/` reutiliza o `AceiteLink` mais recente com `usado=False` e `data_expiracao > now()` antes de criar um novo de 30 dias (`views.py:373-379`). 🟢
- **Fallback de justificativa na exclusão de documento:** `deletar_documento` aceita `justificativa` ou `motivo` no body JSON ou nos `query_params` (`views.py:194-200`). 🟢
- **Fallback de download de documento:** se `doc.arquivo.open("rb")` falhar (ex.: storage remoto/arquivo ausente), `download_documento` captura a exceção e retorna `{"url": ...}` com HTTP 200 (`views.py:252-255`). 🟢
- **Trust on first check na verificação documental:** se `doc.hash_sha256` estiver vazio no banco, `ContratoDocumentoService.verificar_integridade` preenche o campo com o hash calculado na hora e retorna `integro: true` (`services.py:863-868`). 🟢
- **Fallback em cadeia na geração de PDF:** `WeasyPrint` (HTML/CSS) → `ReportLab Platypus` → `pydyf` → binário PDF-1.4 mínimo em `latin1` (`pdf_service.py:488-636`). 🟢
- **Supressão configurável de e-mails:** exceto no envio de extrato oficial, os demais e-mails verificam `NotificacaoConfigService.obter_configuracao(codigo)` e retornam `True` sem disparo SMTP quando `ativo_email=False` (`email_service.py:198-199, 590-591, 848-849, 1056-1057, 1251-1252`). 🟢

## Dependências
- `apps.core.models` (`TimeStampedModel`, `ConfiguracaoBranding`) — base temporal dos modelos e branding institucional nos PDFs e e-mails (`models.py:10`, `pdf_service.py:689`, `email_service.py:23`). 🟢
- `apps.core.permissions.IsEmpresaAdmin` — guarda de autorização administrativa em CRUD, encerramento, documentos, reenvio de aceite e endpoints `/api/v1/auditoria/` (`views.py:31, 62, 104, 139, 168, 184, 366, 715, 755, 780`). 🟢
- `apps.core.utils` (`get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256`) — auditoria de origem e hashing SHA-256 (`views.py:32`, `services.py:736, 827`). 🟢
- `apps.core.canonical_json` (`GENESIS_HASH`, `_normalize_canonical_value`, `calculate_current_hash`, `sha256_canonical_json`) — núcleo criptográfico RFC 8785 do `ForensicAuditService` (`forensic_service.py:11-17`). 🟢
- `apps.core.storage.sync.agendar_sincronizacao_arquivo` — fila de espelhamento no Google Drive para PDFs de extrato (`pdf_service.py:22, 806`). 🟢
- `apps.clientes.models` (`Cliente`, `ClienteAuditLog`, `TipoEventoClienteAudit`) — titular do contrato e escrita dupla forense (`models.py:95, 276`, `forensic_service.py:25`). 🟢
- `apps.accounts.models` (`User`, `UserRole`) — operadores, autores, gerentes e validação de papel (`models.py:118`, `views.py:30`, `services.py:575`). 🟢
- `apps.saldo` (`SaldoService`, `HistoricoSaldo`, `TipoOperacaoSaldo`) — migração/compensação na abertura e apuração de extrato/fechamento mensal (`services.py:130, 532`, `serializers.py:214`, `enviar_extratos_mensais.py:9`). 🟢
- `apps.ciclos` (`Ciclo`, `StatusCiclo`) e `apps.pedidos` (`Pedido`, `StatusPedido`) — composição do histórico de ciclos e Raio-X em tempo real (`services.py:531, 574`, `enviar_extratos_mensais.py:8`). 🟢
- `apps.notificacoes` (`Notification`, `NotificacaoConfigService`) — governança declarativa de canais e notificações in-app (`services.py:275, 388, 483`, `email_service.py:198`). 🟢
- Bibliotecas externas: `weasyprint`, `reportlab`, `pydyf` (geração de PDF) (`pdf_service.py:58, 494, 625`). 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Particionamento do ledger forense (`contrato:{id}`, `cliente:{id}`, `global`) com bloqueio pessimista `select_for_update()` (ADR-011) | `forensic_service.py:49-62, 113-120` | 🟢 |
| Imutabilidade em 3 camadas: `ForensicAuditLog.save/delete`, `ForensicAuditLogQuerySet.update/delete` e trigger PostgreSQL `trg_forensic_audit_immutable` | `models.py:252-261, 359-371`, `migrations/0008_forensic_audit_trail_and_trigger.py:10-37` | 🟢 |
| Escrita dupla reflexa em `ForensicAuditService` alimentando `ContratoAuditLog`/`ClienteAuditLog` para retrocompatibilidade (ADR-011) | `forensic_service.py:168-205` | 🟢 |
| Compilação de Extrato Oficial PDF em 3 tiers (`WeasyPrint` → `ReportLab` → `pydyf`/PDF-1.4) + Raio-X em Tempo Real (ADR-016) | `pdf_service.py:50-636`, `services.py:573-720` | 🟢 |
| Branding institucional via Singleton `ConfiguracaoBranding.get_instancia()` e imagens embarcadas em Base64 (ADR-017) | `pdf_service.py:29-47, 689-703`, `email_service.py:21-39` | 🟢 |
| Magic Links públicos dedicados (`auth=[]`, `AllowAny`) com janelas distintas: 30 dias para aceite contratual e 15 dias para opt-in de e-mail (ADR-003) | `views.py:570-707`, `services.py:169-172`, `email_service.py:252` | 🟢 |
| Exclusão física proibida de contratos (`DELETE` rejeitado) e exigência de cancelamento justificado | `views.py:90-93, 104-137` | 🟢 |
| Espelhamento híbrido VPS + Google Drive assíncrono para extratos oficiais emitidos (ADR-019) | `pdf_service.py:754-816` | 🟢 |

## Estado Interno
- **`shm_contrato` (`Contrato`):** estado principal do contrato (`StatusContrato`: `pendente_aceite`, `ativo`, `concluido`, `cancelado`, `suspenso`, `expirado`), franquia (`horas_contratadas`, `saldo`, `horas_consumidas`), vigência/carência (`data_inicio`, `data_termino`, `data_fim_carencia`), gestor e lista JSON `emails_notificacao` (`models.py:82-173`). 🟢
- **`shm_contrato_documento` (`ContratoDocumento`) e `shm_contrato_pdf` (`ContratoPDF`):** anexos contratuais com `hash_sha256` e `tamanho_bytes` (`ContratoPDF` legado mantido no Django Admin) (`models.py:174-216`, `admin.py:4-24`). 🟢
- **`shm_contrato_audit_log` (`ContratoAuditLog`):** log operacional legado de eventos do contrato (`models.py:217-244`). 🟢
- **`shm_forensic_audit_trail` (`ForensicAuditLog`) e `shm_audit_daily_seal` (`AuditDailySeal`):** cadeia criptográfica append-only por partição (`sequencia`, `payload_hash`, `previous_hash`, `current_hash`) e selos diários consolidados (`selo_digest`) (`models.py:264-396`). 🟢
- **`shm_aceite_link` (`AceiteLink`) e `shm_contrato_email_notificacao` (`ContratoEmailNotificacao`):** tokens UUID de uso único/opt-in com expiração (30d e 15d), rastreamento de IP/UA e status (`pendente`, `confirmado`, `recusado`, `expirado`) (`models.py:397-472`). 🟢
- **`shm_extratos_oficiais` (`ExtratoOficialGerado`):** snapshot financeiro (`horas_contratadas`, `horas_consumidas`, `saldo_disponivel`, `creditos_migrados`, `debitos_compensados`, `quantidade_ciclos`), `hash_sha256`, arquivo PDF e metadados de sincronização no Drive (`models.py:487-528`). 🟢

## Observabilidade
- Loggers via `logging.getLogger(__name__)` em `pdf_service.py:24`, `email_service.py:17` e pontualmente em `services.py:148, 167, 206, 319, 509`. 🟢
- Métricas de performance retornadas em API: `tempo_verificacao_ms` (`forensic_service.py:227, 296`) e `latencia_ms` (`views.py:826`). 🟢
- Trilha dupla de rastreabilidade (`ContratoAuditLog` + `ForensicAuditLog`) com captura de `ip_origem`, `user_agent` e metadados do operador (`usuario_nome`, `usuario_email`, `usuario_role`). 🟢

## Riscos e Lacunas
- 🟢 **Defeito a corrigir (`NameError`) em `reenviar_convite_email` (`questions.md#pergunta-11`, 2026-12-16):** `views.py:349` usa `timedelta` e `views.py:360` usa `ContratoEmailNotificacaoSerializer` sem importá-los no módulo — registrado oficialmente como defeito a corrigir na spec alvo.
- 🟢 **Código de verificação do PDF vs `hash_final` em disco (`questions.md#pergunta-13.1`, 2026-12-16):** No legado (`pdf_service.py:739-751`), o hash calculado na 1ª passagem divergia do `hash_final` salvo após a 2ª passagem. Spec alvo: o código impresso no PDF deve ser um código de verificação/conteúdo distinto do `hash_final` SHA-256 do arquivo binário em disco.
- 🟢 **Preservação de histórico físico de extratos PDF (`questions.md#pergunta-13.2`, 2026-12-16):** No legado (`pdf_service.py:656-657, 764-765`), o nome fixo por mês sobrescrevia extratos anteriores. Spec alvo: o caminho de salvamento em `MEDIA_ROOT` deve incluir timestamp/UUID para evitar sobrescrita no mesmo mês.
- 🟢 **Trilha forense N1 *fail-closed* para todo o ciclo de vida (`questions.md#pergunta-14.2`, 2026-12-16):** Estender `ForensicAuditService` (nível `N1`) para criação, edição, cancelamento, conclusão, aceite e gestão de documentos do contrato, com política *fail-closed* (abortando a transação em caso de falha forense) e eliminando duplicidade em `ContratoAuditLog`.
- 🟢 **Atomicidade na criação com migração/compensação (`questions.md#pergunta-15.4`, 2026-12-16):** Falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` em `ContratoService.criar_contrato` devem abortar a criação do contrato via rollback completo (sem silenciar em `try/except`).
- 🟢 **Unificação de `creditos_migrados` (`questions.md#pergunta-13.3`, 2026-12-16):** Unificar o cálculo de `creditos_migrados` entre `ContratoSerializer` e `ContratoService.obter_dados_extrato`.
- 🟢 **RBAC estrito e ocultação de tokens (`questions.md#pergunta-5.2, 5.3 e 14.1`, 2026-12-16):** Restringir a `EMPRESA_ADMIN` as ações administrativas de e-mails, documentos e extrato (retirando `EMPRESA_TECNICO`); manter leitura de `auditoria`, `trilha_forense`, `verificar_integridade` e `extrato` para `CLIENTE_ANALISTA` do mesmo cliente; ocultar `aceite_token` e `destinatarios[].token` quando `DEBUG=False` e para perfis não administrativos.
- 🟢 **Estados terminais e governança do envio de extrato (`questions.md#pergunta-14.3 e 16.1`, 2026-12-16):** `cancelar` e `concluir` devem bloquear transições entre estados terminais (`concluido` ↔ `cancelado`) e exigir ausência de pedidos/ciclos em aberto; `NotificacaoConfigService` deve governar `enviar_extrato_oficial_email`, respeitando `ativo=True` em `ContratoEmailNotificacao` e validando destinatários vinculados.
- 🟡 **Race condition e reativação indevida no aceite:** `formalizar_aceite` não usa `select_for_update()` no `AceiteLink` nem verifica `contrato.status == PENDENTE_ACEITE` (`services.py:435-467`).
- 🟡 **Varredura síncrona `O(N)` em `/api/v1/auditoria/`:** `PainelIntegridadeAuditoriaView` e `ExecutarAuditoriaDiariaView` validam todas as partições e todos os eventos inline na requisição HTTP (`views.py:717-730, 782-845`).
