# Módulo `ciclos` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `ciclos` implementa a decomposição atômica dos **Pedidos de Suporte** em **Ciclos de Atendimento** no **SHM — Support Hours Manager** (`backend/apps/ciclos/`). 🟢  
Controla todo o ciclo de vida operacional e financeiro de cada demanda técnica — desde a orçamentação, apresentação, aprovação/rejeição pelo cliente, execução técnica e solicitação de aceite, até o aceite formal com **trava de tolerância de +30%**, débito exclusivo das **horas reais** no saldo do contrato (`apps.saldo`), auditoria forense (`ContratoAuditLog` e `ForensicAuditService`), emissão e consumo de **Magic Links** públicos de uso único (`CicloMagicLink`), avaliação de satisfação pós-aceite (1 a 5 estrelas em `AvaliacaoCiclo`), multi-referência de anexos do pedido e sincronização automática do status do pedido pai (`apps.pedidos`). 🟢

## Responsabilidades
- Persistir as entidades `Ciclo` (`shm_ciclo`), `CicloMagicLink` (`shm_ciclo_magic_link`), `AvaliacaoCiclo` (`shm_avaliacao_ciclo`) e a tabela associativa M2M `shm_ciclo_anexos_pedido` herdando `TimeStampedModel` (`backend/apps/ciclos/models.py:27-144`). 🟢
- Classificar cada ciclo por especialidade (`TipoCiclo`, 7 opções) e gerenciar suas transições de estado (`StatusCiclo`, 7 opções) (`backend/apps/ciclos/models.py:9-25`). 🟢
- Gerenciar tokens criptográficos `UUIDv4` de uso único (`CicloMagicLink`) para aprovação de orçamento (7 dias), aceite final (7 dias) e avaliação de satisfação (`contrato.data_termino` ou 90 dias), incluindo reenvio e retrocompatibilidade com `Ciclo.token_acesso` (`backend/apps/ciclos/services.py:14-29, 175-211, 488-537`). 🟢
- Garantir a política financeira de débito exclusivo no aceite formal (aprovação de orçamento não consome horas) e validar a trava de tolerância de **+30%** sobre `horas_estimadas` (`backend/apps/ciclos/services.py:76-110, 214-369`; ADR 001 e ADR 008). 🟢
- Registrar trilha forense completa (`aprovado_*`, `aceito_*` com IP, User-Agent e método `APP` ou `MAGIC_LINK`), `ContratoAuditLog` e `ForensicAuditService` (nível `N1`) em aceites com estouro de tolerância e avaliações (`backend/apps/ciclos/services.py:255-310, 454-463`). 🟢
- Coletar e atualizar avaliações de satisfação pós-aceite (nota `1..5` e comentário) via aplicativo autenticado ou Magic Link público (`backend/apps/ciclos/services.py:396-483`, `views.py:150-168`). 🟢
- Permitir a vinculação e desvinculação multi-referência de `AnexoPedido` pertencentes ao mesmo pedido em múltiplos ciclos (`backend/apps/ciclos/views.py:25-70`, `serializers.py:26-45`). 🟢
- Sincronizar deterministicamente `Pedido.status` via `PedidoService.sincronizar_status_pedido(pedido)` e disparar notificações de ciclo de vida em modo fail-open via `NotificacaoService` (`backend/apps/ciclos/services.py:44-483`, `views.py:22-23`). 🟢
- Expor API REST autenticada em `/api/v1/ciclos/` (`CicloViewSet`) e endpoint público anônimo em `/api/v1/ciclos/publico/<uuid:token>/` (`MagicLinkCicloView`) (`backend/apps/ciclos/urls.py:1-10`, `backend/apps/ciclos/views.py:15-206`). 🟢

