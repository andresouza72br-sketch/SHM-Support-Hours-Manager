# Módulo `notificacoes` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-NOT-01 — `TimelineViewSet` sem isolamento multi-tenant expõe eventos e dados forenses entre clientes
- **Evidência:** `backend/apps/notificacoes/views.py:25-34`, `backend/apps/notificacoes/serializers.py:4-10`, `backend/config/settings.py:185-187` 🟢
- **Comportamento atual:** `TimelineViewSet` usa apenas a permissão global `IsAuthenticated` e `queryset = TimelineEvent.objects.select_related("autor", "pedido", "ciclo").all()`, sem filtrar por `pedido__cliente_id=request.user.cliente_id` quando `not request.user.is_empresa`. Qualquer usuário de cliente autenticado pode listar ou consultar `GET /api/v1/notificacoes/timeline/` e `?pedido=<id_outro_cliente>` e visualizar descrições operacionais, `autor_nome`, `ip_origem` e `user_agent` de outros tenants. 🟢
- **Severidade / Impacto:** Alta — **Spec alvo (`questions.md#pergunta-10`, 2026-12-16):** restringir `TimelineViewSet` ao tenant do usuário (`pedido__cliente_id`). 🟢

### EC-NOT-02 — `NotificationViewSet` expõe `ModelViewSet` completo com `usuario` gravável (forjamento de notificações)
- **Evidência:** `backend/apps/notificacoes/views.py:7-11`, `backend/apps/notificacoes/serializers.py:12-16` 🟢
- **Comportamento atual:** `NotificationViewSet` herda `viewsets.ModelViewSet` e `NotificationSerializer` usa `fields = "__all__"` com `read_only_fields = ["id", "criado_em", "atualizado_em"]`. Embora `get_queryset()` filtre `usuario=self.request.user` para `GET`/`PATCH`/`DELETE`, qualquer usuário autenticado pode enviar `POST /api/v1/notificacoes/notificacoes/` informando `"usuario": <id_terceiro>` e criar notificações arbitrárias (com `url` arbitrária) no sininho de outro usuário. 🟢
- **Severidade / Impacto:** Alta — **Spec alvo (`questions.md#pergunta-10`, 2026-12-16):** tornar `NotificationViewSet` somente leitura no CRUD (permitindo apenas `marcar_lida`, `marcar_todas_lidas` e exclusão própria). 🟢

### EC-NOT-03 — `ConfiguracaoNotificacaoViewSet` libera `EMPRESA_TECNICO`, permite `POST`/`DELETE` e sofre truncamento pela paginação (`20` de `35`)
- **Evidência:** `backend/apps/notificacoes/views.py:37-60`, `backend/config/settings.py:194-195`, `frontend/src/api/client.ts:398-402`, `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx:57` 🟢
- **Comportamento atual:** (1) `check_permissions` verifica `is_empresa` ou `is_staff`, concedendo acesso completo a `EMPRESA_TECNICO` em vez de restringir a `EMPRESA_ADMIN`. (2) Por herdar `ModelViewSet`, aceita `POST` (que falha com `IntegrityError` 500 se `codigo` duplicar) e `DELETE` (apagando regras do sistema). (3) Como não define `pagination_class = None`, aplica o `PAGE_SIZE = 20` global de `settings.py`; como `clientService.configuracoesNotificacoes.list()` usa `normalizeArray(r.data)` sem percorrer `next`, a página `ConfiguracoesNotificacoesPage` exibe apenas os primeiros 20 eventos de 35 cadastrados (ocultando 15 eventos das categorias `pedidos`, `ciclos`, `saldo` e `schedule`). 🟢
- **Severidade / Impacto:** Alta — **Spec alvo (`questions.md#pergunta-5.2, 11c`, 2026-12-16):** restringir `ConfiguracaoNotificacaoViewSet` a `EMPRESA_ADMIN`, remover paginação de 20 para exibir os 35 eventos e bloquear `POST`/`DELETE` (defeito a corrigir). 🟢

