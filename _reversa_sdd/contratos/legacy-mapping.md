# Mapeamento do Legado — Módulo `contratos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/contratos/models.py` | 1–528 | `EXTENSOES_PERMITIDAS_DOCUMENTO` (L12–14), enums (L16–58, 246–249, 481–484), `ContratoQuerySet` (L61–79), `Contrato` (L82–173), `ContratoDocumento` (L174–208), `ContratoPDF` (L209–216), `ContratoAuditLog` (L217–244), `ForensicAuditLogQuerySet` (L252–261), `ForensicAuditLog` (L264–372), `AuditDailySeal` (L374–396), `AceiteLink` (L397–408), `ContratoEmailNotificacao` (L410–472), `ExtratoOficialGerado` (L487–528) |
| `backend/apps/contratos/services.py` | 1–883 | `ContratoService` (`gerar_numero` L18–45, `criar_contrato` L49–193, `notificar_e_auditar_migracao_saldo` L196–306, `notificar_e_auditar_compensacao_debito` L309–419, `formalizar_aceite` L423–523, `obter_dados_extrato` L526–721), `ContratoDocumentoService` (`adicionar_documento` L727–786, `excluir_documento` L790–823, `verificar_integridade` L826–883) |
| `backend/apps/contratos/forensic_service.py` | 1–343 | `ForensicAuditService` (`validar_justificativa_n1` L37–46, `resolver_particao` L49–62, `registrar_evento` L65–207, `verificar_integridade_particao` L210–305, `selar_particao_diaria` L308–343) |
| `backend/apps/contratos/pdf_service.py` | 1–818 | `ExtratoPdfService` (`_obter_logo_base64` L29–47, `_compilar_pdf_reportlab` L50–485, `_compilar_pdf_fallback` L488–616, `compilar_html_para_pdf` L619–636, `gerar_extrato_pdf` L639–818) |
| `backend/apps/contratos/email_service.py` | 1–1548 | `ContratoEmailNotificacaoService` (convite opt-in 15d L42–391, aceite contrato 30d L394–650, contrato ativado L653–930, migração saldo L933–1126, compensação débito L1129–1318, extrato oficial L1321–1546) |
| `backend/apps/contratos/views.py` | 1–845 | `_is_gerente_do_contrato` (L34–48), `ContratoViewSet` (L51–568), `AceiteContratoView` (L570–620), `ConfirmarEmailNotificacaoView` (L623–684), `RecusarEmailNotificacaoView` (L687–707), `PainelIntegridadeAuditoriaView` (L710–747), `AuditDailySealListView` (L750–771), `ExecutarAuditoriaDiariaView` (L774–845) |
| `backend/apps/contratos/serializers.py` | 1–280 | `ContratoPDFSerializer`, `ContratoDocumentoSerializer`, `ContratoAuditLogSerializer`, `ContratoEmailNotificacaoSerializer`, `ContratoSerializer`, `ForensicAuditLogSerializer`, `AuditDailySealSerializer` |
| `backend/apps/contratos/urls.py` | 1–17 | Rotas `/api/v1/contratos/` (`aceite/<token>/`, `confirmar_email/<token>/`, `recusar_email/<token>/`, router) |
| `backend/apps/contratos/urls_auditoria.py` | 1–12 | Rotas `/api/v1/auditoria/` (`painel_integridade/`, `selos_diarios/`, `executar_diaria/`) |
| `backend/apps/contratos/management/commands/enviar_extratos_mensais.py` | 1–144 | Management command `enviar_extratos_mensais` |
| `backend/apps/contratos/migrations/0008_forensic_audit_trail_and_trigger.py` | 1–106 | Criação de `ForensicAuditLog`, `AuditDailySeal` e trigger PostgreSQL `trg_forensic_audit_immutable` |
| `backend/apps/contratos/admin.py` | 1–28 | `ContratoAdmin`, `ContratoPDFAdmin`, `AceiteLinkAdmin` |
| `backend/apps/contratos/apps.py` | 1–5 | `ContratosConfig` |