## Regras de Negócio
- **RN-CIC-01 — Taxonomia de tipos e estados canônicos:** `Ciclo.tipo` assume um dos 7 valores de `TipoCiclo` (`corretiva`, `evolutiva`, `preventiva`, `analise`, `consultoria`, `treinamento`, `teste`; default `analise`), e `Ciclo.status` assume um dos 7 valores de `StatusCiclo` (`orcado`, `aguardando_aprovacao`, `aprovado`, `em_execucao`, `aguardando_aceite`, `aceito`, `cancelado`; default `orcado`) (`backend/apps/ciclos/models.py:9-25, 34, 42`). 🟢
- **RN-CIC-02 — Apresentação de orçamento e emissão de Magic Link:** `CicloService.apresentar_orcamento` exige `horas_estimadas > 0` (senão levanta `ValidationError`), atualiza `horas_estimadas`, altera `status` para `aguardando_aprovacao`, registra `apresentado_em = timezone.now()`, sincroniza `Pedido.status`, gera `CicloMagicLink(APROVACAO_ORCAMENTO)` válido por 7 dias e notifica `"orcamento_apresentado"` (`backend/apps/ciclos/services.py:49-72`). 🟢
- **RN-CIC-03 — Aprovação de orçamento sem débito de saldo (ADR 001):** `CicloService.aprovar_orcamento` transiciona o ciclo para `aprovado`, registra `aprovado_em`, `aprovado_por` (se autenticado, senão `None`), `aprovado_ip`, `aprovado_user_agent` e `aprovado_metodo` (`"APP"` ou `"MAGIC_LINK"`), sincroniza o pedido e notifica `"orcamento_aprovado"` **sem debitar saldo do contrato** (`backend/apps/ciclos/services.py:76-110`, `backend/tests/test_workflow_e_ciclos.py:83-88`). 🟢
- **RN-CIC-04 — Rejeição de orçamento exclusiva via App:** `CicloService.rejeitar_orcamento` exige `justificativa.strip()` não vazia (senão `ValidationError`), reverte `status` para `orcado`, limpa `apresentado_em = None`, sincroniza o pedido e notifica `"orcamento_rejeitado"` (`backend/apps/ciclos/services.py:114-134`). Via Magic Link público, a ação `"rejeitar"` é bloqueada com HTTP `403` (`services.py:586-591`). 🟢
- **RN-CIC-05 — Execução técnica e solicitação de aceite:** `CicloService.iniciar_execucao` muda `status` para `em_execucao`, sincroniza o pedido e notifica `"execucao_iniciada"` (`services.py:138-148`). `CicloService.solicitar_aceite` muda `status` para `aguardando_aceite`, sincroniza o pedido, gera `CicloMagicLink(ACEITE_CICLO)` válido por 7 dias e notifica `"aceite_solicitado"` (`services.py:152-171`). 🟢
- **RN-CIC-06 — Reenvio de Magic Link restrito a estados de espera:** `CicloService.reenviar_magic_link` só permite reenvio quando `ciclo.status` é `aguardando_aprovacao` (gera novo `APROVACAO_ORCAMENTO` e redispara `"orcamento_apresentado"`) ou `aguardando_aceite` (gera novo `ACEITE_CICLO` e redispara `"aceite_solicitado"`), atualizando `ciclo.token_acesso`; outros estados levantam `ValidationError` (`backend/apps/ciclos/services.py:175-211`). 🟢
- **RN-CIC-07 — Trava de tolerância de +30% no aceite e em `solicitar_aceite` (`validar_tolerancia_horas`):** Quando `horas_estimadas > 0`, calcula `limite = horas_estimadas * Decimal("1.30")`. Se `horas_realizadas > limite` e `justificativa_excedente` for vazia/em branco, bloqueia levantando `ValidationError`. Quando a justificativa é fornecida, o aceite prossegue gravando `ContratoAuditLog(tipo_evento=ACEITE)` e `ForensicAuditService.registrar_evento(tipo_evento="CICLO_ACEITE_EXCECAO_TOLERANCIA", nivel_relevancia=N1)` (`backend/apps/ciclos/services.py:214-236, 249-310`). **Spec alvo validada (`questions.md#pergunta-12.2`, 2026-12-16):** a trava de +30% deve ser exigida **também em `solicitar_aceite`** (além de `aceitar_ciclo`). 🟢 *(Nota: a revisão entre `justificativa_excedente` vs bloqueio por aditivo da antiga decisão `Q-01` permanece registrada em `gaps.md` como item moderado 🟡.)*
- **RN-CIC-08 — Débito exclusivo de horas reais no aceite formal (ADR 001):** Em `CicloService.aceitar_ciclo`, após marcar `status = aceito` e gravar `aceito_em`, `aceito_por`, `aceito_ip`, `aceito_user_agent` e `aceito_metodo`, se `ciclo.horas_realizadas > 0`, invoca `SaldoService.consumir(contrato, horas=ciclo.horas_realizadas, pedido=ciclo.pedido, ciclo=ciclo, autor=ciclo.aceito_por, ip_origem=..., user_agent=..., metodo_aprovacao=metodo)` dentro da mesma transação `@transaction.atomic`, seguido da sincronização do pedido (`backend/apps/ciclos/services.py:255-326`). 🟢
- **RN-CIC-09 — Recusa de aceite exclusiva via App:** `CicloService.recusar_aceite` exige `justificativa.strip()` não vazia (senão `ValidationError`), reverte `status` para `em_execucao`, sincroniza o pedido e notifica `"aceite_recusado"` (`backend/apps/ciclos/services.py:373-392`). Via Magic Link público, a ação `"recusar"` é bloqueada com HTTP `403` (`services.py:586-591`). 🟢
- **RN-CIC-10 — Avaliação de satisfação pós-aceite (`AvaliacaoCiclo` — ADR 006):** Ao aceitar um ciclo, `aceitar_ciclo` gera `CicloMagicLink(AVALIACAO_CICLO)` com expiração em `contrato.data_termino` (23:59:59.999999 timezone-aware) ou `now + 90 dias` quando `data_termino` for nula, e chama `NotificacaoService.enviar_email_avaliacao` para `ciclo.aceito_por` (ou fallback `CLIENTE_GERENTE` ativo / primeiro usuário ativo do cliente) (`services.py:328-368`). `registrar_avaliacao` exige `ciclo.status == aceito` e nota inteira entre `1` e `5`, resolve o avaliador (usuário autenticado → `ciclo.aceito_por` → `CLIENTE_GERENTE` ativo → usuário ativo do cliente), cria ou atualiza `AvaliacaoCiclo` (relação 1:1), grava `ContratoAuditLog(AVALIACAO_CICLO)` e notifica `"ciclo_avaliado"` (`services.py:396-483`). 🟢
- **RN-CIC-11 — Magic Link público de uso único com retrocompatibilidade:** `CicloMagicLinkService.resolver_magic_link` busca o token em `CicloMagicLink` (UUID/string/hex) e, caso não encontre, faz fallback em `Ciclo.token_acesso` criando automaticamente um `CicloMagicLink` retrocompatível (`services.py:488-537`). Em `processar_acao`, rejeita `"rejeitar"`/`"recusar"` (`403`), link já usado (`409`) e link expirado (`410`); executa `"aprovar"`, `"aceitar"` ou `"avaliar"` dentro de `@transaction.atomic` e marca `usado = True`, `usado_em`, `usado_ip` e `usado_user_agent` (`services.py:576-695`). 🟢
- **RN-CIC-12 — Multi-referência M2M de anexos do pedido:** Um `Ciclo` pode referenciar zero ou mais `AnexoPedido` na tabela `shm_ciclo_anexos_pedido`. Tanto `CicloViewSet.referenciar_anexo` quanto `CicloSerializer.create` (`anexos_pedido_ids`) garantem que apenas anexos pertencentes ao mesmo `pedido` do ciclo sejam vinculados (`backend/apps/ciclos/models.py:69-75`, `views.py:25-70`, `serializers.py:26-45`). 🟢
- **RN-CIC-13 — Sincronização automática de `Pedido.status` e notificações fail-open:** Toda criação via API (`perform_create`) ou mutação de estado em `CicloService` chama `PedidoService.sincronizar_status_pedido(pedido)` (`views.py:22-23`, `services.py:44, 56, 98, 120, 141, 155, 326, 378`). Chamadas a `NotificacaoService` ocorrem em `try/except` com `logger.warning`, preservando a transação do ciclo em falhas de e-mail/notificação (`services.py:61-71, 99-109, ...`). 🟢
- **RN-CIC-14 — Isolamento multi-tenant, RBAC em CRUD e campos `read_only` no serializer (Spec alvo):** `CicloViewSet` deve filtrar `get_queryset()` por `user.cliente_id` quando o usuário for de cliente (usuário de cliente lê apenas os próprios ciclos), restringir escrita CRUD (`POST`/`PUT`/`PATCH`/`DELETE`) a `IsEmpresaUser`, e tornar `status`, `horas_realizadas`, `aprovado_*` e `aceito_*` `read_only` no `CicloSerializer` (corrigindo a permissividade do legado em `views.py:15-23`, `serializers.py:29-32`). *(Validado em `_reversa_sdd/questions.md#pergunta-8.1, 8.2`, 2026-12-16.)* 🟢
- **RN-CIC-15 — Guardas de máquina de estados, correspondência `tipo_acao` e correção de `ValidationError` em `views.py` (Spec alvo):** Registrados como **defeitos a corrigir** (`_reversa_sdd/questions.md#pergunta-11b`, 2026-12-16): (1) importar `ValidationError` em `backend/apps/ciclos/views.py` e tratar `ValidationError`/`InvalidOperation` nas actions; (2) adicionar guardas de estado de origem em `CicloService` impedindo duplo aceite/duplo débito; (3) validar correspondência entre `acao` e `magic_link.tipo_acao` em `processar_acao`. 🟢 *(Fluxo formal de `StatusCiclo.CANCELADO` + `perform_destroy` permanece como item moderado 🟡 em `gaps.md`.)*

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Criação e gestão CRUD de ciclos vinculados a um pedido e operador (`GET/POST/PUT/PATCH/DELETE /api/v1/ciclos/`) com sincronização do pedido no `POST` e suporte opcional a `anexos_pedido_ids`. 🟢 | Must | `POST /api/v1/ciclos/` cria ciclo em `orcado`, associa anexos do mesmo pedido e sincroniza `Pedido.status` para `em_orcamento` quando aplicável. |
| RF-02 | Apresentação de orçamento técnico (`POST /api/v1/ciclos/{id}/apresentar_orcamento/`) exigindo `horas_estimadas > 0`, gerando `CicloMagicLink` de 7 dias e notificando cliente (`IsEmpresaUser`). 🟢 | Must | HTTP 200 com `status="aguardando_aprovacao"`, `apresentado_em` preenchido e token UUID gerado; erro se `horas_estimadas <= 0`. |
| RF-03 | Aprovação de orçamento (`POST /api/v1/ciclos/{id}/aprovar/`, `IsClienteGerente`) registrando IP, User-Agent e `metodo="APP"` **sem debitar saldo**. 🟢 | Must | HTTP 200 com `status="aprovado"`, `aprovado_por=request.user`, `aprovado_metodo="APP"` e saldo do contrato inalterado. |
| RF-04 | Rejeição de orçamento (`POST /api/v1/ciclos/{id}/rejeitar/`, `IsClienteGerente`) exigindo `justificativa` obrigatória e retornando o ciclo para `orcado`. 🟢 | Must | HTTP 200 com `status="orcado"` e `apresentado_em=null` com justificativa válida; erro se justificativa vazia. |
| RF-05 | Início de execução (`POST /api/v1/ciclos/{id}/iniciar_execucao/`, `IsEmpresaUser`) e solicitação de aceite (`POST /api/v1/ciclos/{id}/solicitar_aceite/`, `IsEmpresaUser`) com geração de Magic Link de 7 dias. 🟢 | Must | `status` transiciona para `em_execucao` e depois `aguardando_aceite` gerando `CicloMagicLink(ACEITE_CICLO)`. |
| RF-06 | Reenvio de Magic Link (`POST /api/v1/ciclos/{id}/reenviar_magic_link/`, `IsEmpresaUser`) para ciclos em `aguardando_aprovacao` ou `aguardando_aceite`. 🟢 | Should | HTTP 200 retornando novo `magic_link_token`, `expira_em` (+7 dias) e `ciclo`; erro se ciclo estiver em outro status (ex.: `orcado`, `em_execucao`). |
| RF-07 | Aceite formal de ciclo (`POST /api/v1/ciclos/{id}/aceitar/`, `IsClienteGerente`) aplicando trava de tolerância de +30%, auditoria forense N1 em exceção, débito de `horas_realizadas` no contrato e envio de convite de avaliação. 🟢 | Must | HTTP 200 com `status="aceito"`, saldo debitado em `horas_realizadas`, `HistoricoSaldo(CONSUMO)` criado e link de avaliação emitido. Se exceder +30% sem `justificativa_excedente`, bloqueia aceite. |
| RF-08 | Recusa de aceite (`POST /api/v1/ciclos/{id}/recusar/`, `IsClienteGerente`) exigindo `justificativa` e retornando o ciclo para `em_execucao`. 🟢 | Must | HTTP 200 com `status="em_execucao"`, pedido sincronizado para `em_execucao` e notificação `"aceite_recusado"` disparada. |
| RF-09 | Avaliação de satisfação CSAT (`POST /api/v1/ciclos/{id}/avaliar/`, `IsClienteGerente`) para ciclos aceitos com nota `1..5` e comentário opcional (`AvaliacaoCiclo`). 🟢 | Should | HTTP 200 retornando `AvaliacaoCicloSerializer` com `nota` e `comentario` persistidos (criação ou atualização) e `ContratoAuditLog(AVALIACAO_CICLO)`. |
| RF-10 | Consulta e execução pública sem login via Magic Link (`GET/POST /api/v1/ciclos/publico/<uuid:token>/`) suportando `aprovar`, `aceitar` e `avaliar`, bloqueando `rejeitar`/`recusar` (`403`) e garantindo uso único (`409`) e expiração (`410`). 🟢 | Must | `GET` retorna dados completos do ciclo/contrato/tolerância; `POST` executa ação válida marcando `usado=True` com IP/UA e retorna HTTP 200. |
| RF-11 | Vinculação (`POST /api/v1/ciclos/{id}/referenciar_anexo/`) e desvinculação (`POST /api/v1/ciclos/{id}/desvincular_anexo/`) multi-referência de `AnexoPedido` do mesmo pedido (`IsEmpresaUser`). 🟢 | Should | HTTP 200 atualizando `shm_ciclo_anexos_pedido`; HTTP 400 se `anexo_id` ausente ou de outro pedido; HTTP 404 se anexo inexistente. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Autenticação obrigatória (`JWTAuthentication` / `SessionAuthentication`) para todo o `CicloViewSet` e abertura explícita (`AllowAny`, `authentication_classes = []`) apenas para `MagicLinkCicloView` | `backend/config/settings.py:185-192`, `backend/apps/ciclos/views.py:171-173` | 🟢 |
| Segurança | RBAC granular nas actions operacionais: `IsEmpresaUser` para ações técnicas (`apresentar_orcamento`, `iniciar_execucao`, `solicitar_aceite`, `reenviar_magic_link`, `referenciar_anexo`, `desvincular_anexo`) e `IsClienteGerente` (com `has_object_permission` por `cliente_id`) para decisões do cliente (`aprovar`, `rejeitar`, `aceitar`, `recusar`, `avaliar`) | `backend/apps/ciclos/views.py:25-168`, `backend/apps/core/permissions.py:10-33` | 🟢 |
| Segurança | Bloqueio de ações destrutivas/técnicas via link público (`rejeitar`/`recusar` retornam HTTP 403 no Magic Link) e uso de tokens `UUIDv4` de uso único com expiração temporal | `backend/apps/ciclos/models.py:92, 100-102`, `backend/apps/ciclos/services.py:586-607, 677-682` | 🟢 |
| Integridade | Atomicidade transacional (`@transaction.atomic`) em todas as operações de escrita do `CicloService` e em `CicloMagicLinkService.processar_acao`, garantindo rollback conjunto entre ciclo, saldo, auditoria e pedido | `backend/apps/ciclos/services.py:32, 48, 75, 113, 137, 151, 174, 239, 372, 395, 575` | 🟢 |
| Integridade | Proteção referencial `on_delete=models.PROTECT` em `Ciclo.operador` e `AvaliacaoCiclo.avaliador`, e constraint 1:1 (`OneToOneField`) entre `Ciclo` e `AvaliacaoCiclo` | `backend/apps/ciclos/models.py:36-41, 120-131` | 🟢 |
| Integridade / Auditoria | Registro forense de IP (`X-Forwarded-For` / `REMOTE_ADDR`), `User-Agent`, método (`APP`/`MAGIC_LINK`), `ContratoAuditLog` e cadeia criptográfica `ForensicAuditService` (nível `N1`) em exceções de tolerância | `backend/apps/ciclos/models.py:63-68, 104-105`, `backend/apps/core/utils.py:1-20`, `backend/apps/ciclos/services.py:272-310` | 🟢 |
| Performance | Redução de consultas no `CicloViewSet` e na resolução de Magic Link via `select_related` e `prefetch_related` (`pedido`, `operador`, `tarefas`, `anexos_pedido`) | `backend/apps/ciclos/views.py:16`, `backend/apps/ciclos/services.py:503-521` | 🟢 |
| Disponibilidade / Resiliência | Desacoplamento fail-open nas notificações de ciclo de vida, e-mail de avaliação e chamada a `ForensicAuditService` (`try/except` com `logger.warning`), evitando abortar transições críticas por indisponibilidade de SMTP/e-mail | `backend/apps/ciclos/services.py:61-71, 99-109, 121-133, 142-147, 160-170, 182-206, 286-310, 338-368, 379-391, 465-476` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Ciclo de vida completo com débito exclusivo das horas reais no aceite
Dado que existe um Pedido aberto em um Contrato ativo com saldo de 100.00h
Quando a empresa cria um Ciclo com 10.00h estimadas, apresenta orçamento, o Cliente Gerente aprova, a empresa inicia execução, aponta 8.00h realizadas em tarefas e solicita aceite
Então após a aprovação do orçamento o saldo do contrato permanece em 100.00h
E quando o Cliente Gerente concede o aceite formal em POST /api/v1/ciclos/{id}/aceitar/
Então o ciclo passa para status "aceito", o pedido passa para "concluido" (se todos os ciclos estiverem aceitos/cancelados) e o saldo do contrato é debitado em 8.00h (resultando em 92.00h).

