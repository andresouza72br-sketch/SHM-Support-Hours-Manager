# Fluxograma por Função — `CicloService.registrar_avaliacao`

> Arquivo: `backend/apps/ciclos/services.py:396-483`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["registrar_avaliacao(ciclo, nota, comentario, usuario, ip, ua, via_magic_link) [@transaction.atomic]"] --> B{"ciclo.status == ACEITO?"}
    B -->|"Não"| C["Retorna erro status_invalido"]
    B -->|"Sim"| D{"1 <= int(nota) <= 5?"}
    D -->|"Não"| E["Retorna erro nota_invalida"]
    D -->|"Sim"| F["Resolve avaliador: usuario -> aceito_por -> CLIENTE_GERENTE ativo -> User ativo do cliente"]
    F --> G{"avaliador encontrado?"}
    G -->|"Não"| H["Retorna erro sem_avaliador"]
    G -->|"Sim"| I["AvaliacaoCiclo.objects.update_or_create(ciclo, avaliador, nota, comentario)"]
    I --> J{"Possui contrato?"}
    J -->|"Sim"| K["Cria ContratoAuditLog(AVALIACAO_CICLO)"]
    J -->|"Não"| L["NotificacaoService.notificar_evento_ciclo('ciclo_avaliado')"]
    K --> L
    L --> M["Retorna sucesso + avaliacao + created"]
```
