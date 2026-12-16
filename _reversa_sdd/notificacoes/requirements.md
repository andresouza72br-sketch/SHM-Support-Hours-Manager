# Módulo `notificacoes` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `notificacoes` implementa a central de notificações in-app (`Notification`), a trilha cronológica de eventos operacionais com metadados forenses (`TimelineEvent`), a matriz declarativa de governança de 35 eventos distribuídos em 7 categorias (`ConfiguracaoNotificacao` e `NotificacaoConfigService`), o motor transacional de despacho por e-mail HTML/plain-text (`NotificacaoService` e `renderizar_email_transacional`) e a automação de verificação de vigência contratual no startup e em loop diário às 08:00 (`NotificacoesConfig.ready` e `verificar_expiracao_contratos`) do **SHM — Support Hours Manager** (`backend/apps/notificacoes/`) (`ADR-009`, `ADR-010`, `ADR-014`). 🟢  
Ele centraliza o roteamento declarativo por papéis (`EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `CLIENTE_GERENTE`, `CLIENTE_ANALISTA`, `gestor_contrato`, CCs e `emails_adicionais`), aplica supressão para o autor da ação (`nao_enviar_autor` e invariante in-app) e atende todos os módulos de domínio do sistema além do painel administrativo no frontend. 🟢

## Responsabilidades
- Persistir as entidades do subsistema em `backend/apps/notificacoes/models.py:5-86`: `TipoEventoTimeline` (11 choices de eventos de pedido, orçamento, execução, aceite e agendamento), `TimelineEvent` (`shm_timeline_event`, ordenação `["-timestamp"]`, FKs `pedido` CASCADE, `ciclo` SET_NULL, `agendamento` SET_NULL, `autor` SET_NULL, `ip_origem`, `user_agent`, `timestamp`), `Notification` (`shm_notification`, `TimeStampedModel`, ordenação `["-criado_em"]`, `usuario` CASCADE, `titulo`, `mensagem`, `url`, `lida`), `CategoriaNotificacao` (7 choices: `autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos`, `schedule`) e `ConfiguracaoNotificacao` (`shm_configuracao_notificacao`, `TimeStampedModel`, ordenação `["categoria", "codigo"]`, `codigo` único, `ativo_email`, `ativo_in_app`, 6 flags de papéis/CCs, `nao_enviar_autor`, `emails_adicionais` JSONField, `bloqueado_edicao`). 🟢
- Manter e resolver a matriz declarativa de eventos em `backend/apps/notificacoes/config_service.py:7-704`: `CONFIGURACOES_PADRAO` (35 eventos: 1 `autenticacao`, 4 `clientes`, 8 `contratos`, 5 `saldo`, 3 `pedidos`, 8 `ciclos`, 6 `schedule`) e `NotificacaoConfigService` (`garantir_configuracoes_padrao`, `obter_configuracao`, `resolver_destinatarios_evento`). 🟢
- Executar o despacho de notificações, registro de timeline e renderização de e-mails transacionais em `backend/apps/notificacoes/services.py:10-705` e `backend/apps/notificacoes/email_templates.py:5-51`: `NotificacaoService` (`_obter_info_autor_e_origem`, `_obter_destinatarios_envolvidos`, `notificar_novo_pedido`, `notificar_novo_comentario`, `_obter_destinatarios_email_por_grupo`, `_montar_payload_evento_ciclo`, `notificar_evento_ciclo` cobrindo 8 tipos de evento, `notificar_alerta_saldo`, `notificar_expiracao_proxima`, `_extrair_emails_lista`, `enviar_email_avaliacao`, `_enviar_email`) e `renderizar_email_transacional`. 🟢
- Expor API REST em `/api/v1/notificacoes/` (`backend/config/urls.py:42`, `backend/apps/notificacoes/urls.py:1-9`, `views.py:7-155`, `serializers.py:4-53`) com 3 ViewSets: `NotificationViewSet` (`/notificacoes/` + `@action` `marcar_lida` e `marcar_todas_lidas`), `TimelineViewSet` (`/timeline/` + filtro `?pedido=`) e `ConfiguracaoNotificacaoViewSet` (`/configuracoes-notificacoes/` + `@action` `resetar-padroes` e `testar-disparo`). 🟢
- Executar rotinas de inicialização e agendamento em background (`backend/apps/notificacoes/apps.py:9-99`: thread daemon `shm-notificacoes-startup-thread` com delay de 1.5s, seed de configurações, chamada a `verificar_expiracao_contratos` e loop diário às 08:00 AM em `America/Sao_Paulo`) e prover os comandos CLI `seed_notificacoes_config` e `verificar_expiracao_contratos` (`--dias`, `--forcar`). 🟢
- Registrar `TimelineEventAdmin` e `NotificationAdmin` no Django Admin (`backend/apps/notificacoes/admin.py:4-15`) e integrar-se com `accounts`, `clientes`, `contratos`, `pedidos`, `ciclos`, `comunicacao`, `saldo`, `schedule` e `frontend` (`clientService.notificacoes`, `clientService.configuracoesNotificacoes`, `Header.tsx`, `ConfiguracoesNotificacoesPage.tsx`). 🟢

## Regras de Negócio
- **RN-NOT-01 — Matriz declarativa de 35 eventos em 7 categorias e eventos obrigatórios:** `CONFIGURACOES_PADRAO` define 35 códigos únicos em `autenticacao` (1), `clientes` (4), `contratos` (8), `saldo` (5), `pedidos` (3), `ciclos` (8) e `schedule` (6) (`config_service.py:7-575`). Eventos marcados com `bloqueado_edicao=True` (atualmente `AUTH_MAGIC_LOGIN`) impedem a desativação de `ativo_email=False`, retornando HTTP 400 tanto na validação do serializer quanto em `update`/`partial_update` de `ConfiguracaoNotificacaoViewSet` (`serializers.py:47-53`, `views.py:62-78`). 🟢
- **RN-NOT-02 — Padrões anti-fadiga de e-mail e canais especializados:** Eventos de alta frequência (`COMENTARIO_CRIADO`, `EXECUCAO_INICIADA` e `SCHEDULE_LEMBRETE_15M`) são inicializados com `ativo_email=False` e `ativo_in_app=True` para evitar fadiga de caixa de entrada, enquanto fluxos diretos por token/convite (`AUTH_MAGIC_LOGIN`, `CLIENTE_CONVITE_USUARIO`, `CONTRATO_CONVITE_CONFIRMACAO`) nascem com `ativo_email=True` e `ativo_in_app=False` (`config_service.py:10-40, 76-90, 222-236, 287-301, 544-558`). 🟢
- **RN-NOT-03 — Resolução hierárquica de destinatários e deduplicação de CCs:** `NotificacaoConfigService.resolver_destinatarios_evento` obtém `ConfiguracaoNotificacao` (criando a partir de `CONFIGURACOES_PADRAO` se ausente), retorna `(False, False, set(), [])` quando ambos os canais estão inativos, resolve `contrato_obj` e `cliente_obj`, agrega usuários ativos conforme `notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum` (mapeado para `UserRole.CLIENTE_ANALISTA`) e `ciclo.operador`, coleta CCs (`contrato.gestor_email`, `contrato.emails_notificacao` ativos, `cliente.emails_notificacao_padrao`, `cfg.emails_adicionais`) e remove dos CCs endereços já presentes em `destinatarios_usuarios` (`config_service.py:596-704`). 🟢
- **RN-NOT-04 — Governança de supressão para o autor (`nao_enviar_autor`) e invariante in-app:** Quando `cfg.nao_enviar_autor` é `True`, `resolver_destinatarios_evento` descarta `autor` de `destinatarios_usuarios` e remove `autor.email` (case-insensitive) de `emails_cc_filtrados`, sendo que o mesmo critério rege `_obter_destinatarios_email_por_grupo` nos eventos de ciclo (`config_service.py:660-702`, `services.py:207-208, 397, 428`). Adicionalmente, no canal **in-app**, `notificar_novo_pedido`, `notificar_novo_comentario` e `notificar_evento_ciclo` aplicam uma invariante hardcoded (`if not (autor and hasattr(autor, "id") and dest.id == autor.id)`) impedindo que o autor receba notificação no sininho mesmo quando `nao_enviar_autor=False` (`services.py:89-92, 155-158, 401-404`, `test_configuracoes_notificacoes.py:322-346`). 🟢
- **RN-NOT-05 — Regra B2B de agrupamento de e-mails de ciclo e fallbacks de entrega:** Em `NotificacaoService.notificar_evento_ciclo`, o canal de e-mail usa `_obter_destinatarios_email_por_grupo` conforme `email_grupo` definido em `_montar_payload_evento_ciclo`: `aprovador_cliente` (`CLIENTE_GERENTE` para `orcamento_apresentado` e `aceite_solicitado`), `equipe_empresa` (`EMPRESA_ADMIN`, `EMPRESA_TECNICO` e `ciclo.operador` para `orcamento_aprovado`, `orcamento_rejeitado`, `ciclo_aceito` e `aceite_recusado`) e `acompanhamento_cliente` (todos os usuários ativos do cliente para `execucao_iniciada`) (`services.py:184-323, 419-453`). Em `orcamento_apresentado` e `aceite_solicitado`, se não houver `CLIENTE_GERENTE`, aplica fallback para `pedido.cliente.email_contato` e acrescenta `cliente.emails_notificacao_padrao` em CC (`services.py:434-443`). 🟢
- **RN-NOT-06 — Registro de `TimelineEvent` com auditoria forense e resiliência:** `notificar_novo_pedido` registra `PEDIDO_CRIADO`, e `notificar_evento_ciclo` registra os eventos de ciclo (`ORCAMENTO_APRESENTADO`, `ORCAMENTO_APROVADO`, `ORCAMENTO_REJEITADO`, `EXECUCAO_INICIADA`, `ACEITE_SOLICITADO`, `CICLO_ACEITO`, `ACEITE_RECUSADO`) em `TimelineEvent` gravando `autor`, `ip_origem` e `user_agent`; falhas nessa gravação são capturadas em `try/except` com `logger.warning`, não interrompendo o despacho de notificações (`services.py:61-69, 360-372`). 🟢
- **RN-NOT-07 — Alertas financeiros de saldo e pesquisa de satisfação pós-aceite:** `notificar_alerta_saldo` despacha `SALDO_ALERTA_80_PORCENTO` (`80_porcento`) ou `SALDO_ESGOTADO_OU_NEGATIVO` (`saldo_esgotado`) para `/contratos/{id}/extrato` com fallback de e-mail para `contrato.gestor_email` (`services.py:456-523`). `enviar_email_avaliacao` consulta `AVALIACAO_ATENDIMENTO`, cria `Notification` apontando para `/pedidos/{pedido.id}?ciclo={ciclo.id}` e envia e-mail com `/magic-link/{magic_link.token}` (`services.py:613-654`). 🟢
- **RN-NOT-08 — Verificação de expiração de contratos e idempotência diária:** O comando `verificar_expiracao_contratos` varre contratos `ATIVO` com `data_termino` preenchida, verifica se `(data_termino - hoje).days` está nos marcos `--dias` (padrão `[30, 15, 7]`) ou `0 < dias <= min(marcos)` com `--forcar`, evita reenvio no mesmo dia consultando `ContratoAuditLog` (`tipo_evento=ALTERACAO`, `descricao__contains=f"{dias_restantes} dias"`, `criado_em__date=hoje`) quando `--forcar` não é usado, dispara `NotificacaoService.notificar_expiracao_proxima` (`CONTRATO_EXPIRACAO_PROXIMA`) e grava `ContratoAuditLog` (`verificar_expiracao_contratos.py:27-80`, `services.py:527-587`). 🟢
- **RN-NOT-09 — Inicialização assíncrona segura e agendador diário às 08:00:** `NotificacoesConfig.ready` ignora execuções com `settings.IS_TESTING=True`, comandos `migrate`, `makemigrations`, `collectstatic`, `test` e processo pai do `runserver` (`RUN_MAIN != 'true'`), iniciando a daemon thread `shm-notificacoes-startup-thread` que aguarda 1.5s, sincroniza configurações padrão, executa `verificar_expiracao_contratos` e entra em loop diário disparando às `08:00:00` no fuso configurado (`America/Sao_Paulo`) (`apps.py:13-99`, `settings.py:149`). 🟢
- **RN-NOT-10 — Escopo pessoal in-app e gestão administrativa de regras:** `NotificationViewSet.get_queryset` restringe a leitura ao próprio usuário (`usuario=request.user`) e oferece `marcar_lida` e `marcar_todas_lidas` (`views.py:10-23`). `ConfiguracaoNotificacaoViewSet` restringe acesso a `is_empresa` ou `is_staff` (HTTP 403 para clientes), expõe `resetar-padroes` (restaurando os 35 itens de `CONFIGURACOES_PADRAO`) e `testar-disparo` (enviando e-mail de homologação para `request.user.email` e opcionalmente `Notification` in-app se `cfg.ativo_in_app=True`) (`views.py:37-155`). 🟢
- **RN-NOT-11 — Segurança e isolamento de API (Spec alvo — `EC-NOT-01`, `EC-NOT-02`, `EC-NOT-03`, `EC-NOT-07`):** (1) `TimelineViewSet` deve filtrar pelo tenant do usuário (`pedido__cliente_id`); (2) `NotificationViewSet` deve ser somente leitura no CRUD, permitindo apenas `marcar_lida`, `marcar_todas_lidas` e exclusão própria; (3) `ConfiguracaoNotificacaoViewSet` deve restringir acesso a `EMPRESA_ADMIN`, remover paginação (`20` de `35`) e bloquear `POST`/`DELETE`; (4) `renderizar_email_transacional` deve aplicar escape HTML na mensagem e tornar dinâmico o rodapé de `"7 dias"`. *(Validado em `_reversa_sdd/questions.md#pergunta-5.2, 10, 11c, 16.3`, 2026-12-16.)* 🟢
- **RN-NOT-12 — Governança, disparo de e-mail e operação periódica (Spec alvo — `EC-NOT-04` a `EC-NOT-09`):** (1) `garantir_configuracoes_padrao()` no startup não deve sobrescrever alterações em `nao_enviar_autor`; (2) `NotificacaoConfigService` deve governar os canais de e-mail em `notificar_evento_ciclo` (e `enviar_extrato_oficial_email`); (3) quando todos os papéis forem desativados (`dests_cfg` vazio), suprimir o envio sem fallback para `_obter_destinatarios_envolvidos`; (4) permitir envio `CC-only` e desativar `fail_silently=True` em `testar-disparo`; (5) substituir thread daemon em `NotificacoesConfig.ready()` por tarefa agendada única em serviço periódico dedicado (`questions.md#pergunta-11c, 16, 18.1`). 🟢 *(Os 4 códigos de `CONFIGURACOES_PADRAO` ainda sem consumidor ativo permanecem documentados como backlog em `gaps.md`.)* 🟡

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Listar notificações do usuário autenticado e marcar como lidas via `/api/v1/notificacoes/notificacoes/` (`marcar_lida` e `marcar_todas_lidas`) (`views.py:7-23`). 🟢 | Must | `GET /notificacoes/` retorna apenas registros com `usuario=request.user` ordenados por `-criado_em`; `POST /{id}/marcar_lida/` marca `lida=True` (`{"status": "lida"}`); `POST /marcar_todas_lidas/` marca todas as não lidas do usuário (`{"status": "todas_lidas"}`). |
| RF-02 | Consultar trilha cronológica de eventos via `GET /api/v1/notificacoes/timeline/` com filtro opcional `?pedido=` (`views.py:25-34`, `serializers.py:4-10`). 🟢 | Must | Retorna eventos `TimelineEvent` ordenados por `-timestamp` com `autor_nome`, `tipo_display`, `ip_origem`, `user_agent`, `ciclo` e `agendamento`; filtro `?pedido=<id>` restringe ao pedido informado. |
| RF-03 | Gerenciar a matriz de 35 configurações de eventos via `/api/v1/notificacoes/configuracoes-notificacoes/`, incluindo `resetar-padroes` e `testar-disparo` (`views.py:37-155`, `serializers.py:19-53`). 🟢 | Must | Usuários não-empresa recebem HTTP 403; `PATCH` atualiza toggles e `emails_adicionais` mantendo `codigo`/`categoria` imutáveis; desativar `ativo_email` em `bloqueado_edicao=True` retorna HTTP 400; `resetar-padroes` restaura 35 itens; `testar-disparo` envia e-mail (e in-app se `ativo_in_app`) para o admin solicitante. |
| RF-04 | Sincronizar e resolver regras declarativas e destinatários via `NotificacaoConfigService` (`config_service.py:578-704`). 🟢 | Must | `garantir_configuracoes_padrao` garante os 35 códigos; `resolver_destinatarios_evento` retorna `(enviar_email, enviar_in_app, usuarios, emails_cc)` aplicando papéis, operador do ciclo, CCs sem duplicação e supressão de `autor` quando `nao_enviar_autor=True`. |
| RF-05 | Despachar notificações e `TimelineEvent` de pedidos (`notificar_novo_pedido`) e comentários (`notificar_novo_comentario`) (`services.py:46-180`). 🟢 | Must | `notificar_novo_pedido` grava `TimelineEvent(PEDIDO_CRIADO)` e dispara in-app + e-mail conforme `PEDIDO_CRIADO`; `notificar_novo_comentario` resume texto até 120 chars, aponta para `/pedidos/{id}?ciclo={id}` e aplica `COMENTARIO_CRIADO`, suprimindo o autor no in-app. |
| RF-06 | Despachar notificações, `TimelineEvent` forense e e-mails B2B para os 8 eventos de ciclo (`notificar_evento_ciclo`) e pesquisa de satisfação (`enviar_email_avaliacao`) (`services.py:184-453, 613-654`). 🟢 | Must | Cada um dos 8 `tipo_evento` mapeia título, mensagem, CTA, magic link (quando aplicável), `TimelineEvent` (exceto `ciclo_avaliado`) e grupo de e-mail; `enviar_email_avaliacao` envia pesquisa com magic link e link in-app. |
| RF-07 | Despachar alertas financeiros de saldo (`notificar_alerta_saldo`) e expiração próxima de contrato (`notificar_expiracao_proxima`) (`services.py:456-587`). 🟢 | Must | Emite `SALDO_ALERTA_80_PORCENTO` / `SALDO_ESGOTADO_OU_NEGATIVO` e `CONTRATO_EXPIRACAO_PROXIMA` com fallback para `contrato.gestor_email`, registrando `ContratoAuditLog(ALTERACAO)` na expiração. |
| RF-08 | Renderizar e enviar e-mails transacionais em multipart (plain-text + HTML) via `_enviar_email` e `renderizar_email_transacional` (`services.py:657-705`, `email_templates.py:5-51`). 🟢 | Must | Converte `User` ou strings em destinatários válidos deduplicados, filtra CC excluindo destinatários principais, monta `link_final` com `FRONTEND_URL` e envia via `EmailMultiAlternatives` com assunto `[SHM] ...`. |
| RF-09 | Executar automação de startup, loop diário às 08:00 AM e comandos `seed_notificacoes_config` e `verificar_expiracao_contratos` (`apps.py:9-99`, `management/commands/`). 🟢 | Must | Startup thread (fora de testes/migrações) sincroniza 35 configs e verifica contratos; CLI `verificar_expiracao_contratos` respeita `--dias`, `--forcar` e idempotência diária via `ContratoAuditLog`. |
| RF-10 | Expor `TimelineEventAdmin` e `NotificationAdmin` no Django Admin (`admin.py:4-15`). 🟢 | Should | Admin exibe colunas, filtros (`tipo`/`timestamp`, `lida`/`criado_em`) e buscas configuradas. |
| RF-11 | Corrigir segurança e RBAC: isolamento multi-tenant em `TimelineViewSet`, somente-leitura/actions em `NotificationViewSet`, restrição a `EMPRESA_ADMIN` sem `POST`/`DELETE` em `ConfiguracaoNotificacaoViewSet` e escape HTML + rodapé dinâmico no template de e-mail (`questions.md#pergunta-5.2, 10, 11c, 16.3`). 🟢 | Must | Timeline isolada por `pedido__cliente_id`, `NotificationViewSet` somente leitura (+ ações e exclusão própria), `EMPRESA_ADMIN` exclusivo em configurações e HTML escapado. |
| RF-12 | Corrigir paginação de `/configuracoes-notificacoes/` (35 eventos), preservação de `nao_enviar_autor` no startup, governança em `notificar_evento_ciclo`/supressão sem fallback, envio `CC-only`, `fail_silently=False` em `testar-disparo` e tarefa agendada única em produção (`questions.md#pergunta-11c, 16, 18.1`). 🟢 | Should | Todas as 35 regras retornadas sem truncamento, customizações preservadas no boot, supressão com `dests_cfg` vazio, `testar-disparo` propagando falhas SMTP e job periódico único. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Autenticação global (`JWTAuthentication`/`SessionAuthentication` + `IsAuthenticated`), checagem `is_empresa`/`is_staff` em `ConfiguracaoNotificacaoViewSet`, `usuario=request.user` em `NotificationViewSet`, `read_only_fields` protegendo metadados e `bloqueado_edicao` | `backend/config/settings.py:185-192`, `backend/apps/notificacoes/views.py:10-11, 44, 53-78`, `backend/apps/notificacoes/serializers.py:16, 45-53` | 🟢 |
| Performance e Batching | Criação em lote de alertas in-app via `Notification.objects.bulk_create`, `select_related("autor", "pedido", "ciclo")` em `TimelineViewSet` e índices (`db_index=True`) em `TimelineEvent.timestamp`, `Notification.lida`, `ConfiguracaoNotificacao.codigo` e `categoria` | `backend/apps/notificacoes/services.py:104, 170, 416, 509, 564`, `backend/apps/notificacoes/views.py:27`, `backend/apps/notificacoes/models.py:27, 38, 56-57` | 🟢 |
| Resiliência e Isolamento de Falhas | Captura `try/except` com `logger.warning` no registro de `TimelineEvent` e `ContratoAuditLog`, `fail_silently=True` + `try/except` com `logger.error` em `_enviar_email` e tratamento de exceções no loop de inicialização/cron (`apps.py`) | `backend/apps/notificacoes/services.py:68-69, 371-372, 586-587, 701-704`, `backend/apps/notificacoes/apps.py:48-57, 95-96` | 🟢 |
| Agendamento e Fuso Horário | Thread daemon não bloqueante (`time.sleep(1.5)`) desabilitada em `IS_TESTING` e comandos de schema, com loop diário às 08:00 AM usando `timezone.localtime()` (`TIME_ZONE = "America/Sao_Paulo"`) em ciclos de espera de até 30s | `backend/apps/notificacoes/apps.py:13-99`, `backend/config/settings.py:149` | 🟢 |
| Idempotência | Seed idempotente por `codigo` via `get_or_create` (`garantir_configuracoes_padrao`), restauração idempotente via `update_or_create` (`resetar_padroes`) e checagem diária em `ContratoAuditLog` no comando `verificar_expiracao_contratos` | `backend/apps/notificacoes/config_service.py:585-589`, `backend/apps/notificacoes/views.py:87-91`, `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py:48-59` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Leitura e marcação de notificações in-app do próprio usuário
Dado que o usuário autenticado possui 3 notificações não lidas e outro usuário possui 2 notificações
Quando o usuário consulta GET /api/v1/notificacoes/notificacoes/ e depois envia POST /marcar_todas_lidas/
Então a listagem retorna apenas as 3 notificações do usuário autenticado ordenadas por -criado_em
E todas passam para lida=True sem alterar as notificações do outro usuário.

# Cenário 2: Controle de acesso e bloqueio de edição de evento obrigatório
Dado que existe a configuração AUTH_MAGIC_LOGIN com bloqueado_edicao=True
Quando um usuário cliente envia GET /api/v1/notificacoes/configuracoes-notificacoes/
Então a API retorna HTTP 403 Forbidden
E quando um usuário da empresa envia PATCH para AUTH_MAGIC_LOGIN com {"ativo_email": false}
Então a API retorna HTTP 400 Bad Request impedindo a desativação do e-mail.

# Cenário 3: Homologação via testar-disparo e restauração via resetar-padroes
Dado que um administrador autenticado possui e-mail válido e alterou PEDIDO_CRIADO.ativo_email para False
Quando envia POST /api/v1/notificacoes/configuracoes-notificacoes/{id}/testar-disparo/
Então a API retorna HTTP 200 com status="sucesso" e envia o e-mail de teste para request.user.email (e cria Notification se ativo_in_app=True)
E quando envia POST /api/v1/notificacoes/configuracoes-notificacoes/resetar-padroes/
Então todos os 35 eventos retornam aos valores de CONFIGURACOES_PADRAO.

# Cenário 4: Supressão para o autor (nao_enviar_autor) e invariante no sininho
Dado que um pedido possui autor autenticado que também integra a equipe ou lista de CC do contrato
Quando nao_enviar_autor=True para o evento, o autor é excluído tanto das Notification in-app quanto dos destinatários/CC de e-mail
Mas quando nao_enviar_autor=False, o autor pode receber o e-mail (e CC)
E ainda assim nunca recebe Notification in-app para sua própria ação em pedido, comentário ou ciclo.

# Cenário 5: Auditoria forense em TimelineEvent e despacho B2B em eventos de ciclo
Dado que o gerente do cliente aprova ou recusa um orçamento com IP e User-Agent capturados
Quando NotificacaoService.notificar_evento_ciclo é executado
Então um TimelineEvent é gravado com autor, ip_origem e user_agent
E o e-mail é enviado para equipe_empresa (e CC configurados) enquanto notificações in-app são gravadas em lote.

# Cenário 6: Alertas automáticos de consumo de franquia (80% e saldo esgotado)
Dado um contrato ativo com franquia de 20h e saldo de 20h
Quando o consumo reduz o saldo para <= 4h (20% restante) e depois para <= 0h
Então NotificacaoService.notificar_alerta_saldo dispara respectivamente os eventos SALDO_ALERTA_80_PORCENTO e SALDO_ESGOTADO_OU_NEGATIVO com link para /contratos/{id}/extrato.

# Cenário 7: Verificação de expiração de contratos com idempotência diária
Dado um contrato ativo cuja data_termino ocorre exatamente em 15 dias
Quando o comando manage.py verificar_expiracao_contratos é executado duas vezes no mesmo dia sem --forcar
Então apenas a primeira execução envia CONTRATO_EXPIRACAO_PROXIMA e grava ContratoAuditLog
E a segunda execução ignora o contrato, disparando novamente apenas se --forcar for informado.

# Cenário 8: Filtro de timeline por pedido
Dado que existem TimelineEvent registrados para o Pedido A e para o Pedido B
Quando um usuário autenticado consulta GET /api/v1/notificacoes/timeline/?pedido=<id_A>
Então a API retorna apenas os eventos vinculados ao Pedido A em ordem decrescente de timestamp.
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01, RF-02 — Notificações in-app e trilha `TimelineEvent` | Must | Componentes centrais de observabilidade no `Header.tsx` e nas telas de detalhes de pedidos |
| RF-03, RF-04 — Matriz `ConfiguracaoNotificacao` e `NotificacaoConfigService` | Must | Motor declarativo consultado por 8 módulos do backend e gerenciado em `ConfiguracoesNotificacoesPage.tsx` |
| RF-05, RF-06, RF-07, RF-08 — Serviços de despacho e template HTML | Must | Canal transacional principal de aprovações, magic links, alertas de saldo e vigência |
| RF-09 — Startup automation, agendador 08:00 e comandos CLI | Must | Garante seed automático de regras e alertas proativos de vencimento contratual |
| RF-11 — Correção de isolamento multi-tenant, `NotificationViewSet` e permissões | Must | Mitigação de vulnerabilidades de acesso, forjamento e XSS (`questions.md#pergunta-5.2, 10, 16.3`). 🟢 |
| RF-12 — Paginação da matriz, preservação no startup e alinhamento de regras | Should | Exibe 35 itens, preserva escolhas admin e alinha governança de disparo (`questions.md#pergunta-11c, 16, 18.1`). 🟢 |
| RF-10 — Gestão no Django Admin | Should | Suporte operacional para inspeção de histórico de timeline e notificações |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/notificacoes/__init__.py` | Inicialização do pacote Django app | 🟢 |
| `backend/apps/notificacoes/apps.py` | `NotificacoesConfig`, `_executar_automacoes_inicializacao`, `_loop_agendador_diario` | 🟢 |
| `backend/apps/notificacoes/models.py` | `TipoEventoTimeline`, `TimelineEvent`, `Notification`, `CategoriaNotificacao`, `ConfiguracaoNotificacao` | 🟢 |
| `backend/apps/notificacoes/config_service.py` | `CONFIGURACOES_PADRAO` (35 eventos), `NotificacaoConfigService` (`garantir_configuracoes_padrao`, `obter_configuracao`, `resolver_destinatarios_evento`) | 🟢 |
| `backend/apps/notificacoes/services.py` | `NotificacaoService` (12 métodos de despacho, resolução e envio SMTP/HTML) | 🟢 |
| `backend/apps/notificacoes/email_templates.py` | `renderizar_email_transacional` | 🟢 |
| `backend/apps/notificacoes/serializers.py` | `TimelineEventSerializer`, `NotificationSerializer`, `ConfiguracaoNotificacaoSerializer` | 🟢 |
| `backend/apps/notificacoes/views.py` | `NotificationViewSet`, `TimelineViewSet`, `ConfiguracaoNotificacaoViewSet` | 🟢 |
| `backend/apps/notificacoes/urls.py` | `DefaultRouter` (`notificacoes`, `timeline`, `configuracoes-notificacoes`) | 🟢 |
| `backend/apps/notificacoes/admin.py` | `TimelineEventAdmin`, `NotificationAdmin` | 🟢 |
| `backend/apps/notificacoes/management/commands/seed_notificacoes_config.py` | `Command` de sincronização de `CONFIGURACOES_PADRAO` | 🟢 |
| `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py` | `Command` de alerta de contratos próximos do vencimento (`--dias`, `--forcar`) | 🟢 |
| `backend/apps/notificacoes/migrations/0001`–`0005` | Schema inicial, auditoria forense (`ip_origem`, `user_agent`), `ConfiguracaoNotificacao`, `nao_enviar_autor` e FK `agendamento` | 🟢 |
