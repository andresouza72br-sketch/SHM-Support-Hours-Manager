# Fluxograma Geral — Módulo `contratos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/contratos/views.py`, `services.py`, `urls.py`, `urls_auditoria.py`)

```mermaid
flowchart TD
    A["Requisição /api/v1/contratos/ ou /api/v1/auditoria/"] --> B{"Operação"}

    B -->|"POST criar contrato (IsEmpresaAdmin)"| C["ContratoService.criar_contrato: CT-YYYY-NNNN + Saldo"]
    C --> D["Opcional: migra saldo vencido ou compensa débito"]
    D --> E["Cria AceiteLink 30d (gestor_email) + convites e-mail 15d"]

    B -->|"GET/POST aceite/token (Público)"| F["AceiteContratoView -> ContratoService.formalizar_aceite"]
    F --> G["Contrato ativo + ContratoAuditLog + e-mails equipe/cliente"]

    B -->|"POST cancelar / concluir / upload_documento / DELETE documentos"| H["ContratoViewSet (IsEmpresaAdmin) + ContratoAuditLog"]

    B -->|"GET extrato_pdf ou POST enviar_extrato_email"| I["ContratoService.obter_dados_extrato (Raio-X) -> ExtratoPdfService"]
    I --> J["Compila PDF (WeasyPrint/ReportLab/pydyf) + SHA-256 + VPS + Drive"]

    B -->|"GET trilha_forense / verificar_integridade / auditoria/*"| K["ForensicAuditService: verifica Hash Chaining + AuditDailySeal"]
```
