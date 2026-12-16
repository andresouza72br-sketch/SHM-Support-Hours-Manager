# Fluxograma por Função — `PedidoService.sincronizar_status_pedido`

> Arquivo: `backend/apps/pedidos/services.py:120-141`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["sincronizar_status_pedido(pedido) [@transaction.atomic]"] --> B{"ciclos.exists()?"}
    B -->|"Não"| C["novo_status = ABERTO"]
    B -->|"Sim"| D{"Existe ciclo AGUARDANDO_APROVACAO?"}
    D -->|"Sim"| E["novo_status = AGUARDANDO_APROVACAO"]
    D -->|"Não"| F{"Existe ciclo AGUARDANDO_ACEITE?"}
    F -->|"Sim"| G["novo_status = AGUARDANDO_ACEITE"]
    F -->|"Não"| H{"Existe ciclo EM_EXECUCAO ou APROVADO?"}
    H -->|"Sim"| I["novo_status = EM_EXECUCAO"]
    H -->|"Não"| J{"Existe ciclo ORCADO?"}
    J -->|"Sim"| K["novo_status = EM_ORCAMENTO"]
    J -->|"Não"| L{"Todos os ciclos em ACEITO ou CANCELADO?"}
    L -->|"Sim"| M["novo_status = CONCLUIDO"]
    L -->|"Não"| N["novo_status = ABERTO (fallback)"]
    C --> O{"pedido.status != novo_status?"}
    E --> O
    G --> O
    I --> O
    K --> O
    M --> O
    N --> O
    O -->|"Sim"| P["Atualiza pedido.status e atualizado_em"]
    O -->|"Não"| Q["Sem alterações"]
```
