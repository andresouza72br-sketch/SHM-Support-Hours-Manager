# Módulo `contratos` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências base disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `weasyprint`, `reportlab`, `pydyf`). 🟢
- [ ] Apps integrados disponíveis: `core` (`TimeStampedModel`, `IsEmpresaAdmin`, `get_client_ip`, `get_client_user_agent`, `calcular_hash_sha256`, `canonical_json`, `ConfiguracaoBranding`, `agendar_sincronizacao_arquivo`), `clientes` (`Cliente`, `ClienteAuditLog`, `TipoEventoClienteAudit`), `accounts` (`User`, `UserRole`), `saldo` (`SaldoService`, `HistoricoSaldo`, `TipoOperacaoSaldo`), `pedidos` (`Pedido`, `StatusPedido`), `ciclos` (`Ciclo`, `StatusCiclo`) e `notificacoes` (`Notification`, `NotificacaoConfigService`). 🟢
- [ ] Banco PostgreSQL (ou equivalente com trigger `BEFORE UPDATE OR DELETE`) configurado para aplicar a trava física `trg_forensic_audit_immutable` da migration `0008`. 🟢
- [ ] Variáveis de ambiente e diretórios configurados: `FRONTEND_URL`, `DEFAULT_FROM_EMAIL`, `EMAIL_*`, `MEDIA_ROOT` com permissão de escrita e credenciais Google Drive corporativo. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar enums, `ContratoQuerySet` e o modelo `Contrato`**
  - Origem no legado: `backend/apps/contratos/models.py:12-173`
  - Critério de pronto: `EXTENSOES_PERMITIDAS_DOCUMENTO`, enums (`StatusContrato`, `TipoContrato`, `TipoDocumentoContrato`, `StatusConfirmacaoEmail`, `TipoEventoContratoAudit`, `NivelRelevanciaAudit`, `OrigemExtrato`), `ContratoQuerySet` (`elegiveis_para_migracao`, `devedores`) e tabela `shm_contrato` com properties `em_carencia`, `saldo_devedor` e `saldo_remanescente` implementados.
  - Confiança: 🟢

- [ ] **T-02 — Implementar modelos documentais e de auditoria legada (`ContratoDocumento`, `ContratoPDF`, `ContratoAuditLog`)**
  - Origem no legado: `backend/apps/contratos/models.py:174-244`
  - Critério de pronto: Tabelas `shm_contrato_documento` (validador de extensões, `hash_sha256`, `algoritmo_hash`, `tamanho_bytes`), `shm_contrato_pdf` e `shm_contrato_audit_log` (com `ip_origem`, `user_agent`, `documento_nome`, `documento_hash`) criadas.
  - Confiança: 🟢

- [ ] **T-03 — Implementar modelos forenses (`ForensicAuditLog`, `AuditDailySeal`) e trava imutável de banco**
  - Origem no legado: `backend/apps/contratos/models.py:246-396`, `backend/apps/contratos/migrations/0008_forensic_audit_trail_and_trigger.py:10-106`
  - Critério de pronto: `ForensicAuditLogQuerySet` (`update`/`delete` lançando `ValidationError`), `ForensicAuditLog` (UUID PK, constraints `unique_particao_sequencia` e `unique_particao_current_hash`, bloqueio em `save`/`delete` e `get_tipo_evento_display`), `AuditDailySeal` (`unique_data_particao_seal`) e migration com trigger `trg_forensic_audit_immutable` no PostgreSQL aplicados.
  - Confiança: 🟢

- [ ] **T-04 — Implementar modelos de links públicos, opt-in e extratos (`AceiteLink`, `ContratoEmailNotificacao`, `ExtratoOficialGerado`)**
  - Origem no legado: `backend/apps/contratos/models.py:397-528`
  - Critério de pronto: Tabelas `shm_aceite_link`, `shm_contrato_email_notificacao` (constraint `unique_contrato_email_notificacao` e properties `is_expirado`, `status_calculado`, `dias_restantes`) e `shm_extratos_oficiais` (com `caminho_extrato_contrato` e campos Drive) criadas.
  - Confiança: 🟢

