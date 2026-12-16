# Fluxograma por Função — `CicloService.aceitar_ciclo` e `validar_tolerancia_horas`

> Arquivo: `backend/apps/ciclos/services.py:214-369`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["aceitar_ciclo(ciclo, usuario, ip, ua, metodo, justificativa_excedente) [@transaction.atomic]"] --> B{"horas_estimadas > 0?"}
    B -->|"Sim"| C["limite = horas_estimadas * 1.30"]
    B -->|"Não"| G["excesso = False"]
    C --> D{"horas_realizadas > limite?"}
    D -->|"Não"| G
    D -->|"Sim"| E{"justificativa_excedente.strip() preenchida?"}
    E -->|"Não"| F["Levanta ValidationError (trava de +30%)"]
    E -->|"Sim"| H["excesso = True"]
    G --> I["Atualiza Ciclo para ACEITO + aceito_em/por/ip/ua/metodo"]
    H --> I
    I --> J{"excesso == True e possui contrato?"}
    J -->|"Sim"| K["Cria ContratoAuditLog(ACEITE) + ForensicAuditService.registrar_evento(N1) em try/except"]
    J -->|"Não"| L{"horas_realizadas > 0?"}
    K --> L
    L -->|"Sim"| M["SaldoService.consumir(contrato, horas_realizadas, pedido, ciclo)"]
    L -->|"Não"| N["PedidoService.sincronizar_status_pedido(pedido)"]
    M --> N
    N --> O["Gera CicloMagicLink(AVALIACAO_CICLO): data_termino ou +90 dias"]
    O --> P["NotificacaoService.notificar_evento_ciclo('ciclo_aceito') + enviar_email_avaliacao"]
```
