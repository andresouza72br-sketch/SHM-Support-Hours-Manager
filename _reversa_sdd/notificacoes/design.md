# Módulo `notificacoes` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/notificacoes/`)
Mapeados em `backend/config/urls.py:42` → `backend/apps/notificacoes/urls.py:4-9` via `DefaultRouter`. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET / POST | `/api/v1/notificacoes/notificacoes/` | `page?` (ou payload `NotificationSerializer` em `POST`) | Lista paginada de `NotificationSerializer` (`usuario=request.user`, `-criado_em`) | 200, 201, 400, 401 | `IsAuthenticated` (`views.py:7-11`) 🟢 |
| GET / PUT / PATCH / DELETE | `/api/v1/notificacoes/notificacoes/{id}/` | `id: int` + campos de `Notification` | `NotificationSerializer` / `204` | 200, 204, 400, 401, 404 | `IsAuthenticated` (`usuario=request.user`, `views.py:7-11`) 🟢 |
| POST | `/api/v1/notificacoes/notificacoes/{id}/marcar_lida/` | `id: int` (path) | `{"status": "lida"}` | 200, 401, 404 | `IsAuthenticated` (`usuario=request.user`, `views.py:13-18`) 🟢 |
| POST | `/api/v1/notificacoes/notificacoes/marcar_todas_lidas/` | Sem corpo | `{"status": "todas_lidas"}` | 200, 401 | `IsAuthenticated` (`views.py:20-23`) 🟢 |
| GET | `/api/v1/notificacoes/timeline/` e `/{id}/` | Query param `pedido?` (int), `page?` | Lista paginada (ou item) de `TimelineEventSerializer` ordenada por `-timestamp` | 200, 401, 404 | `IsAuthenticated` sem filtro de tenant (`views.py:25-34`) 🟢 |
| GET / POST | `/api/v1/notificacoes/configuracoes-notificacoes/` | `page?` (`PAGE_SIZE=20` trunca 35 itens) | Lista paginada de `ConfiguracaoNotificacaoSerializer` (`categoria, codigo`) | 200, 201, 400, 401, 403 | `IsAuthenticated` + `is_empresa` ou `is_staff` (`views.py:37-60`) 🟢 |
| GET / PUT / PATCH / DELETE | `/api/v1/notificacoes/configuracoes-notificacoes/{id}/` | Toggles booleanos e `emails_adicionais` | `ConfiguracaoNotificacaoSerializer` / `204` | 200, 204, 400, 401, 403, 404 | `IsAuthenticated` + `is_empresa` ou `is_staff` + trava `bloqueado_edicao` (`views.py:53-78`) 🟢 |
| POST | `/api/v1/notificacoes/configuracoes-notificacoes/resetar-padroes/` | Sem corpo | `{"status": "padroes_restaurados", "total": 35}` | 200, 401, 403 | `IsAuthenticated` + `is_empresa` ou `is_staff` (`views.py:80-92`) 🟢 |
| POST | `/api/v1/notificacoes/configuracoes-notificacoes/{id}/testar-disparo/` | `id: int` (path) | `{"status": "sucesso", "mensagem", "destinatario", "in_app"}` | 200, 400, 401, 403, 404, 500 | `IsAuthenticated` + `is_empresa` ou `is_staff` (`views.py:94-155`) 🟢 |

### Classes, Models, Choices, Serviços, Serializers, Views, AppConfig e Comandos

