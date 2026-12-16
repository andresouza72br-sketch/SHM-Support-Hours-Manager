# Fluxograma por Função — `ClienteService.excluir_cliente`

> Arquivo: `backend/apps/clientes/services.py:124-233`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["excluir_cliente(cliente, justificativa, usuario, ip, ua) [@transaction.atomic]"] --> B{"cliente.contratos.count() > 0?"}
    B -->|"Sim"| C["Lança ValidationError (contratos vinculados)"]
    B -->|"Não"| D{"cliente.pedidos.count() > 0?"}
    D -->|"Sim"| E["Lança ValidationError (pedidos vinculados)"]
    D -->|"Não"| F{"len(justificativa.strip()) >= 10?"}
    F -->|"Não"| G["Lança ValidationError (justificativa mínima 10 chars)"]
    F -->|"Sim"| H["Grava ClienteAuditLog (tipo_evento=EXCLUSAO)"]
    H --> I["ForensicAuditService.registrar_evento('CLIENTE_EXCLUSAO', N1, particao='cliente:id')"]
    I -->|"Exceção forense"| J["Aborta transação e propaga erro"]
    I -->|"Sucesso"| K["Cria Notification in-app para EMPRESA_ADMIN ativos (exceto autor)"]
    K --> L["Executa cliente.delete() e retorna (nome_cliente, justificativa_limpa)"]
```
