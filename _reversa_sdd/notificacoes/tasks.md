# Módulo `notificacoes` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências base e configurações disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `DEFAULT_FROM_EMAIL`, `FRONTEND_URL`, `TIME_ZONE = "America/Sao_Paulo"` em `backend/config/settings.py`). 🟢
- [ ] Módulos dependentes disponíveis: `core` (`TimeStampedModel`, `custom_exception_handler`), `accounts` (`AUTH_USER_MODEL`, `User`, `UserRole`), `clientes` (`Cliente`), `contratos` (`Contrato`, `StatusContrato`, `ContratoAuditLog`, `TipoEventoContratoAudit`), `pedidos` (`Pedido`), `ciclos` (`Ciclo`) e `schedule` (`Agendamento`). 🟢
- [ ] App `apps.notificacoes` registrado em `INSTALLED_APPS` (`backend/config/settings.py:59`) e roteado em `/api/v1/notificacoes/` (`backend/config/urls.py:42`). 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar models `TimelineEvent`, `Notification`, `ConfiguracaoNotificacao` e enums (`migrations` `0001`–`0005`)**
  - Origem no legado: `backend/apps/notificacoes/models.py:1-86`, `backend/apps/notificacoes/migrations/0001`–`0005`
  - Critério de pronto: Tabelas `shm_timeline_event`, `shm_notification` e `shm_configuracao_notificacao` criadas com `TipoEventoTimeline` (11 choices), `CategoriaNotificacao` (7 choices), campos forenses `ip_origem`/`user_agent`, FK opcional `agendamento`, `nao_enviar_autor`, `emails_adicionais` (`JSONField`) e ordenações padrão configuradas.
  - Confiança: 🟢

- [ ] **T-02 — Implementar matriz declarativa `CONFIGURACOES_PADRAO` (35 eventos) e `NotificacaoConfigService`**
  - Origem no legado: `backend/apps/notificacoes/config_service.py:1-704`
  - Critério de pronto: `CONFIGURACOES_PADRAO` define os 35 códigos nas 7 categorias (incluindo `AUTH_MAGIC_LOGIN` com `bloqueado_edicao=True` e defaults anti-fadiga); `NotificacaoConfigService` provê `garantir_configuracoes_padrao`, `obter_configuracao` e `resolver_destinatarios_evento` com resolução por papéis, `ciclo.operador`, deduplicação de CCs e supressão de `autor` quando `nao_enviar_autor=True`.
  - Confiança: 🟢

- [ ] **T-03 — Implementar template HTML `renderizar_email_transacional` e envio unificado `_enviar_email` / `_extrair_emails_lista`**
  - Origem no legado: `backend/apps/notificacoes/email_templates.py:1-51`, `backend/apps/notificacoes/services.py:590-610, 657-705`
  - Critério de pronto: `renderizar_email_transacional` gera layout HTML responsivo com CTA condicional e rodapé; `_extrair_emails_lista` normaliza listas de strings/dicts/CSV; `_enviar_email` deduplica `to`/`cc`, prefixa `[SHM] `, monta `link_final` com `FRONTEND_URL` e despacha `EmailMultiAlternatives`.
  - Confiança: 🟢

- [ ] **T-04 — Implementar despachos de pedido, comentário e ciclos em `NotificacaoService`**
  - Origem no legado: `backend/apps/notificacoes/services.py:12-453`
  - Critério de pronto: `notificar_novo_pedido`, `notificar_novo_comentario` e `notificar_evento_ciclo` (8 tipos em `_montar_payload_evento_ciclo` e `_obter_destinatarios_email_por_grupo`) gravam `TimelineEvent` forense (com isolamento de erro), criam `Notification` via `bulk_create` (sempre excluindo o autor no sininho) e enviam e-mail com fallbacks de entrega.
  - Confiança: 🟢

- [ ] **T-05 — Implementar alertas de saldo, expiração de contrato e pesquisa de avaliação em `NotificacaoService`**
  - Origem no legado: `backend/apps/notificacoes/services.py:456-587, 613-654`
  - Critério de pronto: `notificar_alerta_saldo` (`80_porcento` / `saldo_esgotado`), `notificar_expiracao_proxima` (com `ContratoAuditLog(ALTERACAO)`) e `enviar_email_avaliacao` (`AVALIACAO_ATENDIMENTO` + magic link) operacionais e integrados com `NotificacaoConfigService`.
  - Confiança: 🟢