| Símbolo | Assinatura / Tipo | Retorno | Observação |
|---------|-------------------|---------|------------|
| `TipoEventoTimeline` | `models.TextChoices` | 11 escolhas | `PEDIDO_CRIADO`, `ORCAMENTO_*`, `EXECUCAO_INICIADA`, `ACEITE_*`, `CICLO_ACEITO`, `AGENDAMENTO_*` (`models.py:5-16`) 🟢 |
| `TimelineEvent` | `models.Model` (`shm_timeline_event`) | Model | `ordering = ["-timestamp"]`; FKs `pedido` (`CASCADE`), `ciclo`/`agendamento`/`autor` (`SET_NULL`); `ip_origem`, `user_agent` (`models.py:18-31`) 🟢 |
| `Notification` | `TimeStampedModel` (`shm_notification`) | Model | `ordering = ["-criado_em"]`; `usuario` (`CASCADE`), `titulo`, `mensagem`, `url`, `lida` (`db_index=True`) (`models.py:33-42`) 🟢 |
| `CategoriaNotificacao` | `models.TextChoices` | 7 escolhas | `autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos`, `schedule` (`models.py:45-52`) 🟢 |
| `ConfiguracaoNotificacao` | `TimeStampedModel` (`shm_configuracao_notificacao`) | Model | `ordering = ["categoria", "codigo"]`; `codigo` (`unique`, `db_index`), 8 flags booleanos, `emails_adicionais` (`JSONField`), `bloqueado_edicao` (`models.py:55-86`) 🟢 |
| `NotificacaoConfigService.garantir_configuracoes_padrao` | `()` | `None` | `get_or_create` para 35 itens de `CONFIGURACOES_PADRAO`; sincroniza `nao_enviar_autor` se divergir (`config_service.py:580-593`) 🟢 |
| `NotificacaoConfigService.obter_configuracao` | `(codigo: str)` | `ConfiguracaoNotificacao \| None` | Busca por `codigo`; se ausente mas existir em `CONFIGURACOES_PADRAO`, cria automaticamente (`config_service.py:596-606`) 🟢 |
| `NotificacaoConfigService.resolver_destinatarios_evento` | `(codigo, pedido=None, ciclo=None, contrato=None, cliente=None, autor=None)` | `tuple[bool, bool, set[User], list[str]]` | Resolve `(enviar_email, enviar_in_app, destinatarios_usuarios, emails_cc_filtrados)` com supressão de `autor` (`config_service.py:609-704`) 🟢 |
| `NotificacaoService._obter_info_autor_e_origem` | `(autor, cliente)` | `tuple[str, str]` | Normaliza `(autor_nome, origem)` (`"Empresa"`, nome do cliente ou `"Cliente"`) (`services.py:12-25`) 🟢 |
| `NotificacaoService._obter_destinatarios_envolvidos` | `(pedido, ciclo=None, autor=None)` | `set[User]` | Fallback com todos os usuários ativos do cliente + `EMPRESA_ADMIN` + `EMPRESA_TECNICO` + `ciclo.operador`, descartando `autor` (`services.py:28-43`) 🟢 |
| `NotificacaoService.notificar_novo_pedido` | `(pedido)` | `None` | Grava `TimelineEvent(PEDIDO_CRIADO)` + dispara `PEDIDO_CRIADO` (`services.py:46-116`) 🟢 |
| `NotificacaoService.notificar_novo_comentario` | `(comentario)` | `None` | Resolve ciclo (direto ou via tarefa), resume até 120 chars e dispara `COMENTARIO_CRIADO` (`services.py:119-180`) 🟢 |
| `NotificacaoService._obter_destinatarios_email_por_grupo` | `(grupo, pedido, ciclo, autor=None, nao_enviar_autor=True)` | `set[User]` | Seleciona `aprovador_cliente`, `equipe_empresa` ou `acompanhamento_cliente` (`services.py:184-209`) 🟢 |
| `NotificacaoService._montar_payload_evento_ciclo` | `(ciclo, tipo_evento, autor_nome, origem, justificativa, magic_link_path)` | `dict \| None` | Constrói payload para os 8 eventos de ciclo (`services.py:212-323`) 🟢 |
| `NotificacaoService.notificar_evento_ciclo` | `(ciclo, tipo_evento, usuario_autor=None, justificativa="", ip_origem=None, user_agent=None, token_magic_link=None)` | `None` | Grava `TimelineEvent` forense (quando mapeado) e despacha in-app + e-mail B2B (`services.py:326-453`) 🟢 |
| `NotificacaoService.notificar_alerta_saldo` | `(contrato, tipo_alerta, saldo_anterior=None, saldo_novo=None)` | `None` | Despacha `SALDO_ALERTA_80_PORCENTO` ou `SALDO_ESGOTADO_OU_NEGATIVO` (`services.py:456-523`) 🟢 |
| `NotificacaoService.notificar_expiracao_proxima` | `(contrato, dias_restantes: int)` | `None` | Despacha `CONTRATO_EXPIRACAO_PROXIMA` e grava `ContratoAuditLog(ALTERACAO)` (`services.py:527-587`) 🟢 |
| `NotificacaoService._extrair_emails_lista` | `(emails_input)` | `list[str]` | Normaliza lista de strings/dicts `{email, ativo}` ou CSV separado por `,`/`;` (`services.py:590-610`) 🟢 |
| `NotificacaoService.enviar_email_avaliacao` | `(ciclo, destinatario, magic_link)` | `None` | Dispara `AVALIACAO_ATENDIMENTO` in-app e e-mail com `/magic-link/{token}` (`services.py:613-654`) 🟢 |
| `NotificacaoService._enviar_email` | `(destinatarios, assunto, mensagem_texto, url_destino=None, cta_texto=None, cc=None)` | `None` | Deduplica `to`/`cc`, gera HTML e envia `EmailMultiAlternatives(..., fail_silently=True)` (`services.py:657-705`) 🟢 |
| `renderizar_email_transacional` | `(assunto, mensagem_texto, link_final=None, cta_texto=None, rodape_texto=None)` | `str` | Template HTML responsivo com gradiente `#4f46e5`/`#7c3aed` e CTA opcional (`email_templates.py:5-51`) 🟢 |
| `TimelineEventSerializer` / `NotificationSerializer` | `serializers.ModelSerializer` | `dict` | `TimelineEventSerializer` expõe `autor_nome`, `tipo_display`; `NotificationSerializer` tem `read_only_fields = ["id", "criado_em", "atualizado_em"]` (`serializers.py:4-16`) 🟢 |
| `ConfiguracaoNotificacaoSerializer` | `serializers.ModelSerializer` | `dict` | Protege metadados em `read_only_fields` e bloqueia `ativo_email=False` quando `bloqueado_edicao=True` (`serializers.py:19-53`) 🟢 |
| `NotificationViewSet` / `TimelineViewSet` / `ConfiguracaoNotificacaoViewSet` | `ModelViewSet` / `ReadOnlyModelViewSet` / `ModelViewSet` | ViewSets | Expostos em `/api/v1/notificacoes/` (`views.py:7-155`) 🟢 |
| `NotificacoesConfig` | `AppConfig` | Config | `ready()` inicia daemon `shm-notificacoes-startup-thread` com cron 08:00 AM (`apps.py:9-99`) 🟢 |
| `seed_notificacoes_config` / `verificar_expiracao_contratos` | `BaseCommand` | CLI | Seed de 35 configs e alerta periódico `--dias [30,15,7]` / `--forcar` (`management/commands/*.py`) 🟢 |
| `TimelineEventAdmin` / `NotificationAdmin` | `admin.ModelAdmin` | Admin | Registrados em `admin.py:4-15`; `ConfiguracaoNotificacao` não registrado 🟢 |

