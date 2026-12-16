# Perguntas para Validação — SHM - Support Hours Manager

> Gerado pelo Revisor em 2026-12-16
> Responda cada pergunta preenchendo o campo **Resposta** e me avise quando terminar (digite `reversa`).
>
> **Status (2026-12-16 03:30):** 19/19 perguntas respondidas e incorporadas às specs pelo Revisor. Sub-itens sem resposta conclusiva (`12.1`, `12.3`, `7.5`) e decisões tecnológicas em aberto (`18.1`, `18.2`, `17.2` — contratos detalhados) foram registrados em [`gaps.md`](file:///home/andre/Work/active/shm/_reversa_sdd/gaps.md).

---

## Pergunta 1

**Contexto:** Módulo `accounts` — `UserListCreateView` em `backend/apps/accounts/views.py:34, 41-44`
**Spec afetada:** [`_reversa_sdd/accounts/requirements.md`], [`_reversa_sdd/accounts/design.md`], [`_reversa_sdd/accounts/tasks.md`]
**Pergunta:** O endpoint `GET /api/v1/auth/users/` hoje retorna todos os usuários do sistema (`User.objects.select_related("cliente").all()`) para qualquer usuário autenticado (`IsAuthenticated`), incluindo `CLIENTE_GERENTE` e `CLIENTE_ANALISTA`. Isso é intencional ou a listagem deve filtrar por `request.user.cliente` quando o solicitante for usuário de cliente (ou restringir a `IsEmpresaUser`)?
**Impacto:** Define se o isolamento multi-tenant será exigido como requisito obrigatório (`RF-07`) ou se a visibilidade global será mantida na spec de `accounts`.

✅ Respondida
**Resposta:** o isolamento multi-tenant será exigido como requisito obrigatório (`RF-07`) 

---

## Pergunta 2

**Contexto:** Módulo `accounts` — `AuthService.verificar_magic_login` em `backend/apps/accounts/services.py:179-213` (`EC-ACC-01`, `EC-ACC-02`, `EC-ACC-03`)
**Spec afetada:** [`_reversa_sdd/accounts/requirements.md`], [`_reversa_sdd/accounts/design.md`], [`_reversa_sdd/accounts/tasks.md`], [`_reversa_sdd/accounts/edge-cases.md`]
**Pergunta:** Ao consumir um Magic Link de login (`POST /api/v1/auth/magic-link/verify/`), o sistema não revalida `user.is_active` (só checado na solicitação), não valida previamente UUID malformado (retornando HTTP 400 em vez de 404) e não usa `transaction.atomic()` + `select_for_update()`. A spec alvo deve exigir bloqueio explícito para `is_active=False` no consumo, retorno HTTP 404 para UUID malformado e lock transacional contra uso concorrente?
**Impacto:** Atualiza `RN-ACC-10` e define critérios de aceite de segurança e concorrência na autenticação sem senha.

✅ Respondida
**Resposta:** A spec alvo deve exigir

---

## Pergunta 3

**Contexto:** Módulo `clientes` — `ClienteSerializer.aceite_token` (`serializers.py:67, 130-132`), `reenviar_aprovacao` (`views.py:227`) e `sincronizar_drive` (`views.py:40-43, 54-66`)
**Spec afetada:** [`_reversa_sdd/clientes/requirements.md`], [`_reversa_sdd/clientes/design.md`], [`_reversa_sdd/clientes/tasks.md`]
**Pergunta:** (1) O `aceite_token` em `ClienteSerializer` e o campo `token` retornado em `POST /api/v1/clientes/{id}/reenviar_aprovacao/` devem ser ocultados quando `settings.DEBUG = False` e restringidos para não expor o token a perfis não administrativos (`CLIENTE_ANALISTA`)? (2) O endpoint `POST /api/v1/clientes/{id}/sincronizar_drive/` deve exigir `IsEmpresaAdmin` ou `_check_cliente_gerente_access` em vez de aceitar qualquer `IsAuthenticated` (incluindo `CLIENTE_ANALISTA`)?
**Impacto:** Define regras de exposição de tokens sensíveis em produção e fecha a matriz RBAC do módulo `clientes`.

✅ Respondida
**Resposta:** 1: sim devem ser ocultados, 2: deve exigir `IsEmpresaAdmin`

---

## Pergunta 4

**Contexto:** Módulo `clientes` — `Cliente.cnpj` e `Cliente.cpf` em `backend/apps/clientes/models.py:63, 69` e `serializers.py:142-164`
**Spec afetada:** [`_reversa_sdd/clientes/requirements.md`], [`_reversa_sdd/clientes/design.md`], [`_reversa_sdd/clientes/tasks.md`]
**Pergunta:** Os campos `cnpj` (para `PJ`) e `cpf` (para `PF`) devem possuir restrição de unicidade (`unique=True` ou validação no serializer/service) para impedir múltiplos cadastros de clientes com o mesmo documento, ou a duplicidade é permitida (ex.: filiais/unidades distintas)?
**Impacto:** Define constraint de banco/validação de domínio na criação e edição de clientes.

✅ Respondida
**Resposta:** devem possuir restrição de unicidade

---

## Pergunta 5

**Contexto:** RBAC transversal — `IsEmpresaUser` e `IsClienteGerente` (`backend/apps/core/permissions.py:10-32`), `clientes` (`_check_cliente_gerente_access`), `contratos` (`views.py:60-63, 225-568`), `notificacoes` (`ConfiguracaoNotificacaoViewSet`)
**Spec afetada:** [`_reversa_sdd/core/tasks.md`], [`_reversa_sdd/clientes/tasks.md`], [`_reversa_sdd/contratos/tasks.md`], [`_reversa_sdd/notificacoes/tasks.md`], [`_reversa_sdd/permissions.md`]
**Pergunta:** Sobre a matriz RBAC entre papéis da empresa e do cliente:
1. Em `core/permissions.py`, o bug de precedência `and`/`or` em `IsEmpresaUser` (que permite `is_staff` sem checar `is_authenticated`), a inclusão de `is_superuser` em `IsEmpresaUser` e o *fail-open* em `IsClienteGerente.has_object_permission` (`return True` quando não há `pedido`/`cliente_id`) devem ser corrigidos para *fail-closed*?
2. O papel `EMPRESA_TECNICO` deve realmente manter acesso administrativo em `clientes` (criar/desativar colaboradores, trocar e-mail do Drive, atualizar perfil), `contratos` (e-mails, documentos, extrato) e `notificacoes/configuracoes` (`ConfiguracaoNotificacaoViewSet`), ou essas ações devem ser restritas a `EMPRESA_ADMIN`?
3. O papel `CLIENTE_ANALISTA` deve continuar acessando `auditoria`, `trilha_forense`, `verificar_integridade` e `extrato` de contratos do seu cliente?
**Impacto:** Padroniza e consolida toda a política de autorização em `permissions.md` e nas specs de `core`, `clientes`, `contratos` e `notificacoes`.

✅ Respondida
**Resposta:** 1: sim, 2: ações devem ser restritas a `EMPRESA_ADMIN, 3: sim`

---

## Pergunta 6

**Contexto:** Módulo `comunicacao` — `IsAuthorOrReadOnly` em `backend/apps/comunicacao/views.py:10-20` (`EC-COM-07`)
**Spec afetada:** [`_reversa_sdd/comunicacao/requirements.md`], [`_reversa_sdd/comunicacao/edge-cases.md`]
**Pergunta:** Atualmente `IsAuthorOrReadOnly` bloqueia até mesmo `EMPRESA_ADMIN` de editar/excluir comentários ou remover anexos de outros usuários via API REST. O papel `EMPRESA_ADMIN` deve ter permissão de moderação sobre comentários/anexos de terceiros, ou a edição/remoção deve permanecer exclusiva ao autor original?
**Impacto:** Altera a regra de permissão de escrita em `/api/v1/comunicacao/comentarios/{id}/` e `/remover_anexo/`.

✅ Respondida
**Resposta:** deve ter permissão de moderação sobre comentários/anexos de terceiros

---

## Pergunta 7

**Contexto:** Módulo `pedidos` — `PedidoService.criar_pedido`, `sincronizar_status_pedido`, `PedidoViewSet` e `sincronizar_storage` (`backend/apps/pedidos/services.py:34-141`, `views.py:31-116`, `EC-PED-01` a `EC-PED-05`, `EC-PED-11`)
**Spec afetada:** [`_reversa_sdd/pedidos/requirements.md`], [`_reversa_sdd/pedidos/tasks.md`], [`_reversa_sdd/pedidos/edge-cases.md`]
**Pergunta:** Sobre regras de negócio e autorização de `pedidos`:
1. Na criação/edição de pedido por usuário de cliente, o sistema deve rejeitar `contrato` cujo `contrato.cliente_id != user.cliente_id`?
2. É permitido abrir novos pedidos vinculados a contratos com status `rascunho`, `aguardando_aceite`, `vencido` ou `cancelado`, ou apenas em contratos `ativo`?
3. Quais papéis (`EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `CLIENTE_GERENTE`, `CLIENTE_ANALISTA`) podem executar `PUT`/`PATCH`/`DELETE` em pedidos e `adicionar_anexos` após conclusão/cancelamento?
4. Como um pedido deve atingir `StatusPedido.CANCELADO`, e o que deve ocorrer quando todos os seus ciclos estiverem em `cancelado` (hoje `sincronizar_status_pedido` promove o pedido para `concluido`)?
5. A ação manual `POST /api/v1/pedidos/{id}/sincronizar_storage/` deve continuar síncrona para retornar o status atualizado imediatamente ou deve rodar em background thread?
**Impacto:** Define invariantes de integridade multi-tenant, máquina de estados de `Pedido` e contrato de execução do sync manual.

✅ Respondida
**Resposta:** 1: sim, 2: apenas em contratos `ativo, 3: nenhum palpel, 4:` quando todos os seus ciclos estiverem em `cancelado o pedido é cancelado, 5: deve manter` integridade multi-tenant

---

## Pergunta 8

**Contexto:** Módulos `ciclos` e `tarefas` — `CicloViewSet` (`backend/apps/ciclos/views.py:15-24`, `serializers.py:16-45`) e `TarefaViewSet` (`backend/apps/tarefas/views.py:9-36`, `EC-TAR-01` a `EC-TAR-03`)
**Spec afetada:** [`_reversa_sdd/ciclos/requirements.md`], [`_reversa_sdd/ciclos/tasks.md`], [`_reversa_sdd/tarefas/requirements.md`], [`_reversa_sdd/tarefas/tasks.md`]
**Pergunta:** Sobre isolamento, imutabilidade e ciclo de vida em `ciclos` e `tarefas`:
1. `CicloViewSet` e `TarefaViewSet` devem filtrar `get_queryset()` por `user.cliente_id` quando o usuário for de cliente (hoje qualquer autenticado lê ciclos e tarefas de qualquer cliente)?
2. No `CicloViewSet`, `POST`/`PUT`/`PATCH`/`DELETE` devem ser restritos a `IsEmpresaUser` (ou `IsEmpresaAdmin`), e os campos `status`, `horas_realizadas`, `aprovado_*` e `aceito_*` no `CicloSerializer` devem ser `read_only`?
3. O CRUD de `Tarefa` (criação, edição e remoção) deve ser bloqueado quando o `Ciclo` pai estiver em `aceito` ou `cancelado`, e o campo `ciclo` na `Tarefa` deve ser imutável após a criação (ou recalcular ambos os ciclos ao mover)?
**Impacto:** Fecha lacunas críticas de multi-tenancy e impede alteração retroativa de horas após débito financeiro no saldo.

✅ Respondida
**Resposta:** 1: o usuário for de cliente só lê o dele, 2: devem ser read/only, 3: deve ser bloqueado quando o `Ciclo` pai estiver em `aceito` ou `cancelado`

---

## Pergunta 9

**Contexto:** Módulo `comunicacao` — `ComentarioViewSet`, `ReacaoComentario` e `converter_em_tarefa` (`EC-COM-01` a `EC-COM-05`, `EC-COM-09`, `EC-COM-10`)
**Spec afetada:** [`_reversa_sdd/comunicacao/requirements.md`], [`_reversa_sdd/comunicacao/edge-cases.md`], [`_reversa_sdd/comunicacao/tasks.md`]
**Pergunta:** Sobre integridade e padronização no módulo `comunicacao`:
1. Usuários não-empresa sem vínculo (`cliente_id=None`) devem receber queryset vazio na listagem (`EC-COM-01`), e o `POST /comentarios/` deve validar ownership do `ciclo` (impedindo IDOR entre clientes) e correspondência `comentario.ciclo == parent.ciclo` (`EC-COM-02`)?
2. `ReacaoComentario.tipo` tem `default="curtir"` no model mas a API/frontend usa `"like"` hardcoded (`EC-COM-03`): qual valor canônico deve ser adotado (e a unicidade/toggle deve considerar múltiplos tipos de reação ou apenas curtida única)?
3. Deve ser bloqueada a reconversão duplicada de um comentário em tarefa (`converter_em_tarefa`) e tratado `InvalidOperation` em `horas_estimadas` (`EC-COM-04`)?
4. Comentários com profundidade >= 2 devem ser exibidos na árvore padrão (`EC-COM-05`) ou o limite em 1 nível de resposta é intencional?
**Impacto:** Corrige lacunas de segurança (IDOR/cross-tenant) e alinha contrato de reações, árvore de respostas e conversão em tarefa.

✅ Respondida
**Resposta:** 1: sim, 2: apenas curtida única, 3: sim, 4: devem ser exibidos na árvore padrão

---

## Pergunta 10

**Contexto:** Módulo `notificacoes` — `TimelineViewSet` e `NotificationViewSet` (`EC-NOT-01`, `EC-NOT-02`)
**Spec afetada:** [`_reversa_sdd/notificacoes/requirements.md`], [`_reversa_sdd/notificacoes/edge-cases.md`], [`_reversa_sdd/notificacoes/tasks.md`]
**Pergunta:** Atualmente `TimelineViewSet` permite que qualquer usuário autenticado leia eventos (inclusive IP e User-Agent forenses) de pedidos/clientes de outros tenants (`EC-NOT-01`), e `NotificationViewSet` expõe `ModelViewSet` completo com `usuario` gravável, permitindo que um usuário crie/forje notificações in-app para outro usuário (`EC-NOT-02`). A especificação alvo deve restringir `TimelineViewSet` ao tenant do usuário (`pedido__cliente_id`) e tornar `NotificationViewSet` somente leitura no CRUD (permitindo apenas `marcar_lida`, `marcar_todas_lidas` e exclusão própria)?
**Impacto:** Elimina vazamento cross-tenant de histórico/metadados forenses e bloqueia forjamento de notificações internas.

✅ Respondida
**Resposta:** sim

---

## Pergunta 11

**Contexto:** Defeitos técnicos observados no código atual (`contratos/views.py`, `ciclos/views.py`, `notificacoes`, `frontend`)
**Spec afetada:** [`_reversa_sdd/contratos/tasks.md`], [`_reversa_sdd/ciclos/tasks.md`], [`_reversa_sdd/notificacoes/tasks.md`], [`_reversa_sdd/frontend/tasks.md`]
**Pergunta:** Foram identificados defeitos técnicos objetivos no legado atual:
- **Backend:** (a) `NameError` em `ContratoViewSet.reenviar_convite_email` por falta de import de `timedelta` e `ContratoEmailNotificacaoSerializer`; (b) `NameError` em `ciclos/views.py` (`reenviar_magic_link`/`aceitar`) por falta de import de `ValidationError`, e ausência de guardas de estado em `CicloService` + validação de `acao` vs `magic_link.tipo_acao`; (c) `ConfiguracaoNotificacaoViewSet` paginado em `20` de `35` eventos, aceitando `POST`/`DELETE`, e `garantir_configuracoes_padrao()` no startup sobrescrevendo alterações de `nao_enviar_autor`.
- **Frontend:** (d) violação de *Rules of Hooks* em `ConfiguracoesNotificacoesPage.tsx`; (e) divergência algorítmica do `SCRIPT_PYTHON_VERIFICADOR` (`verificador_script.ts` vs `canonical_json.py` do backend); (f) conflito de roteamento no Nginx (`/admin/` interceptando rotas da SPA e precedência regex sobre `/media/` em `frontend/nginx.conf`).
Todos esses itens devem ser registrados nas specs como **defeitos a corrigir** com o comportamento-alvo corrigido (ou algum deles possui razão específica para manter o comportamento atual)?
**Impacto:** Define o comportamento canônico nas specs de `contratos`, `ciclos`, `notificacoes` e `frontend` para futuras implementações e migrações.

✅ Respondida
**Resposta:** devem ser registrados nas specs como **defeitos a corrigir**

---

## Pergunta 12

**Contexto:** Módulos `ciclos` e `domain.md` — Trava de tolerância de +30% (`CicloService.validar_tolerancia_horas` em `services.py:221-236` vs `Q-01` e `ADR-008`, `EC-CIC-08`, `EC-CIC-09`)
**Spec afetada:** [`_reversa_sdd/domain.md`], [`_reversa_sdd/ciclos/requirements.md`], [`_reversa_sdd/ciclos/tasks.md`], [`_reversa_sdd/adrs/008-trava-tolerancia-ciclos.md`]
**Pergunta:** (1) Há divergência entre a decisão histórica `Q-01` (`questions.md` de `2026-08-27` / `ADR-008`, que previam bloqueio do aceite acima de +30% exigindo emissão e aprovação de aditivo/reorçamento) e o código atual (`CicloService.validar_tolerancia_horas`, que permite formalizar o aceite acima de +30% mediante preenchimento de `justificativa_excedente` + auditoria forense N1). Qual regra deve prevalecer na especificação canônica? (2) A trava de +30% deve permanecer apenas em `aceitar_ciclo` ou também ser exigida em `solicitar_aceite`? (3) Deve haver fluxo formal de serviço para `StatusCiclo.CANCELADO` com recálculo do status do pedido também no `DELETE`?
**Impacto:** Resolve a principal contradição documental de domínio (`domain.md` Seção 5, item 1) e define o fluxo oficial da trava de +30% e cancelamento de ciclos.

✅ Respondida
**Resposta:** também ser exigida em `solicitar_aceite`

---

## Pergunta 13

**Contexto:** Módulo `contratos` — `ExtratoPdfService` (`pdf_service.py`) e `ContratoSerializer` vs `obter_dados_extrato` (`tasks.md`)
**Spec afetada:** [`_reversa_sdd/contratos/requirements.md`], [`_reversa_sdd/contratos/design.md`], [`_reversa_sdd/contratos/tasks.md`]
**Pergunta:** Sobre o Extrato Oficial do Contrato:
1. Embutir `hash_final` dentro do próprio PDF gerado faz com que o SHA-256 exibido no rodapé seja matematicamente diferente do SHA-256 do arquivo binário salvo em disco na 2ª passagem. O código impresso no PDF deve ser definido como um código de verificação/conteúdo distinto do `hash_final` do arquivo binário em disco?
2. O caminho de salvamento em `MEDIA_ROOT` deve incluir timestamp/UUID para evitar sobrescrita de extratos gerados no mesmo mês?
3. O cálculo de `creditos_migrados` deve ser unificado entre `ContratoSerializer` e `obter_dados_extrato`?
**Impacto:** Garante verificabilidade pericial consistente dos PDFs emitidos, preservação de histórico de extratos mensais e consistência numérica entre tela e PDF.

✅ Respondida
**Resposta:** 1: O código impresso no PDF deve ser definido como um código de verificação/conteúdo distinto, 2: sim, 3: sim

---

## Pergunta 14

**Contexto:** Módulo `contratos` — Exposição de tokens, cobertura de auditoria forense N1 e estados terminais (`EC-CNT-09`, `tasks.md`)
**Spec afetada:** [`_reversa_sdd/contratos/requirements.md`], [`_reversa_sdd/contratos/tasks.md`], [`_reversa_sdd/contratos/edge-cases.md`]
**Pergunta:** (1) `aceite_token` e `destinatarios[].token` em `ContratoSerializer` / `reenviar_aceite` devem ser ocultados quando `DEBUG=False` e para perfis não administrativos? (2) A gravação de eventos forenses N1 (`ForensicAuditService`) deve ser estendida para criação, edição, cancelamento, conclusão, aceite e gestão de documentos de contrato, e em caso de falha forense deve ser *fail-closed* (abortando a transação, como em `clientes.excluir_cliente`) ou *best-effort*? (3) As ações `cancelar` e `concluir` devem bloquear transições entre estados terminais (`concluido` ↔ `cancelado`) e exigir ausência de pedidos/ciclos em aberto?
**Impacto:** Define nível de rigor forense, segurança de tokens contratuais e invariantes da máquina de estados de `Contrato`.

✅ Respondida
**Resposta:** 1: sim, 2: sim. 3: sim

---

## Pergunta 15

**Contexto:** Módulo `saldo` — `TipoOperacaoSaldo.ESTORNO`, `HistoricoSaldo`, `SaldoService.transferir` e `ADR-007` (`EC-SAL-01` a `EC-SAL-10`, `tasks.md`)
**Spec afetada:** [`_reversa_sdd/saldo/requirements.md`], [`_reversa_sdd/saldo/design.md`], [`_reversa_sdd/saldo/tasks.md`]
**Pergunta:** Sobre a governança contábil do módulo `saldo`:
1. Como deve funcionar o fluxo de serviço, endpoint e permissão para `TipoOperacaoSaldo.ESTORNO` e `operacao_original_id` (atualmente existentes apenas no model, sem endpoint/serviço)?
2. `HistoricoSaldo` deve receber trava técnica de imutabilidade em `save()`/`delete()` e bloqueio total de edição/exclusão no `HistoricoSaldoAdmin` (`EC-SAL-02`)?
3. `SaldoService.transferir` deve gravar evento em `ForensicAuditService`, `ContratoAuditLog` e registrar IP/User-Agent (`EC-SAL-04`)?
4. Em `ContratoService.criar_contrato`, falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar a criação do contrato via rollback completo (conforme `ADR-007`, `EC-SAL-08`), e entradas inválidas (`InvalidOperation`, `Contrato.DoesNotExist`, `quantidade <= 0` em `migrar` e `motivo` obrigatório em `reabastecer`) devem retornar HTTP 400 padronizado?
**Impacto:** Consolida a atomicidade financeira e auditabilidade do ledger de horas e alinha implementação com o `ADR-007`.

✅ Respondida
**Resposta:** sim

---

## Pergunta 16

**Contexto:** Módulos `notificacoes` e `contratos` — Governança de disparos (`EC-NOT-05` a `EC-NOT-08`, `EC-CNT-11`)
**Spec afetada:** [`_reversa_sdd/notificacoes/requirements.md`], [`_reversa_sdd/contratos/requirements.md`], [`_reversa_sdd/notificacoes/edge-cases.md`]
**Pergunta:** Sobre regras de entrega de notificações e e-mails:
1. `NotificacaoConfigService` deve governar também `enviar_extrato_oficial_email` (respeitando `ativo=True` em `ContratoEmailNotificacao` e validando destinatários vinculados) e os canais de e-mail em `notificar_evento_ciclo` (`EC-NOT-05`, `EC-CNT-11`)?
2. Quando o administrador desativa todos os papéis de usuário de uma notificação (`dests_cfg` vazio), o sistema deve suprimir o envio em vez de aplicar fallback para `_obter_destinatarios_envolvidos` (`EC-NOT-06`)?
3. Em `renderizar_email_transacional` (`EC-NOT-07`) e `_enviar_email` (`EC-NOT-08`): deve-se aplicar escape HTML na mensagem, tornar dinâmico o rodapé fixo de `"7 dias"`, permitir envio `CC-only` (quando `emails_adicionais`/CC existir mesmo sem usuário `to`) e desativar `fail_silently=True` no endpoint `testar-disparo`?
**Impacto:** Garante aderência real do painel de configuração de notificações e elimina falhas silenciosas/XSS em e-mails transacionais.

✅ Respondida
**Resposta:** sim

---

## Pergunta 17

**Contexto:** Módulo `schedule` — `AgendamentoViewSet`, `StatusAgendamento`, `StatusPresenca` e `GoogleCalendarService` (`EC-SCH-01` a `EC-SCH-07`, `domain.md`)
**Spec afetada:** [`_reversa_sdd/schedule/requirements.md`], [`_reversa_sdd/schedule/tasks.md`], [`_reversa_sdd/domain.md`]
**Pergunta:** Sobre o módulo de agendamentos (`schedule`):
1. `AgendamentoViewSet` deve bloquear `PUT`/`DELETE`, adotar serializer dedicado de atualização em `PATCH`, restringir autorização e exigir justificativa mínima em `POST /agendamentos/{id}/cancelar/`, além de corrigir `timezone.localtime()` nas strings e fallback não-Workspace em `GoogleCalendarService.atualizar_evento`?
2. Os enums declarados no model para `StatusAgendamento` (`em_andamento`, `realizado`) e `StatusPresenca` (RSVP) serão implementados com rotinas/endpoints próprios de transição, ou devem ser documentados como estados reservados/não automatizados?
**Impacto:** Alinha contratos HTTP de `schedule`, corrige divergências de fuso/Calendar e fecha a lacuna de máquina de estados de reuniões.

✅ Respondida
**Resposta:** sim

---

## Pergunta 18

**Contexto:** Infraestrutura, Cron em Produção e Storage Híbrido (`core/tasks.md`, `notificacoes/edge-cases.md`, `schedule/tasks.md`, `domain.md`)
**Spec afetada:** [`_reversa_sdd/domain.md`], [`_reversa_sdd/deployment.md`], [`_reversa_sdd/core/tasks.md`], [`_reversa_sdd/notificacoes/tasks.md`], [`_reversa_sdd/schedule/tasks.md`]
**Pergunta:** Sobre operação periódica e Storage Híbrido em produção:
1. Qual será a estratégia oficial de execução periódica no `docker-compose.prod.yml` para os comandos `enviar_extratos_mensais`, `verificar_expiracao_contratos`, `processar_lembretes_schedule` e `sincronizar_storage_drive` (ex.: serviço `cron`/worker dedicado ou Celery/Beat)? E a thread daemon de expiração iniciada em `NotificacoesConfig.ready()` deve ser substituída por tarefa agendada única para evitar duplicidade entre múltiplos workers (`EC-NOT-09`)?
2. Para o Storage Híbrido (`core`): deseja migrar as threads daemon para uma fila durável (Celery/RQ ou job de recuperação para registros presos em `SINCRONIZANDO`), unificar `calcular_hash_sha256` e incluir `ExtratoOficialGerado` / `ContratoDocumento` no backfill de `sincronizar_storage_drive`?
3. Uploads `.svg` devem ser sanitizados contra XSS (ou removidos da whitelist) e validados por MIME/magic bytes reais (`EC-CORE-03`)?
**Impacto:** Atualiza `deployment.md`, `domain.md` e as specs de operação resiliente de `core`, `notificacoes` e `schedule`.

✅ Respondida
**Resposta:** sim

---

## Pergunta 19

**Contexto:** Hardening de `core` e `frontend` (`EC-CORE-02`, `EC-CORE-05`, `EC-CORE-06`, `EC-CORE-07`, `EC-FRONT-03` a `EC-FRONT-08`)
**Spec afetada:** [`_reversa_sdd/core/tasks.md`], [`_reversa_sdd/frontend/tasks.md`], [`_reversa_sdd/frontend/edge-cases.md`]
**Pergunta:** Sobre ajustes finais de plataforma no backend (`core`) e SPA (`frontend`):
1. **Core:** Devemos especificar cache compartilhado (ex.: Redis) e validação hex para `ConfiguracaoBranding` em ambiente multi-worker, remoção do import de `unittest.mock.MagicMock` em produção + cache de `access_token` OAuth2 + parametrização do e-mail corporativo padrão, trava de ambiente em `seed_demo_data`, padronização da versão `2.6.0` (vs `2.3.0` em `SPECTACULAR_SETTINGS`), política de `HTTP_X_FORWARDED_FOR` confiável e exibição controlada de erros em `DEBUG=True`?
2. **Frontend:** As rotas `/admin/dashboard`, `/admin/pedidos/:id/analise` e `/admin/ciclos/:id/execucao` devem receber guard explícito contra acesso por usuários de cliente no client-side? Ao falhar o refresh JWT, o sistema deve limpar o `AuthContext` e redirecionar para `/login` em vez de manter sessão "zumbi" (`EC-FRONT-04`)? Além disso, devemos especificar sincronização de `EXTENSOES_PROIBIDAS` (12 vs 14, adicionando `app` e `pif`), correção do `ThemeContext` para acompanhar `prefers-color-scheme` e adoção de `vitest` + modularização dos 5 componentes > 1.200 linhas?
**Impacto:** Fecha todas as lacunas remanescentes de infraestrutura transversal e arquitetura da SPA nas specs de `core` e `frontend`.

✅ Respondida
**Resposta:** sim

---

## Referência Histórica — Decisões Homologadas Anteriormente (2026-08-27)

> As decisões abaixo constavam da versão anterior de `_reversa_sdd/questions.md` (antes da re-extração completa de 2026-12-15):
>
> - **Q-01 (Em revalidação na Pergunta 12):** Política de tolerância de **30% de horas excedentes** sobre `horas_estimadas`; na versão histórica constava trava exigindo aditivo prévio acima de 30%, enquanto o código atual permite aceite mediante `justificativa_excedente` + auditoria forense N1.
> - **Q-02 (🟢 Homologado e refletido no código):** Sugestão e migração assistida de saldo remanescente de contratos vencidos na criação/renovação de contratos do mesmo cliente (implementado em `002-migracao-saldo-contratos`).
> - **Q-03 (🟢 Homologado e refletido no código):** Escopo atual mantém notificações transacionais via E-mail (SMTP) e Magic Links; suporte a WhatsApp Business API e Telegram Bot API registrado no backlog futuro (`_reversa_sdd/gaps.md`).
