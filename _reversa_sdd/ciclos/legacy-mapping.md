# Mapeamento do Legado — Módulo `ciclos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/ciclos/models.py` | 1–144 | `TipoCiclo` (L9–16), `StatusCiclo` (L18–25), `Ciclo` (L27–84), `TipoAcaoMagicLink` (L86–89), `CicloMagicLink` (L91–114), `AvaliacaoCiclo` (L117–144) |
| `backend/apps/ciclos/services.py` | 1–695 | `CicloService` (`gerar_magic_link` L14–29, `criar_ciclo` L33–45, `apresentar_orcamento` L49–72, `aprovar_orcamento` L76–110, `rejeitar_orcamento` L114–134, `iniciar_execucao` L138–148, `solicitar_aceite` L152–171, `reenviar_magic_link` L175–211, `validar_tolerancia_horas` L214–236, `aceitar_ciclo` L240–369, `recusar_aceite` L373–392, `registrar_avaliacao` L396–483), `CicloMagicLinkService` (`resolver_magic_link` L488–537, `obter_dados_visualizacao` L540–572, `processar_acao` L576–695) |
| `backend/apps/ciclos/views.py` | 1–206 | `CicloViewSet` (`perform_create` L19–23, `referenciar_anexo` L25–50, `desvincular_anexo` L52–70, `apresentar_orcamento` L72–77, `aprovar` L79–85, `rejeitar` L87–94, `iniciar_execucao` L96–100, `solicitar_aceite` L102–106, `reenviar_magic_link` L108–120, `aceitar` L122–139, `recusar` L141–148, `avaliar` L150–168), `MagicLinkCicloView` (L171–206) |
| `backend/apps/ciclos/serializers.py` | 1–45 | `AvaliacaoCicloSerializer` (L6–13), `CicloSerializer` (L16–45) |
| `backend/apps/ciclos/urls.py` | 1–10 | Rota `publico/<uuid:token>/` (`MagicLinkCicloView`) + `DefaultRouter` (`CicloViewSet`) |
| `backend/apps/ciclos/admin.py` | 1–18 | `CicloAdmin` (L5–10), `AvaliacaoCicloAdmin` (L13–18) |
| `backend/apps/ciclos/apps.py` | 1–5 | `CiclosConfig` |
| `backend/apps/ciclos/migrations/0001_initial.py` | 1–47 | Criação inicial de `Ciclo` |
| `backend/apps/ciclos/migrations/0002_ciclo_aceito_ip_ciclo_aceito_metodo_and_more.py` | 1–67 | Campos forenses de aprovação/aceite e criação de `CicloMagicLink` |
| `backend/apps/ciclos/migrations/0003_avaliacaociclo.py` | 1–48 | Criação de `AvaliacaoCiclo` |
| `backend/apps/ciclos/migrations/0004_alter_avaliacaociclo_atualizado_em_and_more.py` | 1–28 | Ajustes de `TimeStampedModel` e campos em `CicloMagicLink`/`AvaliacaoCiclo` |
| `backend/apps/ciclos/migrations/0005_alter_ciclo_tipo.py` | 1–18 | Atualização das escolhas de `TipoCiclo` |
| `backend/apps/ciclos/migrations/0006_ciclo_anexos_pedido.py` | 1–19 | Adição da relação M2M `anexos_pedido` (`shm_ciclo_anexos_pedido`) |
