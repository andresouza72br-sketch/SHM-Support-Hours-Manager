# Fluxograma — Regra de Supressão para o Autor (`nao_enviar_autor`)

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/notificacoes/config_service.py:660-702`, `services.py:89-92,155-158,401-404,420-429`)

```mermaid
flowchart TD
    A["Ação disparada por autor autenticado"] --> B["NotificacaoConfigService.resolver_destinatarios_evento"]
    B --> C{"cfg.nao_enviar_autor == True?"}
    C -->|"Sim"| D["Remove autor de destinatarios_usuarios e autor.email de emails_cc_filtrados"]
    C -->|"Não"| E["Mantém autor em destinatarios_usuarios e CCs"]
    D --> F["NotificacaoService prepara Notification (in-app)"]
    E --> F
    F --> G["Filtro hardcoded no in-app: remove dest.id == autor.id mesmo se nao_enviar_autor=False"]
    G --> H{"Evento de ciclo com email_grupo?"}
    H -->|"Sim"| I["_obter_destinatarios_email_por_grupo usa nao_enviar_autor para descartar autor do e-mail"]
    H -->|"Não"| J["Usa destinatarios_set (já filtrado conforme nao_enviar_autor) para e-mail"]
```
