# Módulo `saldo` — Tarefas de Implementação

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Pré-requisitos
- [ ] Dependências base disponíveis (`Django >=5.0,<6.0`, `djangorestframework >=3.15.0`, `drf-spectacular >=0.28.0`). 🟢
- [ ] Módulos dependentes disponíveis: `core` (`TimeStampedModel`, `IsEmpresaAdmin`, `get_client_ip`, `get_client_user_agent`, `custom_exception_handler`), `contratos` (`Contrato`, `ContratoQuerySet`, `ContratoService`, `ForensicAuditService`), `ciclos` (`Ciclo`), `pedidos` (`Pedido`), `notificacoes` (`NotificacaoService`) e `accounts` (`AUTH_USER_MODEL`). 🟢
- [ ] `custom_exception_handler` e `DEFAULT_PERMISSION_CLASSES = IsAuthenticated`, `PAGE_SIZE = 20` configurados em `backend/config/settings.py:185-196`. 🟢

## Tarefas

> Cada tarefa referencia o arquivo do legado de onde o comportamento foi extraído.

- [ ] **T-01 — Implementar models do ledger e migrations (`TipoOperacaoSaldo`, `HistoricoSaldo`, `TransferenciaSaldo`, `Reabastecimento`)**
  - Origem no legado: `backend/apps/saldo/models.py:1-81`, `backend/apps/saldo/migrations/0001_initial.py`, `backend/apps/saldo/migrations/0002_historicosaldo_ip_origem_and_more.py`
  - Critério de pronto: Tabelas `shm_historico_saldo`, `shm_transferencia_saldo` e `shm_reabastecimento` criadas com PK `UUID`, precisão `Decimal(8,2)`/`Decimal(10,2)`, FKs financeiras com `PROTECT`, vínculos opcionais `autor`/`pedido`/`ciclo` com `SET_NULL`, índices em `tipo_operacao` e `criado_em`, e campos forenses `ip_origem`, `user_agent` e `metodo_aprovacao` (default `"APP"`).
  - Confiança: 🟢

- [ ] **T-02 — Implementar primitivas transacionais de lock ordenado e movimentação contábil dupla**
  - Origem no legado: `backend/apps/saldo/services.py:11-86`
  - Critério de pronto: `_obter_par_contratos_com_lock_ordenado` rejeita contratos iguais e adquire `select_for_update()` ordenado por `str(id)` em query única; `_executar_transferencia_contabil_atomica` cria `TransferenciaSaldo`, atualiza `saldo` de origem e destino via `update_fields` e grava os dois lançamentos espelhados em `HistoricoSaldo`.
  - Confiança: 🟢

- [ ] **T-03 — Implementar `SaldoService.consumir` com auditoria forense N2 e alertas automáticos de saldo**
  - Origem no legado: `backend/apps/saldo/services.py:92-163`, `backend/apps/ciclos/services.py:313-324`
  - Critério de pronto: Método `@transaction.atomic` retorna `None` para `horas <= 0`; para `horas > 0`, bloqueia `Contrato`, decrementa `saldo`, soma `horas_consumidas`, grava `HistoricoSaldo(CONSUMO)` com IP/UA/`metodo_aprovacao`, registra `SALDO_CONSUMO_CICLO` (`N2`) e dispara `NotificacaoService.notificar_alerta_saldo` nos limiares `80_porcento` e `saldo_esgotado`, isolando falhas secundárias em `try/except`.
  - Confiança: 🟢

- [ ] **T-04 — Implementar `SaldoService.transferir` e `SaldoService.reabastecer`**
  - Origem no legado: `backend/apps/saldo/services.py:168-232`
  - Critério de pronto: `transferir` valida `quantidade > 0`, mesmo `cliente_id` e `c_origem.saldo >= quantidade` usando lock ordenado; `reabastecer` valida `quantidade > 0`, bloqueia contrato, cria `Reabastecimento`, credita `saldo`, grava `HistoricoSaldo(REABASTECIMENTO)` e registra evento forense `N1` (`SALDO_REABASTECIMENTO`).
  - Confiança: 🟢

- [ ] **T-05 — Implementar `SaldoService.migrar_saldo_contratos_vencidos` e `SaldoService.compensar_debito_contrato_anterior`**
  - Origem no legado: `backend/apps/saldo/services.py:236-357`, `backend/apps/contratos/services.py:196-419`
  - Critério de pronto: `migrar_saldo_contratos_vencidos` valida mesmo cliente, contratos distintos, `saldo > 0` e teto `<= c_origem.saldo` (com fallback para saldo total quando `quantidade` omitida), aciona `_executar_transferencia_contabil_atomica` e `ContratoService.notificar_e_auditar_migracao_saldo`; `compensar_debito_contrato_anterior` valida mesmo cliente, `c_devedor.saldo < 0`, `0 < quantidade <= abs(c_devedor.saldo)` e `c_novo.saldo >= quantidade`, aciona `_executar_transferencia_contabil_atomica` e `ContratoService.notificar_e_auditar_compensacao_debito`.
  - Confiança: 🟢

