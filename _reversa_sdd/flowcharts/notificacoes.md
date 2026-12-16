# Fluxograma Geral — Módulo `notificacoes`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/notificacoes/apps.py`, `config_service.py`, `services.py`, `views.py`)

```mermaid
flowchart TD
    A["Evento de domínio ou API /api/v1/notificacoes/"] --> B{"Origem"}
    B -->|"Boot Django (NotificacoesConfig.ready)"| C["Thread daemon -> garante 35 configs -> verifica expiração -> cron 08:00"]
    B -->|"NotificacaoService (pedido, ciclo, comentário, saldo, expiração)"| D["Registra TimelineEvent (quando aplicável) + consulta NotificacaoConfigService"]
    D --> E["Resolve canais (ativo_email / ativo_in_app), papéis e CCs"]
    E --> F["bulk_create em Notification (in-app) + EmailMultiAlternatives HTML/texto"]
    B -->|"REST /notificacoes/ (IsAuthenticated)"| G["Lista do próprio usuário + marcar_lida / marcar_todas_lidas"]
    B -->|"REST /timeline/ (IsAuthenticated)"| H["Lista TimelineEvent (filtro opcional ?pedido=)"]
    B -->|"REST /configuracoes-notificacoes/ (is_empresa / is_staff)"| I["CRUD matriz de eventos + resetar-padroes + testar-disparo"]
```