- [ ] **T-05 — Implementar serializers do módulo `contratos`**
  - Origem no legado: `backend/apps/contratos/serializers.py:1-280`
  - Critério de pronto: `ContratoPDFSerializer`, `ContratoDocumentoSerializer`, `ContratoAuditLogSerializer`, `ContratoEmailNotificacaoSerializer`, `ContratoSerializer` (métricas de cliente, total de documentos, último aceite, `creditos_migrados`, `debitos_compensados`), `ForensicAuditLogSerializer` e `AuditDailySealSerializer` implementados.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `ForensicAuditService` (Hash Chaining RFC 8785 e Selo Diário)**
  - Origem no legado: `backend/apps/contratos/forensic_service.py:28-343`
  - Critério de pronto: `validar_justificativa_n1` (`>= 10` chars), `resolver_particao`, `registrar_evento` (`transaction.atomic` + `select_for_update` + cálculo canônico RFC 8785 + escrita dupla reflexa em `ContratoAuditLog`/`ClienteAuditLog`), `verificar_integridade_particao` e `selar_particao_diaria` implementados.
  - Confiança: 🟢

- [ ] **T-07 — Implementar `ContratoService` (numeração, criação atômica e aceite público)**
  - Origem no legado: `backend/apps/contratos/services.py:16-194, 421-524`
  - Critério de pronto: `gerar_numero` (`CT-YYYY-NNNN`), `criar_contrato` (saldo inicial, `ContratoAuditLog(CRIACAO)`, chamada opcional a `SaldoService`, `AceiteLink` 30d, envio de aceite e sync de e-mails 15d) e `formalizar_aceite` (404/409/410, ativação, `NotificacaoConfigService("CONTRATO_ATIVADO")` e e-mail) implementados.
  - Confiança: 🟢

- [ ] **T-08 — Implementar apuração de Raio-X e auditoria/notificação de saldo em `ContratoService`**
  - Origem no legado: `backend/apps/contratos/services.py:195-420, 525-722`
  - Critério de pronto: `notificar_e_auditar_migracao_saldo` e `notificar_e_auditar_compensacao_debito` (com `ContratoAuditLog`, `ForensicAuditService` N1, e-mail e `Notification` in-app suprimindo o autor) e `obter_dados_extrato` (ciclos `ACEITO`, conciliação `HistoricoSaldo`, demandas em andamento com pedidos sem ciclos e `projecao_saldo`) implementados.
  - Confiança: 🟢

- [ ] **T-09 — Implementar `ContratoDocumentoService` (upload, exclusão e verificação SHA-256)**
  - Origem no legado: `backend/apps/contratos/services.py:724-883`
  - Critério de pronto: `adicionar_documento` (limites de 5 docs, 25 MB, 11 extensões, SHA-256, `UPLOAD_DOCUMENTO`), `excluir_documento` (remoção + `EXCLUSAO_DOCUMENTO`) e `verificar_integridade` (404/500/200 comparando SHA-256) implementados.
  - Confiança: 🟢

- [ ] **T-10 — Implementar `ContratoEmailNotificacaoService`**
  - Origem no legado: `backend/apps/contratos/email_service.py:19-1548`
  - Critério de pronto: Branding via `ConfiguracaoBranding`, templates HTML+texto e envios para convite opt-in 15d (com `processar_confirmacao`/`processar_recusa`), aceite 30d, contrato ativado, migração de saldo, compensação de débito e extrato oficial PDF (`obter_destinatarios_elegiveis_extrato` e `enviar_extrato_oficial_email`).
  - Confiança: 🟢

