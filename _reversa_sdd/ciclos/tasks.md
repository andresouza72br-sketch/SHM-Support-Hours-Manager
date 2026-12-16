# Módulo `ciclos` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências listadas em `design.md` disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `drf-spectacular >=0.28.0`). 🟢
- [ ] Apps dependentes e compartilhadas disponíveis: `core` (`TimeStampedModel`, `IsEmpresaUser`, `IsClienteGerente`, `get_client_ip`, `get_client_user_agent`), `accounts` (`AUTH_USER_MODEL`, `UserRole`), `pedidos` (`Pedido`, `AnexoPedido`, `PedidoService`, `AnexoPedidoSerializer`), `tarefas` (`TarefaSerializer`), `saldo` (`SaldoService`), `contratos` (`ContratoAuditLog`, `ForensicAuditService`) e `notificacoes` (`NotificacaoService`). 🟢
- [ ] Fluxo de reenvio de e-mails e links públicos (`FRONTEND_URL` / rotas `/magic-link/:token`) alinhado com `notificacoes` e `frontend`. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar enums `TipoCiclo`, `StatusCiclo` e modelo `Ciclo` (incluindo M2M `anexos_pedido`)**
  - Origem no legado: `backend/apps/ciclos/models.py:9-84`
  - Critério de pronto: Tabela `shm_ciclo` criada herdando `TimeStampedModel`, com 7 tipos em `TipoCiclo`, 7 estados em `StatusCiclo` (default `orcado`, indexado), `pedido` (`CASCADE`), `operador` (`PROTECT`), `horas_estimadas`/`horas_realizadas` (`DecimalField(8,2)`), `token_acesso` (`UUIDField` único), campos forenses (`aprovado_*`, `aceito_*`) e M2M `anexos_pedido` em `shm_ciclo_anexos_pedido`.
  - Confiança: 🟢

- [ ] **T-02 — Implementar `TipoAcaoMagicLink`, `CicloMagicLink` e `AvaliacaoCiclo`**
  - Origem no legado: `backend/apps/ciclos/models.py:86-144`
  - Critério de pronto: Tabela `shm_ciclo_magic_link` com PK UUID, `tipo_acao` (`aprovacao_orcamento`, `aceite_ciclo`, `avaliacao_ciclo`), `token` UUID único indexado, `expira_em`, `usado`, `usado_em`, `usado_ip`, `usado_user_agent`; tabela `shm_avaliacao_ciclo` com `OneToOneField` para `Ciclo`, `avaliador` (`PROTECT`), `nota` (`MinValueValidator(1)`, `MaxValueValidator(5)`) e `comentario` (`max_length=2000`).
  - Confiança: 🟢

- [ ] **T-03 — Implementar geração de Magic Link e criação/orçamentação em `CicloService`**
  - Origem no legado: `backend/apps/ciclos/services.py:14-72`
  - Critério de pronto: `gerar_magic_link` cria `CicloMagicLink` (default `+7 dias`) e atualiza `ciclo.token_acesso`; `criar_ciclo` cria ciclo `ORCADO` e sincroniza `Pedido`; `apresentar_orcamento` exige `horas_estimadas > 0`, grava `apresentado_em`, muda para `AGUARDANDO_APROVACAO`, gera link `APROVACAO_ORCAMENTO`, sincroniza `Pedido` e notifica `"orcamento_apresentado"` em fail-open.
  - Confiança: 🟢

- [ ] **T-04 — Implementar `aprovar_orcamento` e `rejeitar_orcamento` em `CicloService`**
  - Origem no legado: `backend/apps/ciclos/services.py:76-134`
  - Critério de pronto: `aprovar_orcamento` atualiza para `APROVADO` gravando `aprovado_em`, `aprovado_por` (se autenticado), `aprovado_ip`, `aprovado_user_agent`, `aprovado_metodo`, sincroniza pedido e notifica `"orcamento_aprovado"` **sem debitar saldo**; `rejeitar_orcamento` exige `justificativa` não vazia, volta para `ORCADO` (`apresentado_em=None`), sincroniza e notifica `"orcamento_rejeitado"`.
  - Confiança: 🟢