- [ ] **T-06 — Implementar `HistoricoSaldoSerializer`**
  - Origem no legado: `backend/apps/saldo/serializers.py:1-11`
  - Critério de pronto: `ModelSerializer` para `HistoricoSaldo` com `fields="__all__"` e campos `read_only` derivados `tipo_operacao_display`, `autor_nome` (`autor.get_full_name`) e `contrato_numero` (`contrato.numero`).
  - Confiança: 🟢

- [ ] **T-07 — Implementar `SaldoViewSet` com isolamento multi-tenant e 6 actions administrativas**
  - Origem no legado: `backend/apps/saldo/views.py:1-174`
  - Critério de pronto: `ReadOnlyModelViewSet` com `select_related("contrato", "autor", "pedido", "ciclo")`, `get_queryset()` filtrando `?contrato=` e isolando por `is_empresa` vs `cliente_id`, e actions `IsEmpresaAdmin` para `transferir`, `reabastecer`, `contratos_elegiveis`, `migrar`, `contratos_devedores` e `compensar_debito`.
  - Confiança: 🟢

- [ ] **T-08 — Registrar rotas `/api/v1/saldo/`, `SaldoConfig` e Django Admin**
  - Origem no legado: `backend/apps/saldo/urls.py:1-7`, `backend/config/urls.py:40`, `backend/apps/saldo/apps.py:1-5`, `backend/apps/saldo/admin.py:1-18`
  - Critério de pronto: Router DRF registrado em `/api/v1/saldo/`, app `apps.saldo` ativo em `INSTALLED_APPS` e models `HistoricoSaldo`, `TransferenciaSaldo` e `Reabastecimento` registrados no Admin.
  - Confiança: 🟢

- [ ] **T-09 — Validar integrações cruzadas com `ciclos`, `contratos`, `notificacoes` e `frontend`**
  - Origem no legado: `backend/apps/ciclos/services.py:313-324`, `backend/apps/contratos/models.py:62-79`, `backend/apps/contratos/services.py:129-167, 526-571`, `backend/apps/contratos/serializers.py:213-235`, `backend/apps/contratos/management/commands/enviar_extratos_mensais.py:88-92`, `frontend/src/api/client.ts:414-432`, `frontend/src/components/contratos/NovoContratoModal.tsx`
  - Critério de pronto: Aceite de ciclo debita saldo; criação de contrato com resgate/compensação executa fluxos de `SaldoService`; `ContratoSerializer` e `obter_dados_extrato` somam créditos migrados/reabastecidos e débitos compensados; frontend consome todos os endpoints em `clientService.saldo`.
  - Confiança: 🟢

- [ ] **T-10 — Implementar governança, imutabilidade, validação e atomicidade (`questions.md#pergunta-15`)**
  - Origem no legado: `backend/apps/saldo/models.py:12, 14-60`, `backend/apps/saldo/admin.py:4-10`, `backend/apps/saldo/views.py:35, 43, 83, 152`, `backend/apps/saldo/services.py:168-260`, `backend/apps/contratos/services.py:135-167`
  - Critério de pronto: Bloquear `UPDATE`/`DELETE` em `HistoricoSaldo` (`save()`/`delete()`) e bloquear edição/exclusão no `HistoricoSaldoAdmin` (`EC-SAL-02`); adicionar `ForensicAuditService`, `ContratoAuditLog` e IP/User-Agent em `SaldoService.transferir` (`EC-SAL-04`); garantir rollback completo em `ContratoService.criar_contrato` quando falhar migração/compensação (`ADR-007`, `EC-SAL-08`); retornar HTTP 400 padronizado para entradas inválidas (`InvalidOperation`, `Contrato.DoesNotExist`, `quantidade <= 0` em `migrar`, `motivo` obrigatório em `reabastecer`); implementar fluxo protegido de `ESTORNO` (`operacao_original_id`).
  - Confiança: 🟢 (fluxo `ESTORNO` detalhado como 🟡 em `gaps.md`)

## Tarefas de Teste

- [ ] **TT-01 — Teste de consumo no aceite de ciclo e registro forense no ledger**
  - Origem no legado: `backend/tests/test_workflow_e_ciclos.py:125-140`, `backend/tests/test_api_endpoints.py:324-380`
  - Critério de pronto: Aceite via app e via Magic Link debitam `contrato.saldo`, somam `horas_consumidas` e gravam `HistoricoSaldo(CONSUMO)` com `-horas`, `ip_origem`, `user_agent` e `metodo_aprovacao`.
- [ ] **TT-02 — Teste de disparo de alertas `80_porcento` e `saldo_esgotado`**
  - Origem no legado: `backend/tests/test_configuracoes_notificacoes.py:115-145`
  - Critério de pronto: Validar geração de notificações ao cruzar os limiares de 20% restante e saldo `<= 0` em `SaldoService.consumir`.