## Fluxo Principal

```mermaid
flowchart TD
    A["Evento de Domínio, Boot Django ou API /api/v1/notificacoes/"] --> B{"Origem da Execução"}
    B -->|"Boot Django (NotificacoesConfig.ready)"| C["Daemon Thread (1.5s) -> garantir_configuracoes_padrao (35) -> verificar_expiracao_contratos -> Loop 08:00"]
    B -->|"NotificacaoService (pedido, comentário, ciclo, saldo, expiração, avaliação)"| D["Registra TimelineEvent forense / ContratoAuditLog (quando aplicável)"]
    D --> E["NotificacaoConfigService.resolver_destinatarios_evento(codigo, contexto, autor)"]
    E --> F["Resolve papéis + operador + CCs e aplica nao_enviar_autor"]
    F --> G["Notification.objects.bulk_create (in-app, nunca para autor) + _enviar_email (EmailMultiAlternatives)"]
    B -->|"REST /notificacoes/ (IsAuthenticated)"| H["Filtra usuario=request.user; actions marcar_lida e marcar_todas_lidas"]
    B -->|"REST /timeline/ (IsAuthenticated)"| I["Lista TimelineEvent com ?pedido= (sem filtro de tenant)"]
    B -->|"REST /configuracoes-notificacoes/ (is_empresa / is_staff)"| J["Gerencia matriz; trava bloqueado_edicao; resetar-padroes e testar-disparo"]
```