- [ ] **T-05 — Implementar `iniciar_execucao`, `solicitar_aceite` e `reenviar_magic_link`**
  - Origem no legado: `backend/apps/ciclos/services.py:138-211`
  - Critério de pronto: `iniciar_execucao` muda para `EM_EXECUCAO`, sincroniza e notifica `"execucao_iniciada"`; `solicitar_aceite` muda para `AGUARDANDO_ACEITE`, sincroniza, gera `CicloMagicLink(ACEITE_CICLO)` e notifica `"aceite_solicitado"`; `reenviar_magic_link` aceita somente `AGUARDANDO_APROVACAO` ou `AGUARDANDO_ACEITE`, renova link de 7 dias, redispara notificação e levanta `ValidationError` em outros estados.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `validar_tolerancia_horas` (+30%) e `aceitar_ciclo` com auditoria e débito**
  - Origem no legado: `backend/apps/ciclos/services.py:214-369`
  - Critério de pronto: `validar_tolerancia_horas` valida `horas_realizadas > horas_estimadas * Decimal("1.30")` exigindo `justificativa` não vazia; `aceitar_ciclo` grava `ACEITO` + campos forenses `aceito_*`, cria `ContratoAuditLog(ACEITE)` e tenta `ForensicAuditService.registrar_evento(CICLO_ACEITE_EXCECAO_TOLERANCIA, N1)` em caso de excesso, chama `SaldoService.consumir` se `horas_realizadas > 0`, sincroniza `Pedido`, gera `CicloMagicLink(AVALIACAO_CICLO)` (`data_termino` ou `+90 dias`) e dispara `"ciclo_aceito"` + `enviar_email_avaliacao`.
  - Confiança: 🟢

- [ ] **T-07 — Implementar `recusar_aceite` e `registrar_avaliacao` em `CicloService`**
  - Origem no legado: `backend/apps/ciclos/services.py:373-483`
  - Critério de pronto: `recusar_aceite` exige `justificativa` não vazia, reverte para `EM_EXECUCAO`, sincroniza pedido e notifica `"aceite_recusado"`; `registrar_avaliacao` exige `status == ACEITO` e `1 <= int(nota) <= 5`, resolve `avaliador_real` (usuário → `aceito_por` → `CLIENTE_GERENTE` → usuário ativo do cliente), faz `update_or_create` em `AvaliacaoCiclo`, grava `ContratoAuditLog(AVALIACAO_CICLO)` e notifica `"ciclo_avaliado"`.
  - Confiança: 🟢

- [ ] **T-08 — Implementar `CicloMagicLinkService` (resolução, visualização e processamento single-use)**
  - Origem no legado: `backend/apps/ciclos/services.py:488-695`
  - Critério de pronto: `resolver_magic_link` busca `CicloMagicLink` (UUID/string/hex) com fallback retrocompatível para `Ciclo.token_acesso`; `obter_dados_visualizacao` retorna dados do pedido/cliente/contrato, saldo e flags de tolerância/expiração/uso; `processar_acao` bloqueia `rejeitar`/`recusar` (`403`), usado (`409`), expirado (`410`), executa `aprovar`/`aceitar`/`avaliar` e marca `usado=True` com IP/UA.
  - Confiança: 🟢

- [ ] **T-09 — Implementar `AvaliacaoCicloSerializer` e `CicloSerializer`**
  - Origem no legado: `backend/apps/ciclos/serializers.py:1-45`
  - Critério de pronto: `AvaliacaoCicloSerializer` expõe `avaliador_nome` e `avaliador_empresa`; `CicloSerializer` expõe `fields="__all__"`, `tarefas` (`TarefaSerializer`), `avaliacao`, `pedido_protocolo`, `pedido_assunto`, `cliente_id`, `cliente_nome`, `anexos_referenciados` (`AnexoPedidoSerializer`) e `anexos_pedido_ids` (`write_only`) filtrando anexos do mesmo pedido no `create()`.
  - Confiança: 🟢

