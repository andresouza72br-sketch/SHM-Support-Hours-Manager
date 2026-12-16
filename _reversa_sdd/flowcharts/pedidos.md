# Fluxograma Geral — Módulo `pedidos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/pedidos/views.py`, `services.py`, `models.py`, `urls.py`)

```mermaid
flowchart TD
    A["Requisição /api/v1/pedidos/"] --> B{"Operação"}

    B -->|"GET lista / ?contrato=ids"| C["PedidoViewSet.get_queryset: filtra por is_empresa ou cliente_id"]
    C --> D["Ordena por STATUS_ORDER -> PRIORITY_ORDER -> -criado_em"]

    B -->|"GET /kanban/"| E["Agrupa queryset em 6 colunas (exclui cancelado)"]

    B -->|"POST criar pedido"| F["PedidoService.criar_pedido: OSYYYYMMNNNN + até 10 anexos"]
    F --> G["Signal post_save AnexoPedido: SHA-256 + sync Google Drive"]
    F --> H["NotificacaoService.notificar_novo_pedido"]

    B -->|"POST /id/adicionar_anexos/"| I["PedidoService.adicionar_anexos_ao_pedido (teto 10 anexos)"]
    I --> G

    B -->|"GET /status_storage/ ou POST /sincronizar_storage/"| J["Consulta/reexecuta RegistroSincronizacaoDrive (pedidos.AnexoPedido)"]

    B -->|"DELETE AnexoPedido"| K["Signal post_delete: expurga arquivo no Google Drive e disco VPS"]
```