1. **Resolução declarativa e supressão para o autor (`NotificacaoConfigService`):** `resolver_destinatarios_evento` consulta `ConfiguracaoNotificacao` (criando de `CONFIGURACOES_PADRAO` se não existir), verifica se `ativo_email` ou `ativo_in_app` está habilitado, agrega usuários ativos por papel + `ciclo.operador`, extrai CCs (`gestor_email`, `contrato.emails_notificacao`, `cliente.emails_notificacao_padrao`, `emails_adicionais`), remove duplicatas já presentes nos usuários e, quando `nao_enviar_autor=True`, exclui `autor` dos usuários e `autor.email` dos CCs (`config_service.py:596-704`). 🟢
2. **Despacho de pedidos, comentários e ciclos (`NotificacaoService`):** `notificar_novo_pedido` registra `TimelineEvent(PEDIDO_CRIADO)` e despacha `PEDIDO_CRIADO`; `notificar_novo_comentario` resume o texto (<= 120 chars) e despacha `COMENTARIO_CRIADO`; `notificar_evento_ciclo` mapeia 8 eventos de ciclo, grava `TimelineEvent` com `ip_origem`/`user_agent` (exceto `ciclo_avaliado`), gera `Notification` em lote (sempre filtrando `dest.id == autor.id`) e envia e-mail usando `_obter_destinatarios_email_por_grupo` (`services.py:46-453`). 🟢
3. **Alertas de saldo, vigência e avaliação:** `notificar_alerta_saldo` despacha `SALDO_ALERTA_80_PORCENTO` ou `SALDO_ESGOTADO_OU_NEGATIVO`; `notificar_expiracao_proxima` despacha `CONTRATO_EXPIRACAO_PROXIMA` e grava `ContratoAuditLog(ALTERACAO)`; `enviar_email_avaliacao` emite `AVALIACAO_ATENDIMENTO` in-app (`/pedidos/{id}?ciclo={id}`) e e-mail com `/magic-link/{token}` (`services.py:456-587, 613-654`). 🟢
4. **Renderização e entrega SMTP/Console (`_enviar_email`):** normaliza destinatários `to` e `cc`, prefixa `[SHM] `, monta `link_final` com `settings.FRONTEND_URL`, renderiza HTML via `renderizar_email_transacional` e envia `EmailMultiAlternatives` com `fail_silently=True` (`services.py:657-705`, `email_templates.py:5-51`). 🟢
5. **Camada REST:** `NotificationViewSet` serve o sininho do usuário; `TimelineViewSet` expõe eventos filtráveis por `?pedido=`; `ConfiguracaoNotificacaoViewSet` serve a matriz administrativa com `resetar-padroes` e `testar-disparo` (`views.py:7-155`). 🟢
6. **Automação em background e CLI:** `NotificacoesConfig.ready` inicia thread daemon fora de testes/migrações/reloader pai, sincroniza os 35 eventos, executa `verificar_expiracao_contratos` no boot e agenda execuções diárias às `08:00:00` (`America/Sao_Paulo`) (`apps.py:13-99`, `verificar_expiracao_contratos.py:27-80`). 🟢