- [ ] **T-06 — Implementar serializers `TimelineEventSerializer`, `NotificationSerializer` e `ConfiguracaoNotificacaoSerializer`**
  - Origem no legado: `backend/apps/notificacoes/serializers.py:1-53`
  - Critério de pronto: `TimelineEventSerializer` expõe `autor_nome` e `tipo_display`; `NotificationSerializer` protege `id`/`criado_em`/`atualizado_em`; `ConfiguracaoNotificacaoSerializer` protege metadados e rejeita `ativo_email=False` quando `bloqueado_edicao=True`.
  - Confiança: 🟢

- [ ] **T-07 — Implementar ViewSets e rotas REST em `/api/v1/notificacoes/`**
  - Origem no legado: `backend/apps/notificacoes/views.py:1-155`, `backend/apps/notificacoes/urls.py:1-9`, `backend/config/urls.py:42`
  - Critério de pronto: `NotificationViewSet` (`/notificacoes/` + `marcar_lida`, `marcar_todas_lidas`), `TimelineViewSet` (`/timeline/` + `?pedido=`) e `ConfiguracaoNotificacaoViewSet` (`/configuracoes-notificacoes/` + `is_empresa`/`is_staff`, trava `bloqueado_edicao`, `resetar-padroes` e `testar-disparo`) registrados e funcionais.
  - Confiança: 🟢

- [ ] **T-08 — Implementar `NotificacoesConfig.ready` (startup + cron 08:00), comandos CLI e Django Admin**
  - Origem no legado: `backend/apps/notificacoes/apps.py:1-99`, `backend/apps/notificacoes/management/commands/seed_notificacoes_config.py`, `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py`, `backend/apps/notificacoes/admin.py:1-15`
  - Critério de pronto: Daemon thread inicia fora de `IS_TESTING`/migrações/reloader pai, sincroniza 35 configs, verifica vigência no boot e às 08:00 AM (`America/Sao_Paulo`); comandos CLI `seed_notificacoes_config` e `verificar_expiracao_contratos` (`--dias`, `--forcar`, idempotência diária) e Admin (`TimelineEventAdmin`, `NotificationAdmin`) operacionais.
  - Confiança: 🟢

- [ ] **T-09 — Validar integrações cruzadas com módulos consumidores e frontend**
  - Origem no legado: `backend/apps/{accounts,clientes,contratos,pedidos,ciclos,comunicacao,saldo,schedule}/`, `frontend/src/api/client.ts:393-413`, `frontend/src/components/layout/Header.tsx`, `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx`
  - Critério de pronto: Todos os consumidores backend utilizam `NotificacaoService`, `NotificacaoConfigService` e `renderizar_email_transacional`; frontend consome `clientService.notificacoes` e `clientService.configuracoesNotificacoes`.
  - Confiança: 🟢

- [ ] **T-10 — Implementar hardening de segurança e controle de acesso (`questions.md#pergunta-5.2, 10, 16.3`)**
  - Origem no legado: `backend/apps/notificacoes/views.py:7-60`, `backend/apps/notificacoes/serializers.py:12-16`, `backend/apps/notificacoes/email_templates.py:5-51`
  - Critério de pronto: Aplicar isolamento multi-tenant em `TimelineViewSet` (`pedido__cliente_id`), tornar `NotificationViewSet` somente leitura no CRUD permitindo apenas `marcar_lida`, `marcar_todas_lidas` e exclusão própria, restringir `ConfiguracaoNotificacaoViewSet` a `EMPRESA_ADMIN`/`is_staff` bloqueando `POST`/`DELETE`, aplicar escape HTML em `renderizar_email_transacional` e tornar dinâmico o rodapé fixo de `"7 dias"`.
  - Confiança: 🟢

- [ ] **T-11 — Corrigir defeitos e alinhar governança de configuração e disparo (`questions.md#pergunta-11c, 16`)**
  - Origem no legado: `backend/apps/notificacoes/views.py:37-155`, `backend/apps/notificacoes/config_service.py:580-593`, `backend/apps/notificacoes/services.py:146, 394-453, 657-705`
  - Critério de pronto: Remover paginação de 20 (`pagination_class = None`) em `ConfiguracaoNotificacaoViewSet` para retornar todos os 35 eventos, impedir que `garantir_configuracoes_padrao()` sobrescreva `nao_enviar_autor` no startup, governar os canais de e-mail em `notificar_evento_ciclo` via `NotificacaoConfigService`, suprimir envio quando `dests_cfg` estiver vazio (sem fallback), suportar envio `CC-only` e desativar `fail_silently=True` em `testar-disparo`.
  - Confiança: 🟢

