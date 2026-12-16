# Mapeamento do Legado — Módulo `pedidos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/pedidos/models.py` | 1–134 | `StatusPedido` (L14–21), `PrioridadePedido` (L23–27), `Pedido` (L29–74), `AnexoPedido` (L76–88), signal `disparar_sincronizacao_anexo_pedido` (L91–114), signal `remover_arquivo_fisico_anexo_pedido` (L117–134) |
| `backend/apps/pedidos/services.py` | 1–141 | `PedidoService` (`gerar_protocolo` L12–31, `resolver_cliente_para_pedido` L34–40, `criar_pedido` L43–93, `adicionar_anexos_ao_pedido` L96–117, `sincronizar_status_pedido` L120–141) |
| `backend/apps/pedidos/views.py` | 1–158 | `STATUS_ORDER` (L10–20), `PRIORITY_ORDER` (L22–29), `PedidoViewSet` (`get_serializer_class` L34–37, `perform_create` L39–59, `adicionar_anexos` L61–76, `status_storage` L78–96, `sincronizar_storage` L98–116, `get_queryset` L118–140, `kanban` L142–158) |
| `backend/apps/pedidos/serializers.py` | 1–84 | `AnexoPedidoSerializer` (L4–21), `PedidoListSerializer` (L23–60), `PedidoDetailSerializer` (L62–84) |
| `backend/apps/pedidos/urls.py` | 1–7 | `DefaultRouter` registrando `PedidoViewSet` em `/api/v1/pedidos/` |
| `backend/apps/pedidos/admin.py` | 1–18 | `AnexoPedidoInline`, `PedidoAdmin`, `AnexoPedidoAdmin` |
| `backend/apps/pedidos/apps.py` | 1–5 | `PedidosConfig` |
| `backend/apps/pedidos/migrations/0001_initial.py` | 1–57 | Criação inicial de `Pedido` e `AnexoPedido` |
| `backend/apps/pedidos/migrations/0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more.py` | 1–37 | Adição de `hash_sha256` em `AnexoPedido` e atualização do modelo |