## Fluxos Alternativos
- **Evento sem configuração cadastrada no banco:** `obter_configuracao` tenta criar a linha a partir de `CONFIGURACOES_PADRAO`; se o código não estiver na lista estática, `resolver_destinatarios_evento` devolve `(True, True, set(), [])` (`config_service.py:600-624`). 🟢
- **Tentativa de desativar e-mail de evento obrigatório (`bloqueado_edicao=True`):** tanto `ConfiguracaoNotificacaoSerializer.validate` quanto `ConfiguracaoNotificacaoViewSet.update`/`partial_update` rejeitam `ativo_email=False` com HTTP 400 (`serializers.py:47-53`, `views.py:62-78`). 🟢
- **`testar-disparo` sem e-mail válido ou com falha:** se `request.user.email` for inválido ou vazio, retorna HTTP 400; se `cfg.ativo_in_app` for `True`, além do e-mail cria também uma `Notification` de teste para `request.user`; exceções levantadas fora de `send(fail_silently=True)` retornam HTTP 500 (`views.py:100-155`). 🟢
- **Fallbacks de destinatário em ciclos, saldo e expiração:** em `orcamento_apresentado` e `aceite_solicitado`, se não houver `CLIENTE_GERENTE` ativo, envia para `pedido.cliente.email_contato` e acrescenta `cliente.emails_notificacao_padrao` em CC; em saldo e expiração, se `dests_usuarios` estiver vazio, envia para `contrato.gestor_email` (`services.py:434-443, 513-514, 568-569`). 🟢
- **Idempotência diária vs `--forcar` em `verificar_expiracao_contratos`:** sem `--forcar`, ignora contratos com `ContratoAuditLog` criado hoje contendo `"{dias_restantes} dias"`; com `--forcar`, dispara mesmo repetido no dia e também abrange `0 < dias_restantes <= min(marcos_dias)` (`verificar_expiracao_contratos.py:46-59`). 🟢
- **Supressão da thread daemon em ambientes não-servidor:** quando `IS_TESTING=True`, comandos `migrate`/`makemigrations`/`collectstatic`/`test` ou processo pai do `runserver`, `NotificacoesConfig.ready` retorna imediatamente sem criar thread (`apps.py:15-27`). 🟢

## Dependências
- **`core`:** `TimeStampedModel` (`models.py:3`). 🟢
- **`accounts`:** `settings.AUTH_USER_MODEL`, `User`, `UserRole` (`models.py:2, 24, 34`, `config_service.py:2`, `services.py:6`). 🟢
- **`pedidos`, `ciclos`, `contratos`, `clientes`, `schedule`:** FKs `pedidos.Pedido`, `ciclos.Ciclo`, `schedule.Agendamento` em `TimelineEvent` (`models.py:19-21`), leitura de `contrato`/`cliente` e gravação de `ContratoAuditLog` (`services.py:532, 581`, `verificar_expiracao_contratos.py:5, 37, 49`). 🟢
- **Consumidores externos do módulo:**
  - `accounts/services.py:139` (`renderizar_email_transacional`). 🟢
  - `clientes/email_service.py:104, 238` (`obter_configuracao`) e `clientes/services.py:80-109` (`resolver_destinatarios_evento`, `_enviar_email`). 🟢
  - `contratos/email_service.py:198, 590, 848, 1056, 1251` (`obter_configuracao`) e `contratos/services.py:275, 388, 483` (`resolver_destinatarios_evento`, `Notification`). 🟢
  - `pedidos/services.py:89` (`notificar_novo_pedido`). 🟢
  - `ciclos/services.py:62, 100, 122, 143, 161, 183, 197, 339, 366, 380, 466` (`notificar_evento_ciclo`, `enviar_email_avaliacao`). 🟢
  - `comunicacao/services.py:38` (`notificar_novo_comentario`). 🟢
  - `saldo/services.py:152` (`notificar_alerta_saldo`). 🟢
  - `schedule/services.py:20-22` (`Notification`, `TimelineEvent`, `TipoEventoTimeline`, `NotificacaoConfigService`, `NotificacaoService`). 🟢
  - `frontend/src/api/client.ts:393-413` (`clientService.notificacoes` e `clientService.configuracoesNotificacoes`), `frontend/src/components/layout/Header.tsx:176-195, 455-480, 628` e `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx`. 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Matriz declarativa centralizada em `ConfiguracaoNotificacao` + `CONFIGURACOES_PADRAO` (35 eventos) permitindo governança dinâmica sem deploy | `config_service.py:7-606`, `models.py:55-86`, `views.py:37-155` | 🟢 |
