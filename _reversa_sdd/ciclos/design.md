# Módulo `ciclos` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/ciclos/`)
Mapeados em `backend/config/urls.py:38` → `backend/apps/ciclos/urls.py:5-10` via `DefaultRouter` e rota pública dedicada. 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/ciclos/` | Query param `page` (`PAGE_SIZE=20`) | Lista paginada `CicloSerializer` | 200, 401 | `IsAuthenticated` (`views.py:15-17`) 🟢 |
| POST | `/api/v1/ciclos/` | `CicloSerializer` (`pedido`, `tipo`, `contexto`, `operador?`, `horas_estimadas?`, `anexos_pedido_ids?`) | `CicloSerializer` | 201, 400, 401 | `IsAuthenticated` (`views.py:19-23`) 🟢 |
| GET | `/api/v1/ciclos/{id}/` | `id: integer` | `CicloSerializer` | 200, 401, 404 | `IsAuthenticated` 🟢 |
| PUT | `/api/v1/ciclos/{id}/` | `CicloSerializer` completo | `CicloSerializer` | 200, 400, 401, 404 | `IsAuthenticated` 🟢 |
| PATCH | `/api/v1/ciclos/{id}/` | Parcial de `CicloSerializer` | `CicloSerializer` | 200, 400, 401, 404 | `IsAuthenticated` 🟢 |
| DELETE | `/api/v1/ciclos/{id}/` | `id: integer` | — | 204, 401, 404 | `IsAuthenticated` 🟢 |
| POST | `/api/v1/ciclos/{id}/referenciar_anexo/` | `{"anexo_id": int}` | `{detail, ciclo_id, anexo_id, total_referenciados}` | 200, 400, 401, 403, 404 | `IsEmpresaUser` (`views.py:25-50`) 🟢 |
| POST | `/api/v1/ciclos/{id}/desvincular_anexo/` | `{"anexo_id": int}` | `{detail, ciclo_id, anexo_id}` | 200, 400, 401, 403, 404 | `IsEmpresaUser` (`views.py:52-70`) 🟢 |
| POST | `/api/v1/ciclos/{id}/apresentar_orcamento/` | `{"horas_estimadas": decimal}` | `CicloSerializer` | 200, 401, 403, 404 *(500 se `horas <= 0`)* | `IsEmpresaUser` (`views.py:72-77`) 🟢 |
| POST | `/api/v1/ciclos/{id}/aprovar/` | Corpo vazio (`{}`) | `CicloSerializer` | 200, 401, 403, 404 | `IsClienteGerente` (`views.py:79-85`) 🟢 |
| POST | `/api/v1/ciclos/{id}/rejeitar/` | `{"justificativa": str}` | `CicloSerializer` | 200, 401, 403, 404 *(500 se justificativa vazia)* | `IsClienteGerente` (`views.py:87-94`) 🟢 |
| POST | `/api/v1/ciclos/{id}/iniciar_execucao/` | Corpo vazio (`{}`) | `CicloSerializer` | 200, 401, 403, 404 | `IsEmpresaUser` (`views.py:96-100`) 🟢 |
| POST | `/api/v1/ciclos/{id}/solicitar_aceite/` | Corpo vazio (`{}`) | `CicloSerializer` | 200, 401, 403, 404 | `IsEmpresaUser` (`views.py:102-106`) 🟢 |
| POST | `/api/v1/ciclos/{id}/reenviar_magic_link/` | Corpo vazio (`{}`) | `{detail, magic_link_token, expira_em, ciclo}` | 200, 401, 403, 404 *(500 por `NameError` em L119)* | `IsEmpresaUser` (`views.py:108-120`) 🟢 |
| POST | `/api/v1/ciclos/{id}/aceitar/` | `{"justificativa_excedente"?: str}` | `CicloSerializer` | 200, 401, 403, 404 *(500 por `NameError` em L138)* | `IsClienteGerente` (`views.py:122-139`) 🟢 |
| POST | `/api/v1/ciclos/{id}/recusar/` | `{"justificativa": str}` | `CicloSerializer` | 200, 401, 403, 404 *(500 se justificativa vazia)* | `IsClienteGerente` (`views.py:141-148`) 🟢 |
| POST | `/api/v1/ciclos/{id}/avaliar/` | `{"nota": int, "comentario"?: str}` | `AvaliacaoCicloSerializer` | 200, 400, 401, 403, 404 | `IsClienteGerente` (`views.py:150-168`) 🟢 |
| GET | `/api/v1/ciclos/publico/<uuid:token>/` | `token: uuid` (path) | Dados do ciclo, contrato, tolerância e metadados do token | 200, 404 | `AllowAny` (`views.py:171-183`) 🟢 |
| POST | `/api/v1/ciclos/publico/<uuid:token>/` | `{"acao": "aprovar\|aceitar\|avaliar\|rejeitar\|recusar", ...}` | `{detail, contrato_numero, cliente_nome, usado_em, ip_origem, metodo}` | 200, 400, 403, 404, 409, 410 | `AllowAny` (`views.py:185-206`) 🟢 |

### Classes, Models, Serializers e Serviços

| Símbolo | Assinatura / Tipo | Retorno | Observação |
|---------|-------------------|---------|------------|
| `TipoCiclo` | `models.TextChoices` | Enum (`7` tipos) | `corretiva`, `evolutiva`, `preventiva`, `analise`, `consultoria`, `treinamento`, `teste` (`models.py:9-16`) 🟢 |
| `StatusCiclo` | `models.TextChoices` | Enum (`7` estados) | `orcado`, `aguardando_aprovacao`, `aprovado`, `em_execucao`, `aguardando_aceite`, `aceito`, `cancelado` (`models.py:18-25`) 🟢 |
| `TipoAcaoMagicLink` | `models.TextChoices` | Enum (`3` ações) | `aprovacao_orcamento`, `aceite_ciclo`, `avaliacao_ciclo` (`models.py:86-89`) 🟢 |
| `Ciclo` | `TimeStampedModel` (`shm_ciclo`) | Model | Entidade principal com FK `pedido` (`CASCADE`), `operador` (`PROTECT`), `anexos_pedido` (`M2M`), campos forenses (`models.py:27-84`) 🟢 |
| `CicloMagicLink` | `TimeStampedModel` (`shm_ciclo_magic_link`) | Model | PK `UUIDField`, `ciclo` (`CASCADE`), `tipo_acao`, `token` (`UUIDField` único), `expira_em`, `usado*` (`models.py:91-114`) 🟢 |
| `AvaliacaoCiclo` | `TimeStampedModel` (`shm_avaliacao_ciclo`) | Model | `OneToOneField(Ciclo)`, `avaliador` (`PROTECT`), `nota` (`1..5`), `comentario` (`max_length=2000`) (`models.py:117-144`) 🟢 |
| `CicloService.gerar_magic_link` | `(ciclo, tipo_acao, expira_em=None)` | `CicloMagicLink` | Cria `CicloMagicLink` (default +7 dias) e espelha `token` em `ciclo.token_acesso` (`services.py:14-29`) 🟢 |
| `CicloService.criar_ciclo` | `(pedido_id, tipo, contexto, operador, horas_estimadas=0)` | `Ciclo` | `@transaction.atomic`; cria ciclo `ORCADO` e sincroniza `Pedido` (`services.py:33-45`) 🟢 |
| `CicloService.apresentar_orcamento` | `(ciclo, horas_estimadas, usuario=None)` | `Ciclo` | `@transaction.atomic`; valida `>0`, muda para `AGUARDANDO_APROVACAO`, gera link e notifica (`services.py:49-72`) 🟢 |
| `CicloService.aprovar_orcamento` | `(ciclo, usuario=None, ip_origem=None, user_agent=None, metodo="APP")` | `Ciclo` | `@transaction.atomic`; muda para `APROVADO`, grava trilha forense, sincroniza e notifica sem debitar saldo (`services.py:76-110`) 🟢 |
| `CicloService.rejeitar_orcamento` | `(ciclo, justificativa, usuario=None, ip_origem=None, user_agent=None)` | `Ciclo` | `@transaction.atomic`; exige justificativa, volta para `ORCADO` (`apresentado_em=None`) e notifica (`services.py:114-134`) 🟢 |
| `CicloService.iniciar_execucao` | `(ciclo, usuario=None)` | `Ciclo` | `@transaction.atomic`; muda para `EM_EXECUCAO`, sincroniza e notifica (`services.py:138-148`) 🟢 |
| `CicloService.solicitar_aceite` | `(ciclo, usuario=None)` | `Ciclo` | `@transaction.atomic`; muda para `AGUARDANDO_ACEITE`, gera link 7d e notifica (`services.py:152-171`) 🟢 |
| `CicloService.reenviar_magic_link` | `(ciclo, usuario=None)` | `tuple[Ciclo, CicloMagicLink]` | `@transaction.atomic`; renova link apenas em `AGUARDANDO_APROVACAO` ou `AGUARDANDO_ACEITE` (`services.py:175-211`) 🟢 |
| `CicloService.validar_tolerancia_horas` | `(horas_estimadas, horas_realizadas, justificativa="")` | `tuple[bool, Decimal]` | Checa `horas_realizadas > horas_estimadas * 1.30`; exige justificativa se exceder (`services.py:214-236`) 🟢 |
| `CicloService.aceitar_ciclo` | `(ciclo, usuario=None, ip_origem=None, user_agent=None, metodo="APP", justificativa_excedente="")` | `Ciclo` | `@transaction.atomic`; valida +30%, marca `ACEITO`, audita exceção, debita saldo real, gera link avaliação e notifica (`services.py:240-369`) 🟢 |
| `CicloService.recusar_aceite` | `(ciclo, justificativa, usuario=None, ip_origem=None, user_agent=None)` | `Ciclo` | `@transaction.atomic`; exige justificativa, volta para `EM_EXECUCAO`, sincroniza e notifica (`services.py:373-392`) 🟢 |
| `CicloService.registrar_avaliacao` | `(ciclo, nota, comentario="", usuario=None, ip_origem="", user_agent="", via_magic_link=False)` | `dict` | `@transaction.atomic`; valida `ACEITO` e nota `1..5`, faz `update_or_create` em `AvaliacaoCiclo`, audita e notifica (`services.py:396-483`) 🟢 |
| `CicloMagicLinkService.resolver_magic_link` | `(token: str)` | `CicloMagicLink \| None` | Busca por `UUID`/string/hex em `CicloMagicLink`; fallback cria registro a partir de `Ciclo.token_acesso` (`services.py:488-537`) 🟢 |
| `CicloMagicLinkService.obter_dados_visualizacao` | `(magic_link: CicloMagicLink)` | `dict` | Monta contexto com `saldo`, `excede_tolerancia`, `limite_tolerancia`, `expirado` e `usado` (`services.py:540-572`) 🟢 |
| `CicloMagicLinkService.processar_acao` | `(magic_link, acao, dados=None, usuario=None, ip_origem="", user_agent="")` | `dict` | `@transaction.atomic`; bloqueia recusa (`403`), usado (`409`), expirado (`410`); despacha `aprovar`/`aceitar`/`avaliar` e queima token (`services.py:576-695`) 🟢 |
| `AvaliacaoCicloSerializer` | `ModelSerializer` | `dict` | Expõe avaliação + `avaliador_nome` e `avaliador_empresa` (`serializers.py:6-13`) 🟢 |
| `CicloSerializer` | `ModelSerializer` | `dict` | `fields="__all__"`, inclui `tarefas`, `avaliacao`, `anexos_referenciados`, `anexos_pedido_ids` (`serializers.py:16-45`) 🟢 |
| `CicloViewSet` | `viewsets.ModelViewSet` | ViewSet | CRUD + 11 `@action(detail=True)` com `select_related` e `prefetch_related` (`views.py:15-168`) 🟢 |
| `MagicLinkCicloView` | `APIView` | View | Endpoints públicos `GET`/`POST` sem autenticação (`views.py:171-206`) 🟢 |

## Fluxos Principais

### 1. Decomposição, Orçamentação e Aprovação/Rejeição
1. O operador cria o ciclo via `POST /api/v1/ciclos/` (`CicloViewSet.perform_create` define `operador` e chama `PedidoService.sincronizar_status_pedido`) ou internamente via `CicloService.criar_ciclo` (`views.py:19-23`, `services.py:33-45`). 🟢
2. O técnico envia `POST /api/v1/ciclos/{id}/apresentar_orcamento/` com `horas_estimadas`. `CicloService.apresentar_orcamento` valida `horas_estimadas > 0`, muda `status` para `aguardando_aprovacao`, preenche `apresentado_em`, sincroniza o pedido, cria `CicloMagicLink(APROVACAO_ORCAMENTO)` (7 dias) e notifica `"orcamento_apresentado"` (`views.py:72-77`, `services.py:49-72`). 🟢
3. O `CLIENTE_GERENTE` aprova via `POST /{id}/aprovar/` (`metodo="APP"`) ou via Magic Link (`metodo="MAGIC_LINK"`). `aprovar_orcamento` grava `aprovado_em`, `aprovado_por`, `aprovado_ip`, `aprovado_user_agent` e `aprovado_metodo`, atualiza `status = aprovado`, sincroniza o pedido e notifica `"orcamento_aprovado"` **sem debitar saldo** (`services.py:76-110`). 🟢
4. Caso discorde, o `CLIENTE_GERENTE` deve usar `POST /{id}/rejeitar/` no App enviando `justificativa`; o ciclo volta a `orcado` com `apresentado_em = None` e notifica `"orcamento_rejeitado"` (`views.py:87-94`, `services.py:114-134`). 🟢

### 2. Execução, Solicitação de Aceite, Trava (+30%) e Débito Real
1. O técnico inicia o trabalho via `POST /{id}/iniciar_execucao/` (`status = em_execucao`) e aponta tarefas no módulo `tarefas`, cujo `post_save`/`post_delete` recalcula `ciclo.horas_realizadas` (`services.py:138-148`, `tarefas/models.py`). 🟢
2. Ao concluir as entregas, o técnico aciona `POST /{id}/solicitar_aceite/`, transicionando para `aguardando_aceite`, gerando `CicloMagicLink(ACEITE_CICLO)` (7 dias) e notificando `"aceite_solicitado"` (`services.py:152-171`). 🟢
3. Na etapa de aceite (`POST /{id}/aceitar/` ou Magic Link `"aceitar"`), `aceitar_ciclo` executa `validar_tolerancia_horas(horas_estimadas, horas_realizadas, justificativa_excedente)` (`services.py:214-236, 249-253`). 🟢
4. Se `horas_estimadas > 0` e `horas_realizadas > horas_estimadas * Decimal("1.30")` sem `justificativa_excedente`, `ValidationError` aborta a transação. Com justificativa válida (ou dentro da tolerância), o ciclo passa a `aceito` com trilha forense (`aceito_em`, `aceito_por`, `aceito_ip`, `aceito_user_agent`, `aceito_metodo`) (`services.py:255-269`). 🟢
5. Em caso de excesso de tolerância (`excesso_tolerancia == True`) com contrato vinculado, registra `ContratoAuditLog(ACEITE)` e tenta gravar evento `N1` em `ForensicAuditService.registrar_evento(tipo_evento="CICLO_ACEITE_EXCECAO_TOLERANCIA")` dentro de `try/except` (`services.py:272-310`). 🟢
6. Se `ciclo.horas_realizadas > 0`, chama `SaldoService.consumir(...)` debitando o saldo real do contrato via ledger imutável e lock `select_for_update()` em `Contrato`, e depois chama `PedidoService.sincronizar_status_pedido` (`services.py:313-326`, `saldo/services.py:92-120`). 🟢
7. Por fim, cria `CicloMagicLink(AVALIACAO_CICLO)` (expiração em `contrato.data_termino` às `23:59:59.999999` ou `+90 dias`), notifica `"ciclo_aceito"` e dispara `NotificacaoService.enviar_email_avaliacao` para o destinatário resolvido (`services.py:328-368`). 🟢

### 3. Resolução e Processamento de Magic Link Público (`/publico/<uuid:token>/`)
1. `GET /api/v1/ciclos/publico/<uuid:token>/` chama `resolver_magic_link(token)`, que tenta encontrar o UUID (ou string/hex) em `CicloMagicLink` e faz fallback para `Ciclo.token_acesso` criando registro retrocompatível (`views.py:175-183`, `services.py:488-537`). 🟢
2. `obter_dados_visualizacao(magic_link)` calcula `limite_tolerancia = round(horas_estimadas * 1.30, 2)`, `excede_tolerancia`, `expirado`, `usado`, `contrato_saldo` e devolve junto com `CicloSerializer` (`services.py:540-572`, `views.py:180-183`). 🟢
3. `POST /api/v1/ciclos/publico/<uuid:token>/` chama `processar_acao` (`@transaction.atomic`): bloqueia `rejeitar`/`recusar` (`403`), link já usado (`409`) e link expirado (`410`); executa `"aprovar"`, `"aceitar"` ou `"avaliar"`; marca `magic_link.usado = True`, `usado_em`, `usado_ip`, `usado_user_agent`; e retorna HTTP 200 com o resumo da operação (`views.py:185-206`, `services.py:576-695`). 🟢

### 4. Avaliação de Satisfação Pós-Aceite (`APP` e `MAGIC_LINK`)
1. Via `POST /api/v1/ciclos/{id}/avaliar/` (`IsClienteGerente`) ou `POST /publico/{token}/` com `acao="avaliar"`, `CicloService.registrar_avaliacao` valida `ciclo.status == aceito` e nota inteira entre `1` e `5` (`views.py:150-168`, `services.py:396-420`). 🟢
2. Resolve `avaliador_real` na cadeia: `usuario` autenticado → `ciclo.aceito_por` → primeiro `CLIENTE_GERENTE` ativo do cliente → primeiro usuário ativo do cliente (`services.py:422-437`). 🟢
3. Executa `AvaliacaoCiclo.objects.update_or_create(ciclo=ciclo, defaults=...)`, grava `ContratoAuditLog(AVALIACAO_CICLO)` e dispara notificação `"ciclo_avaliado"` (`services.py:440-476`). 🟢

### 5. Multi-Referência de Anexos do Pedido
1. Na criação (`CicloSerializer.create`), o campo `write_only` `anexos_pedido_ids` filtra `AnexoPedido.objects.filter(id__in=anexos_ids, pedido=ciclo.pedido)` e associa via `ciclo.anexos_pedido.set(...)` (`serializers.py:27, 38-45`). 🟢
2. Em ciclos existentes, `POST /{id}/referenciar_anexo/` valida presença de `anexo_id`, existência do `AnexoPedido` (`404`) e igualdade `anexo.pedido_id == ciclo.pedido_id` (`400`), adicionando na M2M; `POST /{id}/desvincular_anexo/` remove a associação sem excluir o anexo do pedido (`views.py:25-70`). 🟢

## Fluxos Alternativos e de Erro
- **Fallback de destinatário/avaliador quando aceite ocorre sem sessão (`MAGIC_LINK`):** Como `MagicLinkCicloView` tem `authentication_classes = []`, `ciclo.aceito_por` é salvo como `None`. Para envio do e-mail de avaliação e registro de `AvaliacaoCiclo`, o sistema busca o primeiro usuário `CLIENTE_GERENTE` ativo do `pedido.cliente` e, na ausência dele, qualquer usuário ativo do cliente (`services.py:349-363, 422-437`). 🟢
- **Erro não tratado em `ValidationError` nas views (`reenviar_magic_link` e `aceitar`):** Ambas as actions possuem `except ValidationError as e:` (`views.py:119, 138`), porém `ValidationError` não está importada em `backend/apps/ciclos/views.py:1-14`, gerando `NameError` (HTTP 500) sempre que `reenviar_magic_link` ou `aceitar` falham na validação de negócio. 🟢
- **Conversão direta sem `try/except` em `apresentar_orcamento`, `rejeitar`, `recusar`:** `Decimal(str(...))` sem tratamento lança `InvalidOperation`, e `ValidationError` lançada pelo service não é capturada nas respectivas actions (`views.py:75, 93, 147`). 🟢
- **Token inválido ou já consumido em `MagicLinkCicloView`:** Retorna `404` se não encontrado em `CicloMagicLink` nem em `Ciclo.token_acesso`; `409` se `usado=True`; `410` se `now > expira_em`; `400` se `acao` desconhecida ou `ValidationError` em `aceitar` / erro de validação em `avaliar` (`views.py:177-189, 203-204`, `services.py:593-675`). 🟢

## Dependências

### Dependências Consumidas por `ciclos`
- `apps.core` — `TimeStampedModel` (`models.py:6`), `IsEmpresaUser` e `IsClienteGerente` (`views.py:12`), `get_client_ip` e `get_client_user_agent` (`views.py:13`). 🟢
- `apps.pedidos` — `Pedido` (`FK CASCADE`), `AnexoPedido` (`M2M`), `AnexoPedidoSerializer` (`serializers.py:35`) e `PedidoService.sincronizar_status_pedido` (`services.py:8`, `views.py:22`). 🟢
- `apps.tarefas` — `TarefaSerializer` para serialização aninhada de tarefas do ciclo (`serializers.py:3, 20`). 🟢
- `apps.saldo` — `SaldoService.consumir` para débito atômico das horas reais no aceite (`services.py:313-324`). 🟢
- `apps.contratos` — `ContratoAuditLog`, `TipoEventoContratoAudit`, `NivelRelevanciaAudit` e `ForensicAuditService.registrar_evento` (`services.py:273-308, 410, 455`). 🟢
- `apps.notificacoes` — `NotificacaoService.notificar_evento_ciclo` e `enviar_email_avaliacao` (`services.py:62-69, 366, ...`). 🟢
- `apps.accounts` — `AUTH_USER_MODEL` (`operador`, `aprovado_por`, `aceito_por`, `avaliador`) e `UserRole.CLIENTE_GERENTE` (`models.py:37, 48, 56, 127`, `services.py:352, 425`). 🟢

### Módulos que Dependem de `ciclos`
- `apps.pedidos` — `PedidoService.sincronizar_status_pedido` consulta `Ciclo.objects.filter(pedido=pedido)` e `PedidoDetailSerializer` serializa ciclos via `CicloSerializer` (`pedidos/services.py:122`, `pedidos/serializers.py:83`). 🟢
- `apps.tarefas` — `Tarefa.ciclo` (`FK`) e signals/serviços de recálculo de `ciclo.horas_realizadas`. 🟢
- `apps.contratos` — `contratos/services.py:531` e `enviar_extratos_mensais.py:8` importam `Ciclo` e `StatusCiclo` para compor o Raio-X e extratos oficiais. 🟢
- `apps.schedule` — `schedule/serializers.py:15` importa `Ciclo` para metadados de reuniões vinculadas. 🟢
- `apps.core.management.commands.seed_demo_data` — cria ciclos demo (`seed_demo_data.py:19`). 🟢
- `frontend` — consome endpoints `/api/v1/ciclos/` e `/api/v1/ciclos/publico/<uuid:token>/` nas telas de detalhe do pedido, modal de orçamento/aceite e página pública de Magic Link. 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Débito no saldo ocorre somente no aceite formal pelas horas reais, nunca na aprovação do orçamento (ADR 001) | `services.py:76-110, 313-324`, `test_workflow_e_ciclos.py:83-139` | 🟢 |
| Tokens de aprovação/aceite/avaliação externalizados em tabela `CicloMagicLink` com single-use, mantendo `Ciclo.token_acesso` por retrocompatibilidade (ADR 003) | `models.py:62, 91-114`, `services.py:488-537` | 🟢 |
| Bloqueio de rejeição/recusa via Magic Link (`403`) exigindo justificativa técnica autenticada no App (ADR 003) | `services.py:586-591`, `views.py:87-94, 141-148` | 🟢 |
| Trava de tolerância de +30% aplicada no momento do **aceite** (`aceitar_ciclo` → `validar_tolerancia_horas`) em vez da submissão (`solicitar_aceite`), diferindo da redação conceitual do ADR 008 | `services.py:152-171, 214-253`, `_reversa_sdd/adrs/008-trava-tolerancia-ciclos.md:11` | 🟢 |
| Lazy imports de `pedidos`, `saldo`, `contratos`, `notificacoes` e `accounts` dentro dos métodos do service para evitar imports circulares | `services.py:34, 62, 273, 287, 313, 351` | 🟢 |
| Auditoria forense dupla (IP/User-Agent/Método no `Ciclo` + `ContratoAuditLog` + `ForensicAuditService` N1) em exceções de tolerância | `models.py:63-68`, `services.py:272-310` | 🟢 |

## Estado Interno e Schema de Dados

### Modelos e Tabelas (`backend/apps/ciclos/models.py`)
- **`shm_ciclo` (`Ciclo`):**
  - `id` (`BigAutoField`, PK), `criado_em`, `atualizado_em` (`TimeStampedModel`). 🟢
  - `pedido` (`FK -> pedidos.Pedido`, `on_delete=CASCADE`, `related_name="ciclos"`). 🟢
  - `tipo` (`CharField(20)`, `choices=TipoCiclo`, default `analise`). 🟢
  - `contexto` (`TextField`, `null=True`, `blank=True`). 🟢
  - `operador` (`FK -> accounts.User`, `on_delete=PROTECT`, `related_name="ciclos_atribuidos"`). 🟢
  - `status` (`CharField(25)`, `choices=StatusCiclo`, default `orcado`, `db_index=True`). 🟢
  - `horas_estimadas` e `horas_realizadas` (`DecimalField(8, 2)`, default `0.00`). 🟢
  - `apresentado_em`, `aprovado_em`, `aceito_em` (`DateTimeField`, nullable); `aprovado_por`, `aceito_por` (`FK -> accounts.User`, `SET_NULL`, nullable). 🟢
  - `token_acesso` (`UUIDField`, `unique=True`, `editable=False`). 🟢
  - Campos forenses: `aprovado_ip` / `aceito_ip` (`GenericIPAddressField`, nullable), `aprovado_user_agent` / `aceito_user_agent` (`TextField`, nullable), `aprovado_metodo` / `aceito_metodo` (`CharField(20)`, default `"APP"`). 🟢
  - `Meta.ordering = ["-criado_em"]`. 🟢
- **`shm_ciclo_anexos_pedido` (`Ciclo.anexos_pedido` M2M):**
  - Tabela associativa explícita ligando `Ciclo` a `pedidos.AnexoPedido` (`related_name="ciclos_referenciados"`). 🟢
- **`shm_ciclo_magic_link` (`CicloMagicLink`):**
  - `id` (`UUIDField`, PK), `ciclo` (`FK -> Ciclo`, `CASCADE`, `related_name="magic_links"`), `tipo_acao` (`CharField(30)`, indexado), `token` (`UUIDField`, `unique=True`, `db_index=True`), `expira_em` (`DateTimeField`, indexado), `usado` (`BooleanField`, default `False`, indexado), `usado_em` (`DateTimeField`, nullable), `usado_ip` (`GenericIPAddressField`, nullable), `usado_user_agent` (`TextField`, nullable), `criado_em`, `atualizado_em`. 🟢
- **`shm_avaliacao_ciclo` (`AvaliacaoCiclo`):**
  - `id` (`BigAutoField`, PK), `ciclo` (`OneToOneField -> Ciclo`, `CASCADE`, `related_name="avaliacao"`), `avaliador` (`FK -> accounts.User`, `PROTECT`, `related_name="avaliacoes_ciclos"`), `nota` (`PositiveSmallIntegerField`, `1..5`), `comentario` (`TextField(2000)`, `blank=True`), `criado_em`, `atualizado_em`. 🟢

### Máquina de Estados (`StatusCiclo`)

```mermaid
stateDiagram-v2
    [*] --> orcado: criar_ciclo / perform_create
    orcado --> aguardando_aprovacao: apresentar_orcamento (horas > 0)
    aguardando_aprovacao --> orcado: rejeitar_orcamento (justificativa)
    aguardando_aprovacao --> aprovado: aprovar_orcamento (App ou Magic Link)
    aprovado --> em_execucao: iniciar_execucao
    em_execucao --> aguardando_aceite: solicitar_aceite (+30% check na spec alvo)
    aguardando_aceite --> em_execucao: recusar_aceite (justificativa)
    aguardando_aceite --> aceito: aceitar_ciclo (+30% check + SaldoService.consumir)