### EC-NOT-04 — `garantir_configuracoes_padrao()` no startup sobrescreve customizações do admin em `nao_enviar_autor`
- **Evidência:** `backend/apps/notificacoes/config_service.py:580-593`, `backend/apps/notificacoes/apps.py:44-47` 🟢
- **Comportamento atual:** A cada reinício do servidor (`NotificacoesConfig.ready()` → `_executar_automacoes_inicializacao`), `garantir_configuracoes_padrao()` verifica `if not created and "nao_enviar_autor" in item: if cfg.nao_enviar_autor != item["nao_enviar_autor"]: cfg.nao_enviar_autor = item["nao_enviar_autor"]`. Se um administrador alterar `nao_enviar_autor` via API/UI (`PATCH /configuracoes-notificacoes/{id}/`), a alteração é silenciosamente revertida para o padrão de `CONFIGURACOES_PADRAO` no próximo boot do Django. 🟢
- **Severidade / Impacto:** Média / Alta — **Spec alvo (`questions.md#pergunta-11c`, 2026-12-16):** corrigir `garantir_configuracoes_padrao()` no startup para não sobrescrever alterações de `nao_enviar_autor` (defeito a corrigir). 🟢

### EC-NOT-05 — E-mail de eventos de ciclo ignora flags granulares da matriz e in-app impõe supressão hardcoded do autor
- **Evidência:** `backend/apps/notificacoes/services.py:89-92, 155-158, 184-209, 397-431`, `backend/tests/test_configuracoes_notificacoes.py:322-346` 🟢
- **Comportamento atual:** Em `NotificacaoService.notificar_evento_ciclo`, quando `payload.get("email_grupo")` está definido (7 dos 8 eventos), os destinatários principais do e-mail são obtidos via `_obter_destinatarios_email_por_grupo(...)` ignorando os toggles granulares da matriz (`notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum`), que passam a afetar apenas o canal in-app e a deduplicação de CCs. Em paralelo, no canal in-app (`notificar_novo_pedido`, `notificar_novo_comentario`, `notificar_evento_ciclo`), um filtro hardcoded descarta `dest.id == autor.id` mesmo quando `nao_enviar_autor=False`. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-16.1`, 2026-12-16):** `NotificacaoConfigService` deve governar os canais de e-mail em `notificar_evento_ciclo` (além de `enviar_extrato_oficial_email`). 🟢

### EC-NOT-06 — Fallback silencioso para `_obter_destinatarios_envolvidos` quando `dests_cfg` retorna conjunto vazio
- **Evidência:** `backend/apps/notificacoes/services.py:146, 394` *(em contraste com `services.py:79-80`)* 🟢
- **Comportamento atual:** Enquanto `notificar_novo_pedido` verifica `if cfg` antes de recorrer a `_obter_destinatarios_envolvidos`, `notificar_novo_comentario` (`services.py:146`) e `notificar_evento_ciclo` (`services.py:394`) executam `destinatarios_set = dests_cfg if dests_cfg else NotificacaoService._obter_destinatarios_envolvidos(...)`. Como `set()` vazio é falsy em Python, se um administrador desmarcar todos os papéis de `ConfiguracaoNotificacao` (mantendo apenas `emails_cc` ou `emails_adicionais`), ou se o único usuário elegível for o próprio `autor` descartado por `nao_enviar_autor=True`, `dests_cfg` vem vazio e o código dispara o fallback notificando todos os usuários da empresa e do cliente. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-16.2`, 2026-12-16):** com `dests_cfg` vazio, suprimir o envio sem aplicar fallback para `_obter_destinatarios_envolvidos`. 🟢