| Padrões anti-fadiga de e-mail (`COMENTARIO_CRIADO`, `EXECUCAO_INICIADA`, `SCHEDULE_LEMBRETE_15M` com `ativo_email=False`) | `config_service.py:222-236, 287-301, 544-558`, `test_configuracoes_notificacoes.py:146-154` | 🟢 |
| Dupla camada de proteção contra autonotificação (`nao_enviar_autor` configurável para e-mail/CC + invariante hardcoded no in-app) | `config_service.py:660-702`, `services.py:89-92, 155-158, 401-404` | 🟢 |
| Uso de `Notification.objects.bulk_create` para alertas em lote e `select_related` em `TimelineViewSet` | `services.py:104, 170, 416, 509, 564`, `views.py:27` | 🟢 |
| Agendador diário em thread daemon embutida no `AppConfig.ready()` com bypass explícito para testes e comandos de schema | `apps.py:13-99` | 🟢 |
| Resiliência por isolamento de falhas (`try/except` com logs) em `TimelineEvent`, `ContratoAuditLog` e `_enviar_email` | `services.py:68-69, 371-372, 586-587, 701-704` | 🟢 |

## Estado Interno
- **Tabela `shm_timeline_event` (`models.py:18-31`, migrations `0001`, `0002`, `0005`):** 🟢
  - `id`: `BigAutoField` PK
  - `pedido_id`: `ForeignKey("pedidos.Pedido", on_delete=CASCADE, related_name="timeline")`
  - `ciclo_id`: `ForeignKey("ciclos.Ciclo", on_delete=SET_NULL, null=True, blank=True, related_name="timeline")`
  - `agendamento_id`: `ForeignKey("schedule.Agendamento", on_delete=SET_NULL, null=True, blank=True, related_name="timeline")` *(adicionado na migration `0005`)*
  - `tipo`: `CharField(max_length=30, choices=TipoEventoTimeline.choices)` *(11 escolhas após `0005`)*
  - `descricao`: `CharField(max_length=255)`
  - `autor_id`: `ForeignKey(AUTH_USER_MODEL, on_delete=SET_NULL, null=True, blank=True)`
  - `ip_origem`: `GenericIPAddressField(null=True, blank=True)` *(migration `0002`)*
  - `user_agent`: `TextField(null=True, blank=True)` *(migration `0002`)*
  - `timestamp`: `DateTimeField(auto_now_add=True, db_index=True)`
  - **Ordenação padrão (`Meta.ordering`):** `["-timestamp"]`. 🟢
- **Tabela `shm_notification` (`models.py:33-42`, migration `0001`):** 🟢
  - `id`: `BigAutoField` PK
  - `usuario_id`: `ForeignKey(AUTH_USER_MODEL, on_delete=CASCADE, related_name="notificacoes")`
  - `titulo`: `CharField(max_length=200)`
  - `mensagem`: `TextField`
  - `url`: `CharField(max_length=255, blank=True, null=True)`
  - `lida`: `BooleanField(default=False, db_index=True)`
  - `criado_em`, `atualizado_em`: herdados de `TimeStampedModel`
  - **Ordenação padrão (`Meta.ordering`):** `["-criado_em"]`. 🟢
- **Tabela `shm_configuracao_notificacao` (`models.py:55-86`, migrations `0003`, `0004`, `0005`):** 🟢
  - `id`: `BigAutoField` PK
  - `codigo`: `CharField(max_length=60, unique=True, db_index=True)`
  - `categoria`: `CharField(max_length=30, choices=CategoriaNotificacao.choices, db_index=True)` *(inclui `schedule` desde `0005`)*
  - `nome`: `CharField(max_length=150)`, `descricao`: `TextField`
  - `ativo_email`, `ativo_in_app`, `notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum`, `notificar_gestor_contrato`, `notificar_emails_cc`, `nao_enviar_autor` *(migration `0004`)*, `bloqueado_edicao`: `BooleanField`
  - `emails_adicionais`: `JSONField(default=list, blank=True)`
  - `criado_em`, `atualizado_em`: herdados de `TimeStampedModel`
  - **Ordenação padrão (`Meta.ordering`):** `["categoria", "codigo"]`. 🟢

