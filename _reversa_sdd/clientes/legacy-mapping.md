# Mapeamento do Legado — Módulo `clientes`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO

| Arquivo | Linhas | Elementos Principais |
|---|---|---|
| `backend/apps/clientes/models.py` | 1–212 | `TipoCliente` (L9–11), `StatusCliente` (L13–17), `TipoEventoClienteAudit` (L19–23), `validar_cnpj` (L25–41), `validar_cpf` (L43–57), `Cliente` (L59–146), `ClienteAceiteLink` (L149–174), `ClienteAuditLog` (L177–212) |
| `backend/apps/clientes/services.py` | 1–329 | `ClienteService.formalizar_aceite` (L23–120), `excluir_cliente` (L124–233), `reenviar_aprovacao_cliente` (L236–253), `criar_colaborador_com_convite` (L257–309), `reenviar_convite_usuario` (L312–329) |
| `backend/apps/clientes/email_service.py` | 1–271 | `ClienteUsuarioEmailService.gerar_corpo_email_convite` (L12–100), `enviar_convite_usuario` (L103–128), `gerar_corpo_email_aprovacao_cliente` (L131–234), `enviar_email_aprovacao_cliente` (L237–270) |
| `backend/apps/clientes/views.py` | 1–451 | `ClienteViewSet` (L35–396: `excluir`, `sincronizar_drive`, `trocar_email_drive`, `reenviar_aprovacao`, `atualizar_perfil`, `usuarios`, `usuario_detail`, `reenviar_convite`, `alternar_status`), `AceiteClienteView` (L399–451) |
| `backend/apps/clientes/serializers.py` | 1–226 | `ClienteUserSerializer` (L6–28), `ClienteUserCreateSerializer` (L31–45), `ClienteUserUpdateSerializer` (L48–56), `ClienteSerializer` (L59–164), `ClienteAprovacaoDetailSerializer` (L167–226) |
| `backend/apps/clientes/urls.py` | 1–11 | Rotas `/api/v1/clientes/` (`aprovacao/<uuid:token>/`, `aceite/<uuid:token>/`, router `ClienteViewSet`) |
| `backend/apps/clientes/admin.py` | 1–23 | `ClienteAdmin`, `ClienteAceiteLinkAdmin`, `ClienteAuditLogAdmin` (somente leitura) |
| `backend/apps/clientes/apps.py` | 1–5 | `ClientesConfig` |