- [ ] **T-11 — Implementar `ExtratoPdfService` (PDF 3-tier, branding, Storage e Drive)**
  - Origem no legado: `backend/apps/contratos/pdf_service.py:27-818`
  - Critério de pronto: Template `contratos/extrato_oficial.html` e compilação `WeasyPrint` → `ReportLab Platypus` → `pydyf`/PDF-1.4, dupla passagem SHA-256, gravação em `MEDIA_ROOT`, persistência em `ExtratoOficialGerado`, log em `ContratoAuditLog` e chamada a `agendar_sincronizacao_arquivo`.
  - Confiança: 🟢

- [ ] **T-12 — Implementar `_is_gerente_do_contrato` e núcleo de `ContratoViewSet`**
  - Origem no legado: `backend/apps/contratos/views.py:34-167`
  - Critério de pronto: `ContratoViewSet` com `get_permissions`, `get_queryset` multi-tenant, `perform_create`, `perform_update` (bloqueando status `concluido`/`cancelado`), `destroy` (bloqueio total 400), `cancelar` (`justificativa >= 5`) e `concluir` implementados.
  - Confiança: 🟢

- [ ] **T-13 — Implementar actions documentais e de convites em `ContratoViewSet`**
  - Origem no legado: `backend/apps/contratos/views.py:168-392`
  - Critério de pronto: Actions `upload_documento`, `deletar_documento`, `download_documento`, `verificar_documento`, `atualizar_emails`, `reenviar_convite_email` (defeito a corrigir: adicionar imports faltantes de `timedelta` e `ContratoEmailNotificacaoSerializer` — `questions.md#pergunta-11`) e `reenviar_aceite` (ocultando tokens em `DEBUG=False` e para não-admins — `questions.md#pergunta-14.1`) implementadas com restrição administrativa a `EMPRESA_ADMIN` (`questions.md#pergunta-5.2`).
  - Confiança: 🟢

- [ ] **T-14 — Implementar actions de extrato e auditoria em `ContratoViewSet`**
  - Origem no legado: `backend/apps/contratos/views.py:393-568`
  - Critério de pronto: Actions `auditar_relatorio`, `extrato_pdf`, `destinatarios_extrato`, `enviar_extrato_email`, `auditoria`, `trilha_forense` (com filtro `?nivel=` e paginação), `verificar_integridade` (HTTP 200/409) e `extrato` implementadas.
  - Confiança: 🟢

- [ ] **T-15 — Implementar views públicas sem autenticação (`AceiteContratoView`, `ConfirmarEmailNotificacaoView`, `RecusarEmailNotificacaoView`)**
  - Origem no legado: `backend/apps/contratos/views.py:570-708`
  - Critério de pronto: Views com `authentication_classes=[]` e `AllowAny`, tratando `GET`/`POST` de aceite 30d (200/404/409/410) e confirmação/recusa de e-mail 15d (200/404/410).
  - Confiança: 🟢

- [ ] **T-16 — Implementar views de governança forense (`/api/v1/auditoria/`)**
  - Origem no legado: `backend/apps/contratos/views.py:710-845`
  - Critério de pronto: `PainelIntegridadeAuditoriaView`, `AuditDailySealListView` (filtros `particao` e `limite`, default 100) e `ExecutarAuditoriaDiariaView` (selagem + verificação com `latencia_ms`) restritas a `IsEmpresaAdmin`.
  - Confiança: 🟢

- [ ] **T-17 — Configurar roteamento (`urls.py`, `urls_auditoria.py`) e Django Admin**
  - Origem no legado: `backend/apps/contratos/urls.py:1-17`, `urls_auditoria.py:1-12`, `admin.py:1-28`, `apps.py:1-5`, `backend/config/urls.py:36, 43`
  - Critério de pronto: Rotas `/api/v1/contratos/` e `/api/v1/auditoria/` registradas e `ContratoAdmin`, `ContratoPDFAdmin` e `AceiteLinkAdmin` configurados.
  - Confiança: 🟢