```
*(Nota: `StatusCiclo.CANCELADO` existe em `models.py:25`, mas não possui método dedicado de transição no `CicloService` — só pode ser definido via CRUD `PATCH`/`PUT` ou Admin; fluxo formal de cancelamento e `perform_destroy` pendentes de detalhamento como lacuna moderada em `gaps.md` / `questions.md#pergunta-12.3`.)* 🟡

## Observabilidade
- **Logs de aplicação:** `logger = logging.getLogger(__name__)` (`services.py:10`) emite `logger.warning` com `exc_info=True` para falhas em notificações de `orcamento_apresentado`, `orcamento_aprovado`, `orcamento_rejeitado`, `execucao_iniciada`, `aceite_solicitado`, `ciclo_aceito`/`enviar_email_avaliacao`, `aceite_recusado`, `ciclo_avaliado`, e warning sem traceback em `ForensicAuditService.registrar_evento` (`services.py:71, 109, 133, 147, 170, 192, 206, 310, 368, 391, 476`). 🟢
- **Auditoria de negócio e forense:** Grava `ContratoAuditLog` (`ACEITE` em estouro de +30% e `AVALIACAO_CICLO` em avaliações), `ForensicAuditService` (`CICLO_ACEITE_EXCECAO_TOLERANCIA`, nível `N1`) e `TimelineEvent` via `NotificacaoService` (`services.py:274-308, 455-463`). 🟢
- **Django Admin:** `CicloAdmin` (listagem, filtros por `tipo`, `status`, `operador`, busca por protocolo/assunto/contexto) e `AvaliacaoCicloAdmin` (`admin.py:5-18`). *Nota: `CicloMagicLink` não está registrado no Admin.* 🟢

