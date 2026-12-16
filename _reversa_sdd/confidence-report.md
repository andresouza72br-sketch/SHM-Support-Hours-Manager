# Relatório de Confiança — SHM - Support Hours Manager

> Gerado pelo **Reversa Reviewer** em 2026-12-16 (`doc_level: detalhado`) — substitui a versão de 2026-10-08
> Escopo: re-extração completa de 2026-12-15, com 12 units e 72 arquivos de spec
> Revisão cruzada externa (Codex): **não realizada** (plugin indisponível na sessão)

---

## Resumo Geral

| Nível | Quantidade | Percentual |
|-------|-----------:|-----------:|
| 🟢 CONFIRMADO | 3.927 | 96,0% |
| 🟡 INFERIDO   | 161 | 3,9% |
| 🔴 LACUNA     | 3 | 0,1% |
| **Total**     | **4.091** | 100% |

**Confiança geral:** **97,96%**, calculada como (🟢 + ½·🟡) / total.

> [!NOTE]
> A contagem soma os marcadores de confiança das linhas de afirmação e ignora as legendas de escala. Os 🟢 incluem tanto comportamento extraído do código quanto requisitos-alvo validados pelo usuário em `questions.md`. Esses últimos trazem a referência `questions.md#pergunta-N` junto do marcador.

---

## Por Spec

### Units (requirements + design + tasks + contracts + edge-cases)

| Unit | 🟢 | 🟡 | 🔴 | Confiança |
|------|---:|---:|---:|----------:|
| `accounts` | 203 | 5 | 0 | 98,8% |
| `clientes` | 277 | 11 | 0 | 98,1% |
| `contratos` | 338 | 15 | 0 | 97,9% |
| `pedidos` | 298 | 7 | 0 | 98,9% |
| `ciclos` | 310 | 9 | 0 | 98,6% |
| `tarefas` | 180 | 0 | 0 | 100,0% |
| `saldo` | 206 | 9 | 0 | 97,9% |
| `comunicacao` | 217 | 3 | 0 | 99,3% |
| `notificacoes` | 240 | 4 | 0 | 99,2% |
| `schedule` | 221 | 12 | 0 | 97,4% |
| `core` | 281 | 10 | 0 | 98,3% |
| `frontend` | 368 | 7 | 0 | 99,1% |

### Artefatos globais

| Artefato | 🟢 | 🟡 | 🔴 | Confiança |
|----------|---:|---:|---:|----------:|
| `domain.md` | 68 | 6 | 0 | 95,9% |
| `permissions.md` | 19 | 0 | 0 | 100,0% |
| `state-machines.md` | 31 | 5 | 0 | 93,1% |
| `architecture.md` | 19 | 2 | 1 | 90,9% |
| `deployment.md` | 13 | 7 | 0 | 82,5% |
| `data-dictionary.md` | 38 | 0 | 0 | 100,0% |
| `erd-complete.md` | 3 | 1 | 0 | 87,5% |
| `code-analysis.md` | 205 | 0 | 0 | 100,0% |
| `traceability/code-spec-matrix.md` | 242 | 48 | 0 | 91,7% |
| `traceability/spec-impact-matrix.md` | 18 | 0 | 0 | 100,0% |
| `user-stories/fluxo-agendamento-reunioes-e-meet.md` | 13 | 0 | 1 | 92,9% |
| `user-stories/fluxo-atendimento-completo.md` | 17 | 0 | 0 | 100,0% |
| `user-stories/fluxo-auditoria-forense-e-verificacao-pericial.md` | 12 | 0 | 0 | 100,0% |
| `user-stories/fluxo-extrato-oficial-e-branding.md` | 14 | 0 | 0 | 100,0% |
| `user-stories/fluxo-gestao-contratual-documentos.md` | 14 | 0 | 0 | 100,0% |
| `user-stories/fluxo-governanca-notificacoes.md` | 16 | 0 | 0 | 100,0% |
| `user-stories/fluxo-migracao-saldo-e-debitos.md` | 12 | 0 | 0 | 100,0% |
| `user-stories/fluxo-modal-novo-pedido-kanban.md` | 10 | 0 | 0 | 100,0% |
| `user-stories/fluxo-onboarding-cliente.md` | 14 | 0 | 0 | 100,0% |
| `user-stories/fluxo-trava-tolerancia-ciclos.md` | 10 | 0 | 1 | 90,9% |