- [ ] **T-12 — Substituir thread daemon por tarefa agendada única e melhorias operacionais (`questions.md#pergunta-18.1`)**
  - Origem no legado: `backend/apps/notificacoes/apps.py:30-99`, `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py:48-59`, `backend/apps/notificacoes/admin.py:1-15`, `backend/apps/notificacoes/config_service.py`
  - Critério de pronto: Substituir a thread daemon de expiração iniciada em `NotificacoesConfig.ready()` por tarefa agendada única em serviço periódico dedicado no `docker-compose.prod.yml` (`EC-NOT-09`), tornar idempotência de `verificar_expiracao_contratos` exata por marco e adicionar `select_related("agendamento")` em `TimelineViewSet`.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Teste de acesso, toggle, trava `bloqueado_edicao`, `resetar-padroes` e `testar-disparo`**
  - Origem no legado: `backend/tests/test_configuracoes_notificacoes.py:55-114, 348-367`
  - Critério de pronto: Cliente recebe `403` em `/configuracoes-notificacoes/`; admin lista, atualiza toggles (inclusive `nao_enviar_autor`), recebe `400` ao desativar `AUTH_MAGIC_LOGIN`, testa disparo e restaura 35 padrões.
- [ ] **TT-02 — Teste de alertas de saldo (`80_porcento` e `saldo_esgotado`) e padrões anti-fadiga**
  - Origem no legado: `backend/tests/test_configuracoes_notificacoes.py:115-154`
  - Critério de pronto: Consumo de 80% e 100% da franquia emite `SALDO_ALERTA_80_PORCENTO` e `SALDO_ESGOTADO_OU_NEGATIVO`; `COMENTARIO_CRIADO` e `EXECUCAO_INICIADA` nascem com `ativo_email=False`.
- [ ] **TT-03 — Teste de filtro de papéis e supressão do autor (`nao_enviar_autor` vs invariante in-app)**
  - Origem no legado: `backend/tests/test_configuracoes_notificacoes.py:155-208, 244-347`
  - Critério de pronto: `nao_enviar_autor=True` suprime autor de e-mail e CC; `nao_enviar_autor=False` permite e-mail ao autor mas mantém invariante que nunca gera `Notification` in-app para o autor em pedidos, comentários e ciclos.
- [ ] **TT-04 — Teste de `verificar_expiracao_contratos` e cálculo do agendador diário às 08:00**
  - Origem no legado: `backend/tests/test_configuracoes_notificacoes.py:209-243`
  - Critério de pronto: Comando CLI dispara alerta para marcos configurados com idempotência diária (`ContratoAuditLog`) e `--forcar`; lógica de próximo disparo de `_loop_agendador_diario` agenda corretamente para 08:00.
- [ ] **TT-05 — Teste de `TimelineEvent` forense em pedidos, ciclos e agendamentos (`schedule`)**
  - Origem no legado: `backend/tests/test_api_endpoints.py:92-152, 324-386`, `backend/tests/test_schedule_notificacoes_e_auditoria.py:106-520`
  - Critério de pronto: Criação de pedido, aceite final de ciclo e criação/remarcação/cancelamento/lembretes de agendamento geram `Notification` e `TimelineEvent` com `ip_origem` e `user_agent`.
- [ ] **TT-06 — Teste de notificação de comentários com supressão do autor**
  - Origem no legado: `backend/tests/test_comentarios_e_permissoes.py:185-227`
  - Critério de pronto: `notificar_novo_comentario` cria `Notification` para envolvidos exceto o autor.
- [ ] **TT-07 — Teste de `NotificationViewSet` (`marcar_lida`, `marcar_todas_lidas`, isolamento por usuário) e `TimelineViewSet` (`?pedido=`)**
  - Critério de pronto: Usuário vê apenas suas notificações, marca individualmente e em lote (`lida=True`), e filtra timeline por `?pedido=`.
- [ ] **TT-08 — Testes de regressão das regras validadas (`EC-NOT-01` a `EC-NOT-10`)**
  - Critério de pronto: Validar isolamento multi-tenant em `/timeline/`, bloqueio de `POST` em `/notificacoes/`, retorno completo dos 35 eventos em `/configuracoes-notificacoes/` restrito a `EMPRESA_ADMIN`, preservação de `nao_enviar_autor` no startup, supressão com `dests_cfg` vazio, envio `CC-only`, escape HTML e `fail_silently=False` em `testar-disparo`. 🟢

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migrations `0001`–`0005`, executar `seed_notificacoes_config` e auditar customizações**
  - Origem no legado: `backend/apps/notificacoes/migrations/0001`–`0005`, `backend/apps/notificacoes/management/commands/seed_notificacoes_config.py`
  - Critério de pronto: Migrations aplicadas; 35 registros em `shm_configuracao_notificacao` sincronizados; eventual customização prévia de `nao_enviar_autor` documentada antes de reinícios do servidor.