- [ ] **T-18 — Implementar comando CLI `enviar_extratos_mensais`**
  - Origem no legado: `backend/apps/contratos/management/commands/enviar_extratos_mensais.py:1-144`
  - Critério de pronto: Comando suportando `--mes`, `--ano`, `--contrato-id` e `--forcar`, filtrando contratos `ATIVO` com ciclos aceitos ou movimentação de saldo no mês e enviando PDF `MENSAL_AUTOMATICO`.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Testes de criação, numeração `CT-YYYY-NNNN`, bloqueio de exclusão/edição encerrada e encerramento (`cancelar`/`concluir`)**
  - Origem no legado: `backend/tests/test_contratos_features.py`, `backend/tests/test_api_endpoints.py`
  - Critério de pronto: Cobre criação (201), `DELETE` bloqueado (400), edição bloqueada em `concluido`/`cancelado` (400), `cancelar` com justificativa `< 5` chars (400) e `>= 5` (200), e `concluir` (200). 🟢
- [ ] **TT-02 — Testes de aceite eletrônico público 30d e reenvio**
  - Origem no legado: `backend/tests/test_contratos_features.py`, `backend/tests/test_api_endpoints.py`
  - Critério de pronto: Cobre `GET` público, `POST` ativando contrato (200), reuso (409), expirado (410), token inválido (404) e `reenviar_aceite`. 🟢
- [ ] **TT-03 — Testes do cofre documental (limites 5 docs / 25 MB / extensões, download, exclusão e SHA-256)**
  - Origem no legado: `backend/tests/test_contratos_features.py`
  - Critério de pronto: Cobre upload, rejeição no 6º documento, extensão inválida, > 25 MB, exclusão por `EMPRESA_ADMIN` com justificativa, download e `verificar_documento` (íntegro vs adulterado). 🟢
- [ ] **TT-04 — Testes de opt-in de e-mails (15d) e `reenviar_convite_email`**
  - Origem no legado: `backend/tests/test_contratos_features.py`
  - Critério de pronto: Cobre `atualizar_emails`, `confirmar_email` (200 e 410 expirado), `recusar_email` e `reenviar_convite_email` (validando correção do defeito dos imports faltantes em `views.py` — `questions.md#pergunta-11`). 🟢
- [ ] **TT-05 — Testes de migração de saldo e compensação de débito na abertura do contrato**
  - Origem no legado: `backend/tests/test_migracao_saldo.py`
  - Critério de pronto: Cobre `resgatar_saldo_*` e `compensar_debito_*` em `criar_contrato`, criação de `ContratoAuditLog`, `ForensicAuditLog` N1 e notificações com supressão do autor. 🟢
- [ ] **TT-06 — Testes de Extrato Oficial PDF Dual-Engine, Raio-X, Branding e Google Drive**
  - Origem no legado: `backend/tests/test_extrato_pdf.py`, `backend/tests/test_branding.py`, `backend/tests/test_storage_hibrido_drive.py`
  - Critério de pronto: Cobre `extrato` JSON com Raio-X, `extrato_pdf` (headers, `ExtratoOficialGerado`, fallback ReportLab/pydyf), `destinatarios_extrato`, `enviar_extrato_email`, branding singleton e sync Drive. 🟢
- [ ] **TT-07 — Testes de Auditoria Forense RFC 8785, imutabilidade (ORM + trigger) e endpoints `/api/v1/auditoria/`**
  - Origem no legado: `backend/tests/test_forensic_hash_chaining.py`, `backend/tests/test_audit_immutability_trigger.py`, `backend/tests/test_audit_integrity_verifier.py`, `backend/tests/test_audit_api_endpoints.py`, `backend/tests/test_audit_daily_seal_api.py`
  - Critério de pronto: Cobre encadeamento multi-partição, `select_for_update`, detecção de adulteração (HTTP 409), bloqueio de `update`/`delete` (ORM + trigger), `painel_integridade`, `selos_diarios` e `executar_diaria`. 🟢
