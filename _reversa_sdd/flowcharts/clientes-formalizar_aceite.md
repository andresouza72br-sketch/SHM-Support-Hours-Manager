# Fluxograma por Função — `ClienteService.formalizar_aceite`

> Arquivo: `backend/apps/clientes/services.py:23-120`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["formalizar_aceite(token, ip, user_agent) [@transaction.atomic]"] --> B["Busca ClienteAceiteLink.select_related('cliente')"]
    B --> C{"Link encontrado?"}
    C -->|"Não"| D["Retorna 404 Link não encontrado"]
    C -->|"Sim"| E{"link.usado == True?"}
    E -->|"Sim"| F["Retorna 409 Cadastro já aprovado"]
    E -->|"Não"| G{"now() > link.data_expiracao?"}
    G -->|"Sim"| H["Retorna 410 Prazo de 7 dias expirado"]
    G -->|"Não"| I["Marca link.usado=True, usado_em, usado_ip, usado_user_agent"]
    I --> J["Atualiza Cliente: status=ativo, aprovado_em/por/ip/ua, email_verificado=True"]
    J --> K["NotificacaoConfigService.resolver_destinatarios_evento('CLIENTE_CADASTRO_CONFIRMADO')"]
    K --> L["Cria Notification in-app (bulk_create) + envia e-mail se habilitado"]
    L --> M["Retorna 200 (cliente, link, mensagem)"]
```