---

## Lacunas Pendentes 🔴

### `architecture.md` e `user-stories/fluxo-trava-tolerancia-ciclos.md`
- **Divergência `Q-01`/`ADR-008` × `justificativa_excedente` na trava de +30%.** O sub-item 12.1 ficou sem resposta.
  - Pergunta correspondente: `questions.md#pergunta-12` → [`gaps.md#gap-c01`](file:///home/andre/Work/active/shm/_reversa_sdd/gaps.md)

### `user-stories/fluxo-agendamento-reunioes-e-meet.md`
- **Filtros inválidos em `GET /schedule/agendamentos/` devolvem HTTP 500 (`EC-SCH-10`).** Este ponto não entrou nas perguntas.
  - Registrado em [`gaps.md#gap-m06`](file:///home/andre/Work/active/shm/_reversa_sdd/gaps.md)

---

## Processamento das Respostas (`questions.md`)

| Métrica | Valor |
|---------|------:|
| Perguntas geradas | 19 |
| Perguntas respondidas | 19 |
| Respondidas por completo | 16 |
| Respondidas em parte (sub-itens em aberto) | 3 (P7.5, P12.1/12.3, P17.2/P18.1/P18.2 com detalhamento técnico pendente) |
| Sub-itens que viraram lacuna em `gaps.md` | 1 crítico + 5 moderados |

---

## Recomendações

- [ ] **`ciclos`**: decidir a regra canônica da trava de +30% (GAP-C01). É a única lacuna crítica que bloqueia a spec de domínio.
- [ ] **`deployment` / `core`**: escolher a tecnologia do scheduler e da fila durável (GAP-M04, GAP-M05). Isso define a topologia do `docker-compose.prod.yml`.
- [ ] **`schedule`**: detalhar os contratos HTTP de transição de status e RSVP (GAP-M03) antes de abrir a feature no ciclo forward.
- [ ] **`deployment.md`**: é o artefato com menor confiança (82,5%). Vale validar os parâmetros operacionais com a equipe de infraestrutura.
- [ ] **`traceability/code-spec-matrix.md`**: tem 48 mapeamentos 🟡, a maioria arquivos auxiliares (testes, configs e scripts). Revisar se for usar a matriz para migração.
- [ ] Os defeitos registrados como **"a corrigir"** (P11, P5.1, P8, P10, P14, P16 e P19) podem entrar no backlog do ciclo forward (`/reversa-forward`).

---

## Histórico de Reclassificações

### Revisão cruzada interna (2026-12-16 01:44–01:55): 22 reclassificações 🟡 → 🟢

| De | Para | Afirmação | Evidência |
|----|------|-----------|-----------|
| 🟡 | 🟢 | EC-ACC-02: `custom_exception_handler` converte `DjangoValidationError` em HTTP 400 | `backend/apps/core/exceptions.py:13-20` |
| 🟡 | 🟢 | `token_blacklist`, `ROTATE_REFRESH_TOKENS` e `BLACKLIST_AFTER_ROTATION` explícitos | `backend/config/settings.py:45,203-204` |
| 🟡 | 🟢 | `verificar_magic_login` sem `transaction.atomic()`/`select_for_update()` | `backend/apps/accounts/services.py:179-203` |
| 🟡 | 🟢 | Mock target de `test_google_auth.py` acoplado ao import em `views.py` | `backend/tests/test_google_auth.py:40` |
| 🟡 | 🟢 | `UserAdmin` sem `avatar_url`; `PasswordlessLoginToken` sem ModelAdmin | `backend/apps/accounts/admin.py:5-15` |
| 🟡 | 🟢 | `TipoEventoClienteAudit` CRIACAO/APROVACAO não emitidos | `backend/apps/clientes/models.py:19-23` |
| 🟡 | 🟢 | `formalizar_aceite` sem `select_for_update()` nem guarda de status | `backend/apps/clientes/services.py:35-66` |
| 🟡 | 🟢 | `excluir_cliente` não checa agendamentos e deixa `User` com SET_NULL ativo | `backend/apps/clientes/services.py:140-151,231` |
| 🟡 | 🟢 | `atualizar_perfil` usa `setattr` direto; `Cliente.clean()` não valida CNPJ/CPF | `backend/apps/clientes/views.py:247-254` |
| 🟡 | 🟢 | `POST /sincronizar_storage/` executa a sincronização de forma síncrona | `backend/apps/pedidos/views.py:98-116` |
| 🟡 | 🟢 | `gerar_protocolo` e `adicionar_anexos_ao_pedido` sem `select_for_update()` | `backend/apps/pedidos/services.py:12-31,96-117` |
| 🟡 | 🟢 | N+1 em `AnexoPedidoSerializer`; `except Exception: pass` nos signals | `backend/apps/pedidos/serializers.py:13-25` |
| 🟡 | 🟢 | `processar_acao`/`aceitar_ciclo` sem lock; `gerar_magic_link` não invalida os anteriores | `backend/apps/ciclos/services.py:14-29,239-260` |
| 🟡 | 🟢 | Divergência Decimal × float na tolerância; N+1 em `get_anexos_referenciados` | `backend/apps/ciclos/services.py:227,553-555` |
| 🟡 | 🟢 | `recalcular_horas_ciclo` sem `select_for_update()` | `backend/apps/tarefas/services.py:16-32` |
| 🟡 | 🟢 | Recálculo ignorado em operações ORM em lote | `backend/apps/tarefas/models.py:39-50` |
| 🟡 | 🟢 | `TarefaViewSet` não usa o `TarefaService` | `backend/apps/tarefas/views.py:18-36` |
| 🟡 | 🟢 | `agendar_sincronizacao_arquivo` com `transaction.on_commit` e fallback | `backend/apps/core/storage/sync.py:133-137` |
| 🟡 | 🟢 | EC-FRONT-06: `ThemeContext` grava `localStorage` na montagem | `frontend/src/contexts/ThemeContext.tsx:35-68` |
| 🟡 | 🟢 | EC-FRONT-07: ViaCEP sem timeout; MIME `audio/mp3` no fallback | `frontend/src/components/clientes/NovoClienteModal.tsx:200` |
| 🟡 | 🟢 | EC-FRONT-09: pollings simultâneos; header multipart redundante | `frontend/src/components/layout/Header.tsx:178` |
| 🟡 | 🟢 | `QueryFunctionContext` vazado via `clientService.contratos.list` | `frontend/src/api/client.ts:118` |

### Resolução de lacunas por validação humana (2026-12-16 03:20–03:30)

| De | Para | Afirmação | Evidência |
|----|------|-----------|-----------|
| 🔴 | 🟡 | `StatusAgendamento` `em_andamento`/`realizado` sem rotina (`state-machines.md`) | `questions.md#pergunta-17.2` (contrato em GAP-M03) |
| 🔴 | 🟡 | `StatusPresenca` sem endpoint de RSVP (`state-machines.md`) | `questions.md#pergunta-17.2` |
| 🔴 | 🟢 | DT-08: enums de `schedule` sem rotina (`architecture.md`) | `questions.md#pergunta-17.2` |
| 🔴 | 🟡 | DT-04: scheduler ausente em produção (`architecture.md`); tecnologia e CI/CD em aberto | `questions.md#pergunta-18.1` |
| 🔴 | 🟢 | Multi-tenant em `CicloViewSet`/`TarefaViewSet` (user story de atendimento) | `questions.md#pergunta-8.1` |
| 🔴 | 🟢 | Guardas de estado em `CicloService` e conferência `acao` × `tipo_acao` | `questions.md#pergunta-11b` |
| 🔴 | 🟢 | Paginação truncando os 35 eventos de notificação | `questions.md#pergunta-11c` |
| 🔴 | 🟢 | Assimetria de RBAC em configurações de notificação (restrito a `EMPRESA_ADMIN`) | `questions.md#pergunta-5.2` |
| 🔴 | 🟢 | Scheduler em produção (user stories de notificações, agendamento e extrato) | `questions.md#pergunta-18.1` |
| 🔴 | 🟢 | HTTP 500 em `transferir`/`reabastecer` com entrada inválida → HTTP 400 | `questions.md#pergunta-15.4` |
| 🔴 | 🟢 | `EMPRESA_TECNICO` em ações administrativas de clientes → restrito a `EMPRESA_ADMIN` | `questions.md#pergunta-5.2` |
| 🔴 | 🟢 | `NameError` por falta de import de `ValidationError` em `ciclos/views.py` | `questions.md#pergunta-11b` |
| 🔴 | 🟢 | Respostas P1–P19 incorporadas às specs das 12 units (requisitos-alvo com referência `questions.md#pergunta-N`) | `questions.md` |