- [ ] **TT-08 — Testes do comando CLI `enviar_extratos_mensais`**
  - Origem no legado: `backend/apps/contratos/management/commands/enviar_extratos_mensais.py`
  - Critério de pronto: Cobre execução padrão (mês anterior), `--mes`/`--ano`/`--contrato-id`, skip sem movimentação e `--forcar`. 🟡

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar sequência de migrations `0001` a `0010` de `contratos`**
  - Origem no legado: `backend/apps/contratos/migrations/0001_initial.py` até `0010_alter_contratoauditlog_tipo_evento_and_more.py`
  - Critério de pronto: Todas as tabelas (`shm_contrato`, `shm_contrato_documento`, `shm_contrato_pdf`, `shm_contrato_audit_log`, `shm_forensic_audit_trail`, `shm_audit_daily_seal`, `shm_aceite_link`, `shm_contrato_email_notificacao`, `shm_extratos_oficiais`) criadas após `clientes` (`0005`) e com trigger `trg_forensic_audit_immutable` ativo em PostgreSQL. 🟢

## Ordem Sugerida
1. **T-01, T-02, T-03, T-04 e TM-01** primeiro (modelos base e estrutura forense imutável, já que `clientes.services`, `pedidos`, `ciclos` e `saldo` dependem de `Contrato` e `ForensicAuditService`).
2. **T-06** (`ForensicAuditService`) antes dos serviços de domínio que emitem eventos N1 (`clientes`, `ciclos`, `saldo`, `contratos`).
3. **T-05, T-07, T-08, T-09, T-10 e T-11** (serializers, regras contratuais, documentos, e-mails e compilador PDF).
4. **T-12, T-13, T-14, T-15, T-16, T-17 e T-18** (views, rotas, Admin e CLI), seguidos pelos testes **TT-01..TT-08**.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢)
- **Defeito a corrigir em `reenviar_convite_email` (`questions.md#pergunta-11`, 2026-12-16):** Importar `timedelta` e `ContratoEmailNotificacaoSerializer` em `backend/apps/contratos/views.py`. 🟢
- **Extrato Oficial PDF e `creditos_migrados` (`questions.md#pergunta-13`, 2026-12-16):** (1) Definir o código impresso no PDF como código de verificação/conteúdo distinto do `hash_final` SHA-256 do binário em disco; (2) incluir timestamp/UUID no caminho em `MEDIA_ROOT` para evitar sobrescrita no mesmo mês; (3) unificar o cálculo de `creditos_migrados` entre `ContratoSerializer` e `obter_dados_extrato`. 🟢
- **Governança de envio de extrato (`questions.md#pergunta-16.1`, 2026-12-16):** `NotificacaoConfigService` deve governar `enviar_extrato_oficial_email`, respeitando `ativo=True` em `ContratoEmailNotificacao` e validando destinatários vinculados. 🟢
- **RBAC, sigilo de tokens, forense N1 *fail-closed* e estados terminais (`questions.md#pergunta-5.2, 5.3 e 14`, 2026-12-16):** Ocultar `aceite_token` e `destinatarios[].token` quando `DEBUG=False` e para perfis não administrativos; estender `ForensicAuditService` (N1, *fail-closed*) a criação, edição, cancelamento, conclusão, aceite e documentos; bloquear transições entre `concluido` ↔ `cancelado` e exigir ausência de pedidos/ciclos em aberto; restringir ações administrativas a `EMPRESA_ADMIN` e manter leitura de auditoria/extrato para `CLIENTE_ANALISTA`. 🟢
- **Atomicidade na criação com migração/compensação (`questions.md#pergunta-15.4`, 2026-12-16):** Falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar `ContratoService.criar_contrato` via rollback completo. 🟢