# Cenário 2: Bloqueio e aprovação de exceção na trava de tolerância de +30%
Dado que um Ciclo foi orçado em 10.00h e possui 13.50h realizadas (acima do limite de 13.00h) em status "aguardando_aceite"
Quando o cliente tenta aceitar sem enviar "justificativa_excedente" (via CicloService ou Magic Link)
Então a operação é recusada mantendo o ciclo em "aguardando_aceite" e preservando o saldo do contrato
E quando o cliente envia o aceite com "justificativa_excedente" preenchida
Então o ciclo é aceito, o saldo é debitado em 13.50h e são gravados registros em ContratoAuditLog e ForensicAuditService (N1).

# Cenário 3: Consumo de Magic Link público e bloqueios de segurança (403, 409, 410)
Dado que foi emitido um CicloMagicLink válido de aprovação ou aceite com validade de 7 dias
Quando um usuário não autenticado envia POST /api/v1/ciclos/publico/{token}/ com acao "aprovar" ou "aceitar"
Então a API responde HTTP 200 gravando metodo="MAGIC_LINK", IP, User-Agent e marcando usado=True
E uma segunda requisição POST para o mesmo token retorna HTTP 409 (já consumido)
E uma requisição com token expirado retorna HTTP 410
E uma requisição com acao "rejeitar" ou "recusar" retorna HTTP 403 exigindo uso do aplicativo.