- [ ] **TT-03 — Teste de transferência entre contratos do mesmo cliente e bloqueios**
  - Origem no legado: `backend/tests/test_workflow_e_ciclos.py:141-165`
  - Critério de pronto: Validar `POST /api/v1/saldo/transferir/` e `SaldoService.transferir` para sucesso, mesmo contrato, clientes distintos, quantidade `<= 0` e saldo insuficiente.
- [ ] **TT-04 — Teste de reabastecimento manual e auditoria forense N1**
  - Critério de pronto: Validar `POST /api/v1/saldo/reabastecer/` criando `Reabastecimento`, creditando `contrato.saldo`, gravando `HistoricoSaldo(REABASTECIMENTO)` e `ForensicAuditLog(SALDO_REABASTECIMENTO, N1)`.
- [ ] **TT-05 — Teste de elegibilidade e migração total/parcial de saldo**
  - Origem no legado: `backend/tests/test_migracao_saldo.py:104-209`
  - Critério de pronto: Validar `contratos_elegiveis` e `migrar` (total, parcial, bloqueio por clientes diferentes, saldo insuficiente, contrato zerado, mesmo contrato e `403` para cliente).
- [ ] **TT-06 — Teste de contratos devedores e compensação de débito com trava de teto**
  - Critério de pronto: Validar `contratos_devedores` e `compensar_debito` para quitação parcial/total, bloqueio acima de `abs(c_devedor.saldo)`, saldo insuficiente no novo contrato e auditoria dupla.
- [ ] **TT-07 — Teste de isolamento multi-tenant e filtro `?contrato=` em `GET /api/v1/saldo/`**
  - Critério de pronto: Confirmar que cliente A não vê lançamentos de cliente B, empresa vê todos e `?contrato=` filtra corretamente; não autenticado recebe `401` e não-admin recebe `403` em todas as 6 actions.
- [ ] **TT-08 — Testes de regressão e hardening (`EC-SAL-01` a `EC-SAL-10`)**
  - Critério de pronto: Cobrir comportamento validado (`questions.md#pergunta-15`): input não numérico `"abc"` / ID inexistente / `quantidade <= 0` / `motivo` vazio → HTTP 400, imutabilidade de `HistoricoSaldo`, auditoria forense em `transferir` e rollback completo em `criar_contrato`. 🟢

## Tarefas de Migração de Dados

- [ ] **TM-01 — Aplicar migrations `0001`/`0002` e conciliar `shm_contrato.saldo` com `shm_historico_saldo`**
  - Origem no legado: `backend/apps/saldo/migrations/0001_initial.py`, `backend/apps/saldo/migrations/0002_historicosaldo_ip_origem_and_more.py`
  - Critério de pronto: Migrations aplicadas na sequência correta (`ciclos.0001_initial`, `contratos.0001_initial`, `pedidos.0001_initial` antes de `saldo.0001_initial`) e verificação de integridade confirmando consistência entre o `saldo_resultante` do último lançamento em `shm_historico_saldo` e `shm_contrato.saldo`.

## Ordem Sugerida
1. Implementar **T-01** (models e migrations) e **T-02** (primitivas de lock e movimentação contábil).
2. Implementar **T-03**, **T-04** e **T-05** (`SaldoService` completo).
3. Implementar **T-06**, **T-07** e **T-08** (`HistoricoSaldoSerializer`, `SaldoViewSet`, URLs e Admin).
4. Executar **TT-01** a **TT-07** e validar **T-09** (integrações cruzadas).
5. Resolver decisões pendentes em **T-10** e executar **TT-08** e **TM-01**.

## Lacunas Resolvidas e Requisitos-Alvo Validados (🟢 / 🟡)
- **Imutabilidade técnica do ledger (`questions.md#pergunta-15.2`, 2026-12-16):** `HistoricoSaldo.save()`/`delete()` devem bloquear mutações e `HistoricoSaldoAdmin` deve bloquear completamente adição/edição/exclusão (`EC-SAL-02`). 🟢
- **Auditoria completa em `SaldoService.transferir` (`questions.md#pergunta-15.3`, 2026-12-16):** Gravar evento em `ForensicAuditService`, `ContratoAuditLog` e registrar IP/User-Agent (`EC-SAL-04`). 🟢
- **Atomicidade na criação de contrato e HTTP 400 padronizado (`questions.md#pergunta-15.4`, 2026-12-16):** Falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar `ContratoService.criar_contrato` via rollback completo (`ADR-007`, `EC-SAL-08`); entradas inválidas (`InvalidOperation`, `Contrato.DoesNotExist`, `quantidade <= 0` em `migrar` e `motivo` obrigatório em `reabastecer`) retornam HTTP 400 padronizado. 🟢
- **Fluxo formal de `ESTORNO` (`questions.md#pergunta-15.1`, 2026-12-16):** Confirmado que `TipoOperacaoSaldo.ESTORNO` e `operacao_original_id` devem possuir fluxo formal de serviço/endpoint protegido (`IsEmpresaAdmin`); detalhamento específico de contrato HTTP/payload mantido como observação moderada em `_reversa_sdd/gaps.md`. 🟡
