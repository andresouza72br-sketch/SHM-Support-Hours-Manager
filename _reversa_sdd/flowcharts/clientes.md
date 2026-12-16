# Fluxograma Geral — Módulo `clientes`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/clientes/views.py`, `services.py`, `serializers.py`)

```mermaid
flowchart TD
    A["Requisição /api/v1/clientes/"] --> B{"Operação"}

    B -->|"POST criar cliente (IsEmpresaAdmin)"| C["ClienteSerializer.validate: validar_cnpj / validar_cpf"]
    C --> D["Salva Cliente (pendente_aprovacao) + cria ClienteAceiteLink 7d"]
    D --> E["Envia e-mail CLIENTE_APROVACAO_CADASTRO"]

    B -->|"GET/POST aprovacao/token ou aceite/token (Público)"| F["AceiteClienteView -> ClienteService.formalizar_aceite"]
    F --> G["Ativa Cliente (ativo) + email_verificado=True + notifica"]

    B -->|"DELETE ou POST excluir/ (IsEmpresaAdmin)"| H["ClienteService.excluir_cliente"]
    H --> I["Valida zero contratos/pedidos + justificativa >= 10 + Auditoria Forense N1"]

    B -->|"POST sincronizar_drive / trocar_email_drive"| J["GoogleDriveStorageService + ClienteAuditLog + Notificação Admins"]

    B -->|"GET/POST/PATCH/DELETE usuarios/"| K["Gestão de Colaboradores do Cliente (RBAC + Token 48h)"]
```
