# Adendo de Convergência SDD — 002: Segurança Crítica — Isolamento Multi-Tenant e RBAC

> **Feature:** `002-seguranca-multitenant-rbac`  
> **Data:** `2026-12-16`  
> **Cenário:** `legado`

---

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

---

## Resumo da entrega

Esta entrega fechou as dívidas de segurança de maior severidade da re-extração (`DT-01` Crítica e `DT-02` Alta) e implementou os requisitos-alvo validados nas Perguntas 1 a 10 de `_reversa_sdd/questions.md`, estabelecendo isolamento estrito por tenant (`cliente_id`) em todos os endpoints REST expostos, corrigindo falhas de autorização RBAC (*fail-closed*) e segregando ações administrativas para `EMPRESA_ADMIN`, além de endurecer o Magic Login, ocultar tokens sensíveis fora de `DEBUG`, impor unicidade de CPF/CNPJ, bloquear forjamento de notificações e blindar a integridade de `pedidos`, `ciclos`, `tarefas` e `comunicacao`. Total de **22 ações concluídas** (`T001`–`T022`, 0 abertas).

---

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/architecture.md` | `#4-seguranca-e-modelo-multi-tenant` | `regra-alterada` | `IsEmpresaUser` passou a exigir autenticação com parênteses explícitos e suporte a `is_superuser`, `IsClienteGerente.has_object_permission` tornou-se *fail-closed* e o helper `is_empresa_admin()` centraliza a segregação administrativa em `backend/apps/core/permissions.py`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#5-catalogo-consolidado-de-dividas-tecnicas-riscos-e-lacunas` (`DT-01`, `DT-02`) | `regra-nova` | Dívidas `DT-01` (isolamento multi-tenant em `UserListCreateView`, `CicloViewSet`, `TarefaViewSet`, `TimelineViewSet` e `ComentarioViewSet` com `qs.none()` sem `cliente_id`) e `DT-02` (permissões *fail-closed* e segregação `EMPRESA_ADMIN` vs `EMPRESA_TECNICO`) passam a ser lidas como fechadas. |
| `_reversa_sdd/architecture.md` | `#5-catalogo-consolidado-de-dividas-tecnicas-riscos-e-lacunas` | `componente-novo` | Criadas as suítes `backend/tests/test_seguranca_multitenant_rbac.py` e `backend/tests/test_integridade_dominios_seguranca.py` cobrindo isolamento multi-tenant, RBAC, Magic Login, ocultação de tokens, unicidade CPF/CNPJ e integridade de domínios (`223 passed`). |
| `_reversa_sdd/permissions.md` | `#12-classes-de-permissao-drf-backendappscorepermissionspy` | `regra-alterada` | `IsEmpresaUser` foi corrigida contra precedência *fail-open* (com `is_superuser`), `IsClienteGerente.has_object_permission` opera *fail-closed* com resolução via `obj.ciclo.pedido.cliente_id` e `is_empresa_admin()` foi exposto como helper central. |
| `_reversa_sdd/permissions.md` | `#2-matriz-completa-de-permissoes-por-modulo-e-endpoint` | `regra-alterada` | Ações administrativas em `clientes` (`sincronizar_drive`, `_check_cliente_gerente_access`), `contratos` (8 actions administrativas) e `ConfiguracaoNotificacaoViewSet` passaram a exigir `EMPRESA_ADMIN` (preservando leitura de auditoria/extrato para `CLIENTE_ANALISTA`), escrita CRUD de `CicloViewSet` foi restrita a `IsEmpresaUser` e `NotificationViewSet` bloqueia `POST`/`PUT`/`PATCH` (`405`). |
| `_reversa_sdd/permissions.md` | `#3-isolamento-multi-tenant-e-regras-de-dados` | `regra-nova` | Aplicado filtro obrigatório por `cliente_id` (retornando `qs.none()` quando nulo) em `GET /api/v1/auth/users/`, `CicloViewSet`, `TarefaViewSet`, `TimelineViewSet` e `ComentarioViewSet`, além de bloqueio de IDOR cross-tenant no `POST` de comentários (`403`) e na criação de pedidos (`403`). |
| `_reversa_sdd/domain.md` | `#rn-24-hardening-de-seguranca-em-producao-e-autenticacao-tri-modal` | `regra-alterada` | `AuthService.verificar_magic_login` valida sintaxe UUID previamente (`404`), executa sob `@transaction.atomic` + `select_for_update()` e bloqueia usuário inativo (`403`, `code="user_inactive"`) sem consumir o token. |
| `_reversa_sdd/domain.md` | `#rn-20-validacao-cadastral-pfpj-aceite-de-cliente-e-trava-de-exclusao` | `delta-de-contrato-externo` | `ClienteSerializer.aceite_token` e o campo `token` em `reenviar_aprovacao` passaram a retornar `None` fora de `DEBUG` ou para perfis não-`EMPRESA_ADMIN`, e `ClienteSerializer` valida unicidade normalizada de `cnpj`/`cpf`. |
| `_reversa_sdd/data-dictionary.md` | `#3-tabela-shm_cliente-appsclientesmodelscliente` | `delta-de-dados` | Adicionadas `UniqueConstraint` condicionais para `cnpj` e `cpf` não vazios em `shm_cliente` (migration reversível `clientes.0007_cliente_unique_cnpj_cpf` com saneamento de strings whitespace para `NULL`) e validação normalizada por dígitos em `Cliente.clean()`. |
| `_reversa_sdd/domain.md` | `#rn-21-sincronizacao-automatica-de-pedido-e-recalculo-de-horas-por-tarefas` | `regra-nova` | `PedidoService.criar_pedido` exige ownership do `contrato` (`403`) e `contrato.status == ativo` (`400`), `PedidoViewSet` bloqueia `PUT`/`PATCH`/`DELETE`/`adicionar_anexos` em pedidos `concluido`/`cancelado` (`400`) e `TarefaSerializer`/`TarefaViewSet` tornam `ciclo` imutável e bloqueiam criação/edição/exclusão em ciclos `aceito`/`cancelado` (`400`). |
| `_reversa_sdd/ciclos/requirements.md` | `#regras-de-negocio` | `delta-de-contrato-externo` | `CicloSerializer` tornou `read_only` os campos de estado e auditoria (`status`, `horas_realizadas`, `apresentado_em`, `aprovado_*`, `aceito_*`), impedindo sobrescrita direta via payloads CRUD. |
| `_reversa_sdd/domain.md` | `#rn-22-comunicacao-contextual-em-arvore-reacoes-e-conversao-em-tarefa` | `regra-alterada` | `IsAuthorOrReadOnly` concede moderação a `EMPRESA_ADMIN`, reações foram consolidadas em curtida única `"like"` por `(comentario, autor)` e `converter_em_tarefa` bloqueia reconversão duplicada, ciclo terminal e `InvalidOperation` em `horas_estimadas` (`400`). |
| `_reversa_sdd/comunicacao/contracts.md` | `#2-endpoints-http` | `delta-de-contrato-externo` | `ComentarioSerializer` passou a serializar `respostas` recursivamente (`max_depth=10`), herdar `ciclo = parent.ciclo` quando omitido e rejeitar `parent` de outro ciclo ou autorreferência. |
| `_reversa_sdd/data-dictionary.md` | `#26-tabela-shm_reacao_comentario-appscomunicacaomodelsreacaocomentario` | `delta-de-dados` | `ReacaoComentario.tipo` alterado para `default="like"` e `unique_together` restringido para `("comentario", "autor")` via data migration de dedupe/normalização (`comunicacao.0005_reacaocomentario_curtida_unica`). |
| `_reversa_sdd/domain.md` | `#rn-07-central-declarativa-de-notificacoes-7-categorias-e-35-eventos` | `regra-alterada` | `NotificationViewSet` passou a herdar apenas de `List`/`Retrieve`/`Destroy` + actions (`405` em `POST`/`PUT`/`PATCH` contra forjamento) e `ConfiguracaoNotificacaoViewSet` passou a exigir `IsEmpresaAdmin`. |

---

## Regras sob vigilância

Watch items criados para a próxima re-extração em `_reversa_forward/002-seguranca-multitenant-rbac/regression-watch.md`:
- `W001`
- `W002`
- `W003`
- `W004`
- `W005`
- `W006`
- `W007`
- `W008`
- `W009`
- `W010`

---

## Fontes

- `_reversa_forward/002-seguranca-multitenant-rbac/requirements.md`
- `_reversa_forward/002-seguranca-multitenant-rbac/roadmap.md`
- `_reversa_forward/002-seguranca-multitenant-rbac/actions.md`
- `_reversa_forward/002-seguranca-multitenant-rbac/legacy-impact.md`
- `_reversa_forward/002-seguranca-multitenant-rbac/regression-watch.md`
- `_reversa_forward/002-seguranca-multitenant-rbac/progress.jsonl`
