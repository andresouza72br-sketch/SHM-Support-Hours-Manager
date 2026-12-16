# Fluxograma por Função — `PedidoService.criar_pedido`

> Arquivo: `backend/apps/pedidos/services.py:43-93`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["criar_pedido(contrato, assunto, descricao, usuario, prioridade, cliente, arquivos) [@transaction.atomic]"] --> B{"Possui arquivos?"}
    B -->|"Sim"| C{"len(arquivos) > 10?"}
    C -->|"Sim"| D["Levanta ValidationError: Limite máximo de 10 arquivos"]
    C -->|"Não"| E["Valida cada arquivo via validar_arquivo_anexo"]
    B -->|"Não"| F["Verifica parâmetro cliente"]
    E --> F
    F -->|"Ausente"| G["resolver_cliente_para_pedido(usuario, contrato)"]
    F -->|"Presente"| H["PedidoService.gerar_protocolo (OSYYYYMMNNNN)"]
    G --> H
    H --> I["Pedido.objects.create(status=ABERTO)"]
    I --> J["Para cada arquivo: cria AnexoPedido -> post_save SHA-256 + agendar_sincronizacao_arquivo"]
    J --> K["NotificacaoService.notificar_novo_pedido(pedido) em try/except"]
    K --> L["Retorna pedido criado"]
```