## Riscos e Lacunas
- 🟢 **Defeito a corrigir — `ValidationError` não importado em `views.py` (`questions.md#pergunta-11b`, 2026-12-16):** `reenviar_magic_link` (`views.py:119`) e `aceitar` (`views.py:138`) capturam `ValidationError` sem importação no módulo, provocando `NameError` (HTTP 500) no legado — registrado como defeito a corrigir.
- 🟢 **Isolamento multi-tenant, RBAC em CRUD e `read_only` no `CicloSerializer` (`questions.md#pergunta-8.1, 8.2`, 2026-12-16):** Spec alvo exige `get_queryset()` filtrado por `user.cliente_id` para clientes, escrita restrita à empresa (`IsEmpresaUser`) e `status`, `horas_realizadas`, `aprovado_*` e `aceito_*` como `read_only` no `CicloSerializer`.
- 🟢 **Guardas de estado e correspondência `acao` vs `magic_link.tipo_acao` (`questions.md#pergunta-11b`, 2026-12-16):** Spec alvo registra como defeito a corrigir a ausência de guardas de estado em `CicloService` e a obrigatoriedade de validação `acao` ↔ `magic_link.tipo_acao` em `processar_acao`.
- 🟢 **Trava de +30% também em `solicitar_aceite` (`questions.md#pergunta-12.2`, 2026-12-16):** Confirmado que a trava de tolerância de +30% deve ser exigida **também em `solicitar_aceite`** (além de `aceitar_ciclo`).
- 🟡 **Divergência histórica Q-01 vs código atual e fluxo formal de `StatusCiclo.CANCELADO` (`questions.md#pergunta-12.1, 12.3`):** Mantido o comportamento atual do código (`justificativa_excedente` + auditoria forense N1) em coexistência com nota de revisão de `ADR-008` / fluxo formal de cancelamento e `perform_destroy` (registrado como lacuna moderada em `gaps.md`).
- 🟢 **Concorrência no consumo de Magic Link e aceite:** Faltam `select_for_update()` em `Ciclo` e `CicloMagicLink` durante `processar_acao` e `aceitar_ciclo`, e `gerar_magic_link` não invalida tokens anteriores não utilizados (`backend/apps/ciclos/services.py:14-29, 239-260, 677-683`).
- 🟢 **Divergência de precisão `Decimal` vs `float` na tolerância e N+1 de anexos:** `validar_tolerancia_horas` usa `Decimal("1.30")` exato (`backend/apps/ciclos/services.py:227`) enquanto `obter_dados_visualizacao` usa `round(float(...) * 1.30, 2)` (`backend/apps/ciclos/services.py:553-555`), e `CicloSerializer.get_anexos_referenciados` herda o N+1 de `AnexoPedidoSerializer` (`backend/apps/ciclos/serializers.py:34-36`).