### Catálogo dos 35 Eventos em `CONFIGURACOES_PADRAO` (`config_service.py:7-575`) 🟢

| Categoria | Códigos registrados (`ativo_email` / `ativo_in_app` / `nao_enviar_autor`) | Observação |
|-----------|-----------------------------------------------------------------------------|------------|
| `autenticacao` (1) | `AUTH_MAGIC_LOGIN` (`True`/`False`/`False`, `bloqueado_edicao=True`) | Sem consulta a `NotificacaoConfigService` no código consumidor (constatação no legado — backlog `gaps.md`) 🟡 |
| `clientes` (4) | `CLIENTE_CONVITE_USUARIO` (`T`/`F`/`F`), `CLIENTE_APROVACAO_CADASTRO` (`T`/`T`/`F`), `CLIENTE_CADASTRO_CONFIRMADO` (`T`/`T`/`F`), `CLIENTE_EXCLUSAO` (`T`/`T`/`F`) | Todos com consumidor ativo 🟢 |
| `contratos` (8) | `CONTRATO_CONVITE_CONFIRMACAO` (`T`/`F`/`F`), `CONTRATO_ACEITE_SOLICITADO` (`T`/`T`/`T`), `CONTRATO_ATIVADO` (`T`/`T`/`T`), `CONTRATO_MIGRACAO_SALDO` (`T`/`T`/`T`), `CONTRATO_COMPENSACAO_DEBITO` (`T`/`T`/`T`), `CONTRATO_EXPIRACAO_PROXIMA` (`T`/`T`/`F`), `CONTRATO_EXPIRADO` (`T`/`T`/`F`), `CONTRATO_DOCUMENTO_EXCLUSAO` (`T`/`T`/`T`) | `CONTRATO_EXPIRADO` e `CONTRATO_DOCUMENTO_EXCLUSAO` sem consumidor ativo no legado (backlog `gaps.md`) 🟡 |
| `saldo` (5) | `SALDO_ALERTA_80_PORCENTO` (`T`/`T`/`F`), `SALDO_ESGOTADO_OU_NEGATIVO` (`T`/`T`/`F`), `SALDO_REABASTECIMENTO` (`T`/`T`/`F`), `SALDO_MIGRACAO` (`T`/`T`/`F`), `SALDO_COMPENSACAO` (`T`/`T`/`F`) | Todos consumidos por `notificacoes/services.py` ou `saldo/services.py` 🟢 |
| `pedidos` (3) | `PEDIDO_CRIADO` (`T`/`T`/`T`), `COMENTARIO_CRIADO` (`F`/`T`/`T`), `PEDIDO_CANCELAMENTO` (`T`/`T`/`T`) | `PEDIDO_CANCELAMENTO` sem consumidor ativo no legado (backlog `gaps.md`) 🟡 |
| `ciclos` (8) | `ORCAMENTO_APRESENTADO` (`T`/`T`/`T`), `ORCAMENTO_APROVADO` (`T`/`T`/`T`), `ORCAMENTO_REJEITADO` (`T`/`T`/`T`), `EXECUCAO_INICIADA` (`F`/`T`/`T`), `ACEITE_SOLICITADO` (`T`/`T`/`T`), `CICLO_ACEITO` (`T`/`T`/`T`), `ACEITE_RECUSADO` (`T`/`T`/`T`), `AVALIACAO_ATENDIMENTO` (`T`/`T`/`T`) | Todos consumidos por `NotificacaoService` / `ciclos` 🟢 |
| `schedule` (6) | `SCHEDULE_AGENDAMENTO_CRIADO` (`T`/`T`/`T`), `SCHEDULE_AGENDAMENTO_REMARCADO` (`T`/`T`/`T`), `SCHEDULE_LEMBRETE_24H` (`T`/`T`/`F`), `SCHEDULE_LEMBRETE_30M` (`T`/`T`/`F`), `SCHEDULE_LEMBRETE_15M` (`F`/`T`/`F`), `SCHEDULE_AGENDAMENTO_CANCELADO` (`T`/`T`/`T`) | Todos consumidos por `schedule/services.py` 🟢 |