# Cenário 4: Reenvio de Magic Link em estados permitidos e bloqueio em outros estados
Dado que um Ciclo está em status "aguardando_aprovacao" ou "aguardando_aceite"
Quando um usuário da empresa envia POST /api/v1/ciclos/{id}/reenviar_magic_link/
Então a API responde HTTP 200 com novo magic_link_token diferente do anterior e dispara novo e-mail transacional
Mas se o ciclo estiver em "orcado" ou "em_execucao", CicloService.reenviar_magic_link levanta ValidationError.

# Cenário 5: Avaliação de satisfação pós-aceite (1 a 5 estrelas)
Dado que um Ciclo está com status "aceito"
Quando o Cliente Gerente envia POST /api/v1/ciclos/{id}/avaliar/ (ou POST /publico/{token}/ com acao "avaliar") informando nota 5 e comentário
Então é criado ou atualizado o registro AvaliacaoCiclo vinculado ao ciclo, gravado ContratoAuditLog(AVALIACAO_CICLO) e notificado "ciclo_avaliado"
Mas se o ciclo não estiver "aceito" ou a nota estiver fora de 1..5, a API responde HTTP 400.

# Cenário 6: Multi-referência e desvinculação de anexos do pedido
Dado que um Pedido possui um AnexoPedido A e dois Ciclos (Ciclo 1 e Ciclo 2)
Quando um usuário da empresa envia POST /api/v1/ciclos/{id}/referenciar_anexo/ com {"anexo_id": A.id} para ambos os ciclos
Então o anexo passa a constar em anexos_referenciados dos dois ciclos
E ao desvincular do Ciclo 1 via desvincular_anexo, o anexo permanece vinculado ao Ciclo 2 e intacto no Pedido
Mas tentar referenciar um anexo de outro pedido retorna HTTP 400.
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01, RF-02, RF-03, RF-05, RF-07 | Must | Núcleo da máquina de estados do SHM: orçamentação, aprovação, execução, trava +30% e débito real de saldo |
| RF-04, RF-08, RF-10 | Must | Fluxos essenciais de contestação (rejeição/recusa via App) e aprovação/aceite sem atrito via Magic Link público |
| RF-06, RF-09, RF-11 | Should | Funcionalidades operacionais importantes (reenvio de link, CSAT 1–5★ e multi-referência de anexos), com alternativas manuais ou via portal |
| Retrocompatibilidade via `Ciclo.token_acesso` | Could | Fallback legado em `resolver_magic_link` para tokens criados antes da tabela `CicloMagicLink` (`services.py:512-537`) |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/ciclos/models.py` | `TipoCiclo`, `StatusCiclo`, `Ciclo`, `TipoAcaoMagicLink`, `CicloMagicLink`, `AvaliacaoCiclo` | 🟢 |
| `backend/apps/ciclos/services.py` | `CicloService` (12 métodos), `CicloMagicLinkService` (3 métodos) | 🟢 |
| `backend/apps/ciclos/views.py` | `CicloViewSet` (CRUD + 11 actions), `MagicLinkCicloView` (`get`, `post`) | 🟢 |
| `backend/apps/ciclos/serializers.py` | `AvaliacaoCicloSerializer`, `CicloSerializer` | 🟢 |
| `backend/apps/ciclos/urls.py` | `router` (`CicloViewSet`) e rota `publico/<uuid:token>/` | 🟢 |
| `backend/apps/ciclos/admin.py` | `CicloAdmin`, `AvaliacaoCicloAdmin` | 🟢 |
| `backend/apps/ciclos/apps.py` | `CiclosConfig` | 🟢 |
| `backend/apps/core/permissions.py` | `IsEmpresaUser`, `IsClienteGerente` | 🟢 |
| `backend/apps/core/utils.py` | `get_client_ip`, `get_client_user_agent` | 🟢 |
| `backend/tests/test_workflow_e_ciclos.py` | `TestWorkflowCiclosESaldo` (workflow completo, trava +30%, reenvio Magic Link) | 🟢 |
| `backend/tests/test_ciclos_anexos_referencias.py` | `test_multi_referencia_anexo_pedido_em_multiplos_ciclos` | 🟢 |