- [ ] **T-10 — Implementar `CicloViewSet` (CRUD + 11 actions operacionais)**
  - Origem no legado: `backend/apps/ciclos/views.py:15-168`
  - Critério de pronto: `CicloViewSet` configurado com `select_related("pedido", "operador")` e `prefetch_related("tarefas", "anexos_pedido")`, `perform_create` sincronizando `Pedido`, actions `IsEmpresaUser` (`referenciar_anexo`, `desvincular_anexo`, `apresentar_orcamento`, `iniciar_execucao`, `solicitar_aceite`, `reenviar_magic_link`) e actions `IsClienteGerente` (`aprovar`, `rejeitar`, `aceitar`, `recusar`, `avaliar`) capturando IP/UA.
  - Confiança: 🟢

- [ ] **T-11 — Implementar `MagicLinkCicloView` (`GET` e `POST` públicos)**
  - Origem no legado: `backend/apps/ciclos/views.py:171-206`
  - Critério de pronto: `authentication_classes = []` e `permission_classes = [AllowAny]`; `GET` retorna `obter_dados_visualizacao` + `CicloSerializer` (ou `404`); `POST` delega a `CicloMagicLinkService.processar_acao` passando `request.data`, IP e User-Agent e retorna o `status_code` e payload resultantes.
  - Confiança: 🟢

- [ ] **T-12 — Registrar URLs e Django Admin de `ciclos`**
  - Origem no legado: `backend/apps/ciclos/urls.py:1-10`, `backend/config/urls.py:38`, `backend/apps/ciclos/admin.py:1-18`, `backend/apps/ciclos/apps.py:1-5`
  - Critério de pronto: `/api/v1/ciclos/` expõe `publico/<uuid:token>/` (`ciclo_magic_link`) antes das rotas `DefaultRouter` (`basename="ciclos"`); `CicloAdmin` e `AvaliacaoCicloAdmin` registrados no Admin.
  - Confiança: 🟢

- [ ] **T-13 — Validar integrações cruzadas com `pedidos`, `tarefas`, `saldo`, `contratos` e `notificacoes`**
  - Origem no legado: `backend/apps/pedidos/services.py:120-141`, `backend/apps/tarefas/`, `backend/apps/saldo/services.py:92-120`, `backend/apps/contratos/services.py:531`, `backend/apps/notificacoes/services.py:326, 613`
  - Critério de pronto: Apontamento em `Tarefa` atualiza `ciclo.horas_realizadas`; mutações de ciclo atualizam `Pedido.status`; `aceitar_ciclo` cria `HistoricoSaldo(CONSUMO)`; `contratos` lê ciclos para Raio-X e extratos; `notificacoes` cria `TimelineEvent` e envia e-mails.
  - Confiança: 🟢

## Tarefas de Teste

- [ ] **TT-01 — Happy path completo de ciclo + débito real no aceite** (coberto parcialmente no legado em `backend/tests/test_workflow_e_ciclos.py:50-139`): validar criação, apresentação de orçamento, aprovação **sem débito**, execução com tarefas, solicitação de aceite, aceite formal, débito em `SaldoService` e criação de `HistoricoSaldo`. 🟢
- [ ] **TT-02 — Trava de tolerância de +30% (exato 30%, bloqueio >30% sem justificativa, sucesso >30% com justificativa + auditoria)** (coberto no legado em `backend/tests/test_workflow_e_ciclos.py:166-300`): validar também `ForensicAuditService` (nível `N1`) no aceite de exceção. 🟢
- [ ] **TT-03 — Reenvio de Magic Link via Service e REST API** (coberto no legado em `backend/tests/test_workflow_e_ciclos.py:302-395`): validar bloqueio em `ORCADO`/`EM_EXECUCAO`, renovação de token em `AGUARDANDO_APROVACAO`/`AGUARDANDO_ACEITE` e disparo de e-mail. 🟢
- [ ] **TT-04 — Multi-referência e desvinculação de anexos** (coberto no legado em `backend/tests/test_ciclos_anexos_referencias.py:61-106`): adicionar testes HTTP para `POST /referenciar_anexo/` (mesmo pedido vs pedido diferente vs 404), `POST /desvincular_anexo/` e `anexos_pedido_ids` na criação via API. 🟢
- [ ] **TT-05 — Magic Link público (`GET`/`POST /api/v1/ciclos/publico/<uuid:token>/`)**: testar `aprovar`, `aceitar` (com e sem excedente +30%), `avaliar`, bloqueio `403` para `rejeitar`/`recusar`, uso único `409`, expiração `410`, token inexistente `404` e retrocompatibilidade via `Ciclo.token_acesso`. 🟢
- [ ] **TT-06 — Rejeição de orçamento e recusa de aceite via App**: validar obrigatoriedade de `justificativa`, retorno para `orcado`/`em_execucao`, limpeza de `apresentado_em` e notificação com supressão do autor. 🟢
- [ ] **TT-07 — Avaliação de satisfação pós-aceite (`POST /{id}/avaliar/` e Magic Link)**: validar criação e atualização (`update_or_create`), restrição a ciclos `aceito`, validação de nota `1..5`, fallback de `avaliador_real`, criação de `ContratoAuditLog(AVALIACAO_CICLO)` e geração do link com `data_termino` ou `+90 dias`. 🟢
- [ ] **TT-08 — Regressão de bugs identificados nas views (`EC-CIC-01`)**: testar resposta HTTP em `POST /reenviar_magic_link/` inválido e `POST /aceitar/` bloqueado por +30% (atualmente gera `NameError` por ausência de `from django.core.exceptions import ValidationError` em `views.py`). 🟢
- [ ] **TT-09 — Permissões RBAC e isolamento multi-tenant (`EC-CIC-02`, `EC-CIC-03`)**: verificar comportamento de `IsEmpresaUser` e `IsClienteGerente` (cross-tenant em `has_object_permission`) nas actions e lacunas atuais em CRUD padrão. 🟢