### EC-NOT-07 — `renderizar_email_transacional` sem escape HTML e rodapé fixo de "7 dias"
- **Evidência:** `backend/apps/notificacoes/email_templates.py:5-51` 🟢
- **Comportamento atual:** `renderizar_email_transacional` interpola diretamente `{assunto}`, `{mensagem_texto}`, `{link_final}` e `{cta_texto}` em uma f-string HTML sem aplicar `django.utils.html.escape`. Conteúdos fornecidos por usuários (ex.: `pedido.assunto`, `pedido.descricao`, `comentario.texto`, `justificativa`) podem injetar tags HTML arbitrárias no corpo do e-mail. Além disso, quando `rodape_texto` não é informado, o template exibe sempre `"Validade do link de ação: 7 dias a partir da emissão."`, mesmo em e-mails sem magic link (ex.: alertas de saldo, expiração, comentários ou testes de disparo). 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-16.3`, 2026-12-16):** aplicar escape HTML na mensagem e tornar dinâmico o rodapé fixo de `"7 dias"`. 🟢

### EC-NOT-08 — `_enviar_email` com `fail_silently=True` mascara erros SMTP e descarta envios CC-only
- **Evidência:** `backend/apps/notificacoes/services.py:669-705`, `backend/apps/notificacoes/views.py:120-155` 🟢
- **Comportamento atual:** `_enviar_email` chama `msg.send(fail_silently=True)` (`services.py:701`). Em `ConfiguracaoNotificacaoViewSet.testar_disparo` (`views.py:120-155`), o bloco `try/except` nunca captura falhas de conexão/autenticação SMTP porque `fail_silently=True` suprime a exceção dentro de `send()`, fazendo o endpoint retornar HTTP 200 `"status": "sucesso"` mesmo quando o e-mail não foi entregue. Adicionalmente, `if not emails_destino: return` (`services.py:670-671`) impede o envio quando há apenas endereços em `cc` (ex.: `emails_adicionais` configurado sem usuários nos papéis marcados) — inclusive em `notificar_novo_comentario` (`services.py:172`), que também condiciona o envio a `and destinatarios_set`. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-16.3`, 2026-12-16):** permitir envio `CC-only` e desativar `fail_silently=True` em `testar-disparo`. 🟢

### EC-NOT-09 — Thread daemon no `AppConfig.ready` em múltiplos workers e idempotência textual em `verificar_expiracao_contratos`
- **Evidência:** `backend/apps/notificacoes/apps.py:30-99`, `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py:46-59` 🟢
- **Comportamento atual:** Como o agendador diário das 08:00 AM roda em uma `threading.Thread(daemon=True)` iniciada por `NotificacoesConfig.ready()` sem lock distribuído/arquivo ou processo worker dedicado, cada worker Gunicorn em produção inicia sua própria thread executando `garantir_configuracoes_padrao` e `verificar_expiracao_contratos` simultaneamente no boot e às 08:00 AM. A verificação de idempotência em `verificar_expiracao_contratos.py:49-54` usa `descricao__contains=f"{dias_restantes} dias"` sem lock transacional (sujeita a condição de corrida entre workers paralelos e colisões de substring como `"5 dias"` em `"15 dias"`), e depende de `ContratoAuditLog` criado com sucesso para evitar reenvios. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-18.1`, 2026-12-16):** substituir a thread daemon em `NotificacoesConfig.ready()` por tarefa agendada única em serviço periódico dedicado no `docker-compose.prod.yml`. 🟢

### EC-NOT-10 — `ConfiguracaoNotificacao` fora do Admin, `agendamento` fora de `select_related` e 4 eventos órfãos na matriz
- **Evidência:** `backend/apps/notificacoes/admin.py:1-15`, `backend/apps/notificacoes/views.py:27`, `backend/apps/notificacoes/config_service.py:10-24, 415-445, 463-477` 🟢
- **Comportamento atual:** (1) `ConfiguracaoNotificacao` não está registrada no Django Admin (`admin.py` registra apenas `TimelineEvent` e `Notification`). (2) `TimelineViewSet.queryset` faz `select_related("autor", "pedido", "ciclo")`, omitindo `"agendamento"` adicionado na migration `0005`. (3) Quatro códigos presentes em `CONFIGURACOES_PADRAO` (`AUTH_MAGIC_LOGIN`, `CONTRATO_EXPIRADO`, `CONTRATO_DOCUMENTO_EXCLUSAO`, `PEDIDO_CANCELAMENTO`) não possuem nenhuma chamada correspondente a `NotificacaoConfigService` nos módulos consumidores (`accounts`, `contratos`, `pedidos`), fazendo com que alterações nessas 4 regras na matriz administrativa não produzam efeito em runtime. 🟢
- **Severidade / Impacto:** Baixa / Média (inconsistência entre catálogo visível de regras e regras efetivamente aplicadas em runtime). 🟢
