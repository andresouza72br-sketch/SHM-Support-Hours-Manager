# Fluxograma por Função — `CicloMagicLinkService.resolver_magic_link` e `processar_acao`

> Arquivo: `backend/apps/ciclos/services.py:488-695`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["MagicLinkCicloView GET/POST /api/v1/ciclos/publico/token/"] --> B["resolver_magic_link(token)"]
    B --> C{"Encontrado em CicloMagicLink?"}
    C -->|"Não"| D{"Encontrado em Ciclo.token_acesso (legado)?"}
    D -->|"Não"| E["Retorna 404 Token inválido"]
    D -->|"Sim"| F["Cria CicloMagicLink retrocompatível"]
    C -->|"Sim"| G{"POST processar_acao?"}
    F --> G
    G -->|"acao in [rejeitar, recusar]"| H["Retorna 403 exclusivo via app"]
    G -->|"magic_link.usado == True"| I["Retorna 409 já consumido"]
    G -->|"now() > magic_link.expira_em"| J["Retorna 410 expirado (7 dias)"]
    G -->|"Válido"| K{"Qual acao?"}
    K -->|"aprovar"| L["CicloService.aprovar_orcamento(metodo=MAGIC_LINK)"]
    K -->|"aceitar"| M["CicloService.aceitar_ciclo(metodo=MAGIC_LINK, justificativa_excedente)"]
    K -->|"avaliar"| N["CicloService.registrar_avaliacao(via_magic_link=True)"]
    K -->|"Outra"| O["Retorna 400 Ação inválida"]
    L --> P["Marca magic_link.usado=True, usado_em, usado_ip, usado_user_agent"]
    M --> P
    N --> P
    P --> Q["Retorna 200 payload com saldo/contrato"]
```