## Tarefas de Migração de Dados (se aplicável)

- [ ] **TM-01 — Aplicar migrações `0001` a `0006` de `apps.ciclos`**
  - Origem no legado: `backend/apps/ciclos/migrations/0001_initial.py` até `0006_ciclo_anexos_pedido.py`
  - Critério de pronto: Tabelas `shm_ciclo`, `shm_ciclo_magic_link`, `shm_avaliacao_ciclo` e `shm_ciclo_anexos_pedido` aplicadas com campos forenses (`aprovado_*`, `aceito_*`) e escolhas atualizadas de `TipoCiclo`.
  - Confiança: 🟢

## Ordem Sugerida
1. `T-01` e `T-02` para criar todas as tabelas e constraints de `ciclos`.
2. `T-03`, `T-04`, `T-05`, `T-06`, `T-07` e `T-08` para consolidar toda a regra de negócio, trava +30%, débito de saldo, avaliações e Magic Links na camada de serviços.
3. `T-09`, `T-10`, `T-11` e `T-12` para expor serializers, ViewSet, endpoint público, URLs e Admin.
4. `T-13` e `TT-01`..`TT-09` para validar integrações cruzadas e cobrir lacunas de teste e erros HTTP.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢 / 🟡)
- **Defeitos a corrigir em `views.py` e `CicloService` (`questions.md#pergunta-11b`, 2026-12-16):** Importar `ValidationError` em `backend/apps/ciclos/views.py`, tratar `ValidationError`/`InvalidOperation` nas actions, adicionar guardas de estado de origem em `CicloService` (impedindo duplo aceite/duplo débito) e validar `acao` vs `magic_link.tipo_acao` em `processar_acao`. 🟢
- **Isolamento multi-tenant e `read_only` no `CicloSerializer` (`questions.md#pergunta-8.1, 8.2`, 2026-12-16):** `CicloViewSet.get_queryset()` deve filtrar por `user.cliente_id` para clientes, escrita CRUD restrita à empresa, e `status`, `horas_realizadas`, `aprovado_*` e `aceito_*` definidos como `read_only` no `CicloSerializer`. 🟢
- **Trava de +30% também em `solicitar_aceite` (`questions.md#pergunta-12.2`, 2026-12-16):** Exigir a trava de tolerância de +30% também em `solicitar_aceite` (além de `aceitar_ciclo`). 🟢
- **Sub-itens moderados (`questions.md#pergunta-12.1, 12.3`):** Reconciliação conceitual entre `justificativa_excedente` vs aditivo (`ADR-008` / `Q-01`) e fluxo formal de `StatusCiclo.CANCELADO` + `perform_destroy` sincronizando o pedido permanecem registrados como observações moderadas em `_reversa_sdd/gaps.md`. 🟡
